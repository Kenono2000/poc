"""Conflict evaluation and problem prediction engine."""

from __future__ import annotations

import re
from pathlib import Path

from skillguard.dependencies import Environment, load_environment, validate_dependencies
from skillguard.models import (
    ConflictReport,
    PredictionReport,
    RiskScorecard,
    ScanResult,
    SimilarityPair,
    SkillNode,
)
from skillguard.similarity import SimilarityModel, build_model, keywords
from skillguard.simulator import simulate_triggers, skill_text

OPPOSING_PAIRS = [
    (
        {"minimal", "compact", "strip", "remove", "concise", "terse"},
        {"verbose", "detailed", "expand", "add", "blank", "elaborate"},
    ),
    (
        {"always", "must", "required", "mandatory"},
        {"never", "avoid", "forbidden", "prohibited"},
    ),
]

PINNED_URL_RE = re.compile(
    r"(?:@[0-9a-f]{7,}|/v\d+(?:\.\d+)*|releases/tag/|/blob/[0-9a-f]{7,}|[?&]v=\d|#v\d|\.git@)"
)
CODE_HOST_RE = re.compile(r"(?:github\.com|gitlab\.com|bitbucket\.org|raw\.)", re.IGNORECASE)


def _opposing_imperatives(a: SkillNode, b: SkillNode) -> bool:
    a_tokens = keywords(" ".join(a.imperatives))
    b_tokens = keywords(" ".join(b.imperatives))
    for positive, negative in OPPOSING_PAIRS:
        if (a_tokens & positive and b_tokens & negative) or (
            b_tokens & positive and a_tokens & negative
        ):
            return True
    return False


def evaluate_conflicts(
    skills: list[SkillNode],
    environment: Environment | None = None,
    model: SimilarityModel | None = None,
    project_dirs: list[Path] | None = None,
) -> list[ConflictReport]:
    """Evaluate name collisions, trigger overlaps, contradictions, and deps."""

    conflicts: list[ConflictReport] = []
    environment = environment or load_environment(project_dirs)
    model = model or build_model([skill_text(skill) for skill in skills])

    # 1. Name collisions and unintended shadowing across scopes.
    by_name: dict[str, list[SkillNode]] = {}
    for skill in skills:
        by_name.setdefault(skill.name.lower(), []).append(skill)

    for name, group in by_name.items():
        if len(group) < 2:
            continue
        ordered = sorted(group, key=lambda skill: (-skill.priority, skill.path))
        effective = ordered[0]
        shadowed = [skill.id for skill in ordered[1:]]
        scopes = ", ".join(skill.scope for skill in ordered)
        conflicts.append(
            ConflictReport(
                severity="critical",
                conflict_type="name_collision",
                skills=[skill.id for skill in ordered],
                message=(
                    f"Skill '{name}' is defined {len(group)} times across scopes ({scopes}). "
                    f"Resolution order keeps '{effective.id}' and shadows "
                    f"{', '.join(shadowed) or 'nothing'}."
                ),
                suggestion=(
                    "Rename one skill, or intentionally scope the shadowed definition. "
                    "Project > Global > Plugin > Built-in is the effective resolution order."
                ),
                effective_skill=effective.id,
                shadowed_skills=shadowed,
            )
        )

    # 2. Pairwise trigger overlap and rule contradiction.
    for i in range(len(skills)):
        for j in range(i + 1, len(skills)):
            a, b = skills[i], skills[j]
            similarity = model.cosine(i, j)
            if similarity >= 0.42 and not (a.has_negative_guardrail and b.has_negative_guardrail):
                conflicts.append(
                    ConflictReport(
                        severity="warning",
                        conflict_type="trigger_overlap",
                        skills=[a.id, b.id],
                        message=(
                            f"Trigger descriptions overlap ({similarity:.0%} semantic similarity) "
                            f"without mutually exclusive guardrails."
                        ),
                        suggestion="Add 'Don't use for...' guardrails to disambiguate activation.",
                        similarity=similarity,
                    )
                )

            if similarity >= 0.2 and a.imperatives and b.imperatives:
                if _opposing_imperatives(a, b):
                    conflicts.append(
                        ConflictReport(
                            severity="warning",
                            conflict_type="rule_contradiction",
                            skills=[a.id, b.id],
                            message=(
                                "Potentially opposing imperatives detected between overlapping skills."
                            ),
                            suggestion=(
                                "Review ALWAYS/NEVER rules in both skills to ensure compatibility."
                            ),
                            similarity=similarity,
                        )
                    )

    # 3. Dependency and environment validation.
    conflicts.extend(validate_dependencies(skills, environment=environment))
    return conflicts


def _stale_references(skill: SkillNode) -> list[str]:
    stale: list[str] = []
    skill_dir = Path(skill.path).parent

    for reference in skill.references:
        if reference.startswith(("http://", "https://")):
            if CODE_HOST_RE.search(reference) and not PINNED_URL_RE.search(reference):
                stale.append(reference)
            continue
        if any(marker in reference for marker in ("{", "}", "<", ">", "*", "$")):
            continue
        if not (skill_dir / reference).exists():
            stale.append(reference)
    return stale


def predict_problems(
    skills: list[SkillNode],
    token_budget: int = 15000,
    model: SimilarityModel | None = None,
    simulate: bool = True,
) -> list[PredictionReport]:
    """Predict context bloat, ambiguity, guardrails, drift, and stale refs."""

    predictions: list[PredictionReport] = []
    total_tokens = sum(skill.token_count for skill in skills)

    if total_tokens > token_budget:
        predictions.append(
            PredictionReport(
                severity="critical",
                issue_type="token_bloat",
                target="registry",
                risk_score=min(100, int((total_tokens / token_budget) * 60)),
                message=(
                    f"Total skill footprint ({total_tokens} tokens) exceeds budget ({token_budget})."
                ),
                suggestion="Archive unused skills or move large reference tables into references/.",
                evidence=[f"{total_tokens} tokens across {len(skills)} skills"],
            )
        )

    for skill in skills:
        if len(skill.description) < 30:
            predictions.append(
                PredictionReport(
                    severity="warning",
                    issue_type="trigger_ambiguity",
                    target=skill.id,
                    risk_score=65,
                    message="Description is too short (<30 chars); agent may under-trigger this skill.",
                    suggestion="Expand description with explicit trigger phrases and use cases.",
                    evidence=[f"description length: {len(skill.description)}"],
                )
            )
        if not skill.has_negative_guardrail and skill.description:
            predictions.append(
                PredictionReport(
                    severity="info",
                    issue_type="missing_guardrail",
                    target=skill.id,
                    risk_score=30,
                    message="No negative guardrail ('Don't use for...') found in description.",
                    suggestion="Add a negative boundary to prevent false-positive activation.",
                )
            )
        if skill.hardcoded_paths:
            predictions.append(
                PredictionReport(
                    severity="warning",
                    issue_type="brittle_path",
                    target=skill.id,
                    risk_score=55,
                    message=(
                        f"Found {len(skill.hardcoded_paths)} hardcoded absolute path(s) "
                        f"(e.g., {skill.hardcoded_paths[0]})."
                    ),
                    suggestion="Replace user/machine-specific paths with relative paths or env vars.",
                    evidence=skill.hardcoded_paths[:3],
                )
            )

        description_keywords = keywords(" ".join([skill.description, *skill.triggers]))
        body_keywords = keywords(skill.body)
        coverage = (
            len(description_keywords & body_keywords) / len(description_keywords)
            if description_keywords
            else 1.0
        )
        if skill.token_count > 200 and coverage < 0.1:
            predictions.append(
                PredictionReport(
                    severity="warning",
                    issue_type="instruction_drift",
                    target=skill.id,
                    risk_score=60,
                    message=(
                        "Body content has little overlap with the description "
                        f"({coverage:.0%} keyword coverage); instructions may have drifted."
                    ),
                    suggestion=(
                        "Align the SKILL.md body with the advertised description, or update the "
                        "description to match the actual instructions."
                    ),
                    evidence=sorted(description_keywords)[:8],
                )
            )
        if skill.metrics.imperative_count > 12:
            predictions.append(
                PredictionReport(
                    severity="info",
                    issue_type="instruction_drift",
                    target=skill.id,
                    risk_score=45,
                    message=(
                        f"High directive density ({skill.metrics.imperative_count} ALWAYS/NEVER/MUST "
                        "statements); later instructions may be ignored."
                    ),
                    suggestion="Consolidate directives and move detailed rules into references/.",
                )
            )

        stale = _stale_references(skill)
        if stale:
            predictions.append(
                PredictionReport(
                    severity="warning" if any(not ref.startswith("http") for ref in stale) else "info",
                    issue_type="stale_reference",
                    target=skill.id,
                    risk_score=50 if any(not ref.startswith("http") for ref in stale) else 30,
                    message=(
                        f"Found {len(stale)} stale or unpinned reference(s) "
                        f"(e.g., {stale[0]})."
                    ),
                    suggestion=(
                        "Fix missing relative paths and pin external URLs to a tag, version, or commit."
                    ),
                    evidence=stale[:3],
                )
            )

    if simulate:
        predictions.extend(simulate_triggers(skills, model=model))

    return predictions


def build_matrix(
    skills: list[SkillNode],
    model: SimilarityModel,
    threshold: float = 0.08,
    limit: int = 100,
) -> list[SimilarityPair]:
    """Build the pairwise similarity rows rendered by the conflict matrix."""

    pairs: list[SimilarityPair] = []
    for i in range(len(skills)):
        for j in range(i + 1, len(skills)):
            similarity = model.cosine(i, j)
            if similarity < threshold:
                continue
            shared = []
            shared_fn = getattr(model, "shared_keywords", None)
            if callable(shared_fn):
                shared = shared_fn(i, j)
            pairs.append(
                SimilarityPair(
                    a=skills[i].id,
                    b=skills[j].id,
                    similarity=similarity,
                    shared_keywords=shared,
                )
            )
    pairs.sort(key=lambda pair: pair.similarity, reverse=True)
    return pairs[:limit]


def build_scorecards(
    skills: list[SkillNode],
    conflicts: list[ConflictReport],
    predictions: list[PredictionReport],
) -> list[RiskScorecard]:
    """Aggregate per-skill risk for the dashboard scorecards."""

    known = {skill.id for skill in skills}
    issues: dict[str, set[str]] = {skill.id: set() for skill in skills}
    risk: dict[str, int] = {skill.id: 0 for skill in skills}
    conflict_count: dict[str, int] = {skill.id: 0 for skill in skills}
    prediction_count: dict[str, int] = {skill.id: 0 for skill in skills}

    for conflict in conflicts:
        base = 70 if conflict.severity == "critical" else 45
        for skill_id in conflict.skills:
            if skill_id not in known:
                continue
            issues[skill_id].add(conflict.conflict_type)
            conflict_count[skill_id] += 1
            risk[skill_id] = max(risk[skill_id], base)

    for prediction in predictions:
        if prediction.target not in known:
            continue
        issues[prediction.target].add(prediction.issue_type)
        prediction_count[prediction.target] += 1
        risk[prediction.target] = max(risk[prediction.target], prediction.risk_score)

    scorecards: list[RiskScorecard] = []
    for skill in skills:
        score = min(100, risk[skill.id] + max(0, conflict_count[skill.id] + prediction_count[skill.id] - 1) * 3)
        severity = "critical" if score >= 70 else "warning" if score >= 40 else "info"
        scorecards.append(
            RiskScorecard(
                skill_id=skill.id,
                risk_score=score,
                severity=severity,
                issues=sorted(issues[skill.id]),
                conflict_count=conflict_count[skill.id],
                prediction_count=prediction_count[skill.id],
            )
        )
    scorecards.sort(key=lambda card: card.risk_score, reverse=True)
    return scorecards


def analyze(
    skills: list[SkillNode],
    token_budget: int = 15000,
    environment: Environment | None = None,
    project_dirs: list[Path] | None = None,
    simulate: bool = True,
) -> ScanResult:
    """Run full conflict evaluation, prediction, scorecards, and matrix."""

    model = build_model([skill_text(skill) for skill in skills])
    environment = environment or load_environment(project_dirs)
    conflicts = evaluate_conflicts(
        skills,
        environment=environment,
        model=model,
        project_dirs=project_dirs,
    )
    predictions = predict_problems(
        skills,
        token_budget=token_budget,
        model=model,
        simulate=simulate,
    )
    return ScanResult(
        skills=skills,
        conflicts=conflicts,
        predictions=predictions,
        total_tokens=sum(skill.token_count for skill in skills),
        token_budget=token_budget,
        scorecards=build_scorecards(skills, conflicts, predictions),
        matrix=build_matrix(skills, model),
    )
