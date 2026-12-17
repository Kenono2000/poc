"""Unit tests for SkillGuard."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from skillguard.analyzer import analyze
from skillguard.cli import app
from skillguard.dependencies import Environment, classify_dependency, validate_dependencies
from skillguard.models import SCOPE_PRIORITY
from skillguard.scanner import parse_skill_file, scan_skills
from skillguard.similarity import TfidfModel, tokenize


def _skill(path: Path, name: str, description: str, body: str, extra_fm: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    extra = f"{extra_fm.rstrip()}\n" if extra_fm.strip() else ""
    path.write_text(
        f"---\nname: {name}\ndescription: {description}\n{extra}---\n{body}",
        encoding="utf-8",
    )
    return path


def test_parse_and_conflict_detection(tmp_path: Path) -> None:
    _skill(
        tmp_path / "global" / "my-skill" / "SKILL.md",
        "my-skill",
        "Format markdown files with minimal whitespace rules.",
        "ALWAYS strip blank lines.\n",
    )
    _skill(
        tmp_path / "project" / "my-skill" / "SKILL.md",
        "my-skill",
        "Format markdown files with verbose whitespace rules.",
        "ALWAYS add blank lines.\n",
    )

    skills = scan_skills(
        extra_roots=[("global", tmp_path / "global"), ("project", tmp_path / "project")],
        include_defaults=False,
    )
    assert len(skills) == 2

    result = analyze(skills, simulate=False)
    conflict_types = {c.conflict_type for c in result.conflicts}
    assert "name_collision" in conflict_types
    assert "trigger_overlap" in conflict_types
    assert "rule_contradiction" in conflict_types

    collision = next(c for c in result.conflicts if c.conflict_type == "name_collision")
    assert collision.effective_skill == "project:my-skill"
    assert collision.shadowed_skills == ["global:my-skill"]
    assert collision.type == "name_collision"
    assert collision.involved_skills == collision.skills


def test_predict_problems(tmp_path: Path) -> None:
    skill_file = _skill(
        tmp_path / "SKILL.md",
        "short-skill",
        "Too short",
        "Check C:\\Users\\test\\file.txt\n",
    )
    node = parse_skill_file(skill_file, "project")
    assert node is not None

    result = analyze([node], token_budget=1, simulate=False)
    issue_types = {p.issue_type for p in result.predictions}
    assert "token_bloat" in issue_types
    assert "trigger_ambiguity" in issue_types
    assert "missing_guardrail" in issue_types
    assert "brittle_path" in issue_types


def test_scope_priority_and_scan_order(tmp_path: Path) -> None:
    _skill(
        tmp_path / "global" / "shared" / "SKILL.md",
        "shared",
        "Global definition of a shared skill for testing priority resolution.",
        "Body.\n",
    )
    _skill(
        tmp_path / "project" / "shared" / "SKILL.md",
        "shared",
        "Project definition of a shared skill for testing priority resolution.",
        "Body.\n",
    )
    _skill(
        tmp_path / "plugin" / "shared" / "SKILL.md",
        "shared",
        "Plugin definition of a shared skill for testing priority resolution.",
        "Body.\n",
    )
    _skill(
        tmp_path / "builtin" / "shared" / "SKILL.md",
        "shared",
        "Built-in definition of a shared skill for testing priority resolution.",
        "Body.\n",
    )

    skills = scan_skills(
        extra_roots=[
            ("global", tmp_path / "global"),
            ("project", tmp_path / "project"),
            ("plugin", tmp_path / "plugin"),
            ("builtin", tmp_path / "builtin"),
        ],
        include_defaults=False,
    )
    assert [s.scope for s in skills] == ["project", "global", "plugin", "builtin"]
    assert SCOPE_PRIORITY == {"project": 4, "global": 3, "plugin": 2, "builtin": 1}

    result = analyze(skills, simulate=False)
    collision = next(c for c in result.conflicts if c.conflict_type == "name_collision")
    assert collision.effective_skill == "project:shared"
    assert collision.shadowed_skills == ["global:shared", "plugin:shared", "builtin:shared"]


def test_scanner_extracts_triggers_deps_and_references(tmp_path: Path) -> None:
    skill_file = _skill(
        tmp_path / "demo" / "SKILL.md",
        "demo",
        "Demo skill with explicit triggers and dependencies. Don't use for unrelated work.",
        (
            "Use mcp__github__search and subagent:explore.\n"
            "Requires the `gh` CLI for repository operations.\n"
            "See scripts/run.sh and https://github.com/org/repo for details.\n"
        ),
        extra_fm=(
            "triggers:\n  - demo trigger\n  - second trigger\n"
            "dependencies:\n  - mcp:calendar\n  - cli:git\n"
        ),
    )
    node = parse_skill_file(skill_file, "project")
    assert node is not None
    assert node.frontmatter.triggers == ["demo trigger", "second trigger"]
    assert node.frontmatter.dependencies == ["mcp:calendar", "cli:git"]
    assert node.detected_dependencies == [
        "mcp:github",
        "agent:explore",
        "cli:gh",
    ]
    assert "scripts/run.sh" in node.references
    assert "https://github.com/org/repo" in node.references
    assert node.has_negative_guardrail is True


def test_dependency_validation(tmp_path: Path) -> None:
    skill_file = _skill(
        tmp_path / "deps" / "SKILL.md",
        "dep-skill",
        "Uses external tools that may not exist here. Don't use for unrelated tasks.",
        "Body.\n",
        extra_fm=(
            "dependencies:\n"
            "  - mcp:present-server\n"
            "  - mcp:missing-server\n"
            "  - cli:definitely-not-a-real-binary-xyz\n"
            "  - agent:ghost-agent\n"
        ),
    )
    node = parse_skill_file(skill_file, "project")
    assert node is not None
    environment = Environment(
        mcp_servers={"present-server"},
        agents={"general"},
        config_sources=["test"],
    )
    conflicts = validate_dependencies([node], environment=environment)
    messages = " | ".join(c.message for c in conflicts)
    assert "present-server" not in messages
    assert "missing-server" in messages
    assert "definitely-not-a-real-binary-xyz" in messages
    assert "ghost-agent" in messages
    assert all(c.conflict_type == "missing_dependency" for c in conflicts)

    assert classify_dependency("mcp__srv__tool") == ("mcp", "srv")
    assert classify_dependency("cli:git") == ("cli", "git")
    assert classify_dependency("agent:explore") == ("agent", "explore")
    assert classify_dependency("requests") == ("package", "requests")


def test_similarity_model_orders_overlap() -> None:
    model = TfidfModel(
        [
            "Format markdown files with minimal whitespace rules.",
            "Format markdown files with verbose whitespace rules.",
            "Book a flight to Tokyo for a vacation.",
        ]
    )
    assert model.cosine(0, 1) > 0.5
    assert model.cosine(0, 2) < 0.1
    assert "format" in tokenize("formatting")
    assert tokenize("pytest testing") == ["test", "test"]


def test_simulator_predicts_trigger_failures(tmp_path: Path) -> None:
    mismatched = _skill(
        tmp_path / "charts" / "SKILL.md",
        "chart-maker",
        "Create charts and visualizations for data.",
        "Body.\n",
        extra_fm="triggers:\n  - summarize financial reports\n",
    )
    reports = _skill(
        tmp_path / "reports" / "SKILL.md",
        "report-writer",
        "Summarize financial reports and write summaries.",
        "Body.\n",
        extra_fm="triggers:\n  - summarize financial reports\n",
    )
    skills = scan_skills(
        extra_roots=[("project", tmp_path)],
        include_defaults=False,
    )
    by_path = {Path(s.path): s for s in skills}
    assert Path(mismatched).resolve() in {p.resolve() for p in by_path}
    assert Path(reports).resolve() in {p.resolve() for p in by_path}

    result = analyze(skills, simulate=True)
    issue_types = {p.issue_type for p in result.predictions}
    assert "false_negative_trigger" in issue_types or "false_positive_trigger" in issue_types


def test_stale_reference_and_instruction_drift(tmp_path: Path) -> None:
    body = (
        "See references/missing.md and https://github.com/org/repo for details.\n"
        + ("recipe cooking kitchen ingredients oven bake " * 30)
        + "\n"
    )
    skill_file = _skill(
        tmp_path / "drift" / "SKILL.md",
        "drift-skill",
        "Create charts and visualizations for data.",
        body,
    )
    node = parse_skill_file(skill_file, "project")
    assert node is not None
    result = analyze([node], simulate=False)
    issue_types = {p.issue_type for p in result.predictions}
    assert "stale_reference" in issue_types
    assert "instruction_drift" in issue_types


def test_scan_result_serialization_shape(tmp_path: Path) -> None:
    _skill(
        tmp_path / "s" / "SKILL.md",
        "serial",
        "Serialize reports and audit output. Don't use for unrelated tasks.",
        "ALWAYS verify output.\n",
    )
    skills = scan_skills(extra_roots=[("project", tmp_path)], include_defaults=False)
    data = analyze(skills, simulate=False).to_dict()
    assert set(data) >= {
        "skills",
        "conflicts",
        "predictions",
        "scorecards",
        "matrix",
        "total_tokens",
        "token_budget",
        "generated_at",
    }
    skill = data["skills"][0]
    assert set(skill) >= {"id", "name", "scope", "path", "priority", "frontmatter", "metrics", "body"}
    assert "token_count" in skill["metrics"]


def test_cli_compact_dry_run_and_apply(tmp_path: Path) -> None:
    skill_file = _skill(
        tmp_path / ".agent" / "skills" / "compact-me" / "SKILL.md",
        "compact-me",
        "A skill used to test the compact command behavior safely.",
        "ALWAYS keep this line.\n\n\nSecond line.\n\n---\n\nThird line.\n",
    )
    original = skill_file.read_text(encoding="utf-8")
    runner = CliRunner()

    dry = runner.invoke(
        app,
        ["compact", "--project", str(tmp_path), "--no-defaults"],
    )
    assert dry.exit_code == 0, dry.output
    assert skill_file.read_text(encoding="utf-8") == original

    applied = runner.invoke(
        app,
        ["compact", "--project", str(tmp_path), "--no-defaults", "--apply"],
    )
    assert applied.exit_code == 0, applied.output
    compacted = skill_file.read_text(encoding="utf-8")
    assert "Second line." in compacted
    assert "\n\n\n" not in compacted
    backup = skill_file.with_name(skill_file.name + ".bak")
    assert backup.exists()
    assert backup.read_text(encoding="utf-8") == original


def test_cli_check_fail_on_exit_code(tmp_path: Path) -> None:
    _skill(
        tmp_path / ".agent" / "skills" / "a" / "SKILL.md",
        "dup",
        "First duplicate skill description for exit code testing.",
        "Body.\n",
    )
    _skill(
        tmp_path / ".gemini" / "skills" / "b" / "SKILL.md",
        "dup",
        "Second duplicate skill description for exit code testing.",
        "Body.\n",
    )
    runner = CliRunner()
    ok = runner.invoke(
        app,
        ["check", "--project", str(tmp_path), "--no-defaults", "--json"],
    )
    assert ok.exit_code == 0, ok.output
    payload = json.loads(ok.output)
    assert any(c["type"] == "name_collision" for c in payload["conflicts"])
    assert len({skill["id"] for skill in payload["skills"]}) == 2

    failed = runner.invoke(
        app,
        [
            "check",
            "--project",
            str(tmp_path),
            "--no-defaults",
            "--fail-on",
            "critical",
            "--json",
        ],
    )
    assert failed.exit_code == 1, failed.output
