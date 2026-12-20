"""Data models for SkillGuard."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Literal

Scope = Literal["global", "project", "plugin", "builtin"]
Severity = Literal["critical", "warning", "info"]
ConflictType = Literal[
    "name_collision",
    "trigger_overlap",
    "rule_contradiction",
    "missing_dependency",
]
IssueType = Literal[
    "token_bloat",
    "trigger_ambiguity",
    "missing_guardrail",
    "brittle_path",
    "false_positive_trigger",
    "false_negative_trigger",
    "instruction_drift",
    "stale_reference",
]

#: Resolution order documented in the README: Project > Global > Plugin > Built-in.
SCOPE_PRIORITY: dict[str, int] = {
    "project": 4,
    "global": 3,
    "plugin": 2,
    "builtin": 1,
}


@dataclass
class Frontmatter:
    """Normalized YAML frontmatter of a SKILL.md file."""

    description: str = ""
    triggers: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Metrics:
    """Cheap measurements used by the prediction engine."""

    token_count: int = 0
    imperative_count: int = 0
    last_modified: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class SkillNode:
    """Represents a parsed SKILL.md file."""

    id: str
    name: str
    scope: Scope
    path: str
    priority: int
    frontmatter: Frontmatter = field(default_factory=Frontmatter)
    metrics: Metrics = field(default_factory=Metrics)
    body: str = ""
    imperatives: list[str] = field(default_factory=list)
    has_negative_guardrail: bool = False
    hardcoded_paths: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)
    detected_dependencies: list[str] = field(default_factory=list)

    # Backwards-compatible accessors kept for callers and third-party scripts.
    @property
    def description(self) -> str:
        return self.frontmatter.description

    @property
    def triggers(self) -> list[str]:
        return self.frontmatter.triggers

    @property
    def dependencies(self) -> list[str]:
        return self.frontmatter.dependencies

    @property
    def token_count(self) -> int:
        return self.metrics.token_count

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "scope": self.scope,
            "path": self.path,
            "priority": self.priority,
            "frontmatter": self.frontmatter.to_dict(),
            "metrics": self.metrics.to_dict(),
            "body": self.body,
            "imperatives": list(self.imperatives),
            "has_negative_guardrail": self.has_negative_guardrail,
            "hardcoded_paths": list(self.hardcoded_paths),
            "references": list(self.references),
            "detected_dependencies": list(self.detected_dependencies),
        }


@dataclass
class ConflictReport:
    """Represents a detected conflict between two or more skills."""

    severity: Severity
    conflict_type: ConflictType
    skills: list[str]
    message: str
    suggestion: str
    similarity: float | None = None
    effective_skill: str | None = None
    shadowed_skills: list[str] = field(default_factory=list)

    # README-compatible aliases.
    @property
    def type(self) -> ConflictType:
        return self.conflict_type

    @property
    def involved_skills(self) -> list[str]:
        return self.skills

    @property
    def explanation(self) -> str:
        return self.message

    @property
    def suggested_resolution(self) -> str:
        return self.suggestion

    def to_dict(self) -> dict:
        return {
            "severity": self.severity,
            "type": self.conflict_type,
            "involvedSkills": list(self.skills),
            "explanation": self.message,
            "suggestedResolution": self.suggestion,
            "similarity": round(self.similarity, 3) if self.similarity is not None else None,
            "effectiveSkill": self.effective_skill,
            "shadowedSkills": list(self.shadowed_skills),
        }


@dataclass
class PredictionReport:
    """Represents a predicted problem for a skill or the overall registry."""

    severity: Severity
    issue_type: IssueType
    target: str
    risk_score: int
    message: str
    suggestion: str
    evidence: list[str] = field(default_factory=list)

    # README-compatible aliases.
    @property
    def riskScore(self) -> int:  # noqa: N802 - intentional alias
        return self.risk_score

    @property
    def predicted_issues(self) -> list[str]:
        return [self.issue_type]

    def to_dict(self) -> dict:
        return {
            "severity": self.severity,
            "issueType": self.issue_type,
            "target": self.target,
            "riskScore": self.risk_score,
            "message": self.message,
            "suggestion": self.suggestion,
            "evidence": list(self.evidence),
        }


@dataclass
class RiskScorecard:
    """Aggregated per-skill risk used by the dashboard scorecards."""

    skill_id: str
    risk_score: int
    severity: Severity
    issues: list[str] = field(default_factory=list)
    conflict_count: int = 0
    prediction_count: int = 0

    def to_dict(self) -> dict:
        return {
            "skillId": self.skill_id,
            "riskScore": self.risk_score,
            "severity": self.severity,
            "issues": list(self.issues),
            "conflictCount": self.conflict_count,
            "predictionCount": self.prediction_count,
        }


@dataclass
class SimilarityPair:
    """Pairwise similarity row rendered by the conflict matrix."""

    a: str
    b: str
    similarity: float
    shared_keywords: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "a": self.a,
            "b": self.b,
            "similarity": round(self.similarity, 3),
            "sharedKeywords": list(self.shared_keywords),
        }


@dataclass
class ScanResult:
    """Aggregated result of scanning, conflict evaluation, and prediction."""

    skills: list[SkillNode]
    conflicts: list[ConflictReport]
    predictions: list[PredictionReport]
    total_tokens: int
    token_budget: int = 15000
    scorecards: list[RiskScorecard] = field(default_factory=list)
    matrix: list[SimilarityPair] = field(default_factory=list)
    generated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )

    def to_dict(self) -> dict:
        return {
            "skills": [s.to_dict() for s in self.skills],
            "conflicts": [c.to_dict() for c in self.conflicts],
            "predictions": [p.to_dict() for p in self.predictions],
            "scorecards": [s.to_dict() for s in self.scorecards],
            "matrix": [m.to_dict() for m in self.matrix],
            "total_tokens": self.total_tokens,
            "token_budget": self.token_budget,
            "generated_at": self.generated_at,
        }
