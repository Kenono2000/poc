"""Synthetic prompt simulation for predicting over/under-triggering.

Rather than calling an LLM, the simulator builds prompts from each skill's
triggers and description keywords and routes them through the same similarity
model used for conflict detection. This catches skills that are likely to
"steal" another skill's triggers or passively activate on unrelated prompts.
"""

from __future__ import annotations

from skillguard.models import PredictionReport, SkillNode
from skillguard.similarity import SimilarityModel, build_model, keywords


def skill_text(skill: SkillNode) -> str:
    """Text corpus used to represent a skill during similarity search."""
    parts = [skill.name, skill.description, *skill.triggers]
    return " ".join(part for part in parts if part)


def _positive_prompt(skill: SkillNode) -> str:
    for trigger in skill.triggers:
        if keywords(trigger):
            return trigger
    tokens = sorted(keywords(" ".join([skill.description, *skill.triggers])))
    if tokens:
        return " ".join(tokens[:8])
    return skill.description or skill.name


def _scores(model: SimilarityModel, size: int, prompt: str) -> list[float]:
    return [max(0.0, min(1.0, model.similarity_to_text(i, prompt))) for i in range(size)]


def simulate_triggers(
    skills: list[SkillNode],
    model: SimilarityModel | None = None,
) -> list[PredictionReport]:
    """Simulate positive prompts and report likely trigger failures."""

    size = len(skills)
    if size < 2:
        return []
    if model is None:
        model = build_model([skill_text(skill) for skill in skills])

    prompts = [_positive_prompt(skill) for skill in skills]
    cache: dict[str, list[float]] = {}

    def scores_for(prompt: str) -> list[float]:
        if prompt not in cache:
            cache[prompt] = _scores(model, size, prompt)
        return cache[prompt]

    predictions: list[PredictionReport] = []

    # False negatives: a skill's own trigger phrases route to another skill.
    for i, skill in enumerate(skills):
        scores = scores_for(prompts[i])
        ranked = sorted(range(size), key=lambda idx: (-scores[idx], skills[idx].name.lower()))
        best = ranked[0]
        if best == i:
            continue
        if scores[best] >= 0.25 and scores[best] - scores[i] >= 0.05:
            predictions.append(
                PredictionReport(
                    severity="warning",
                    issue_type="false_negative_trigger",
                    target=skill.id,
                    risk_score=min(100, int(50 + (scores[best] - scores[i]) * 50)),
                    message=(
                        f"Simulated trigger prompt for '{skill.name}' routes to "
                        f"'{skills[best].name}' instead (score {scores[best]:.2f} vs {scores[i]:.2f})."
                    ),
                    suggestion=(
                        "Add distinctive trigger phrases to this skill's description, or add a "
                        "negative guardrail to the competing skill."
                    ),
                    evidence=[f"prompt: {prompts[i]}"],
                )
            )

    # False positives: another skill's prompt strongly activates this skill too.
    for i, skill in enumerate(skills):
        if skill.has_negative_guardrail:
            continue
        best_candidate: tuple[float, int] | None = None
        for j in range(size):
            if i == j:
                continue
            scores = scores_for(prompts[j])
            own_score = scores[j]
            cross_score = scores[i]
            if cross_score >= 0.5 and own_score >= cross_score - 0.05:
                if best_candidate is None or cross_score > best_candidate[0]:
                    best_candidate = (cross_score, j)
        if best_candidate is None:
            continue
        cross_score, j = best_candidate
        predictions.append(
            PredictionReport(
                severity="warning",
                issue_type="false_positive_trigger",
                target=skill.id,
                risk_score=min(100, int(45 + cross_score * 50)),
                message=(
                    f"Simulated prompt for '{skills[j].name}' also strongly activates "
                    f"'{skill.name}' (score {cross_score:.2f}) with no negative guardrail."
                ),
                suggestion=(
                    "Add a \"Don't use for...\" boundary to this skill's description so the "
                    "router can distinguish it from adjacent skills."
                ),
                evidence=[f"prompt: {prompts[j]}"],
            )
        )

    return predictions
