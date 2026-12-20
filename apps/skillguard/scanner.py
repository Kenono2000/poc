"""Skill discovery and SKILL.md parser."""

from __future__ import annotations

import os
import re
from pathlib import Path

import yaml

from skillguard.models import SCOPE_PRIORITY, Frontmatter, Metrics, Scope, SkillNode

BUILTIN_SKILLS_DIR = Path(__file__).resolve().parent / "builtin_skills"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)
IMPERATIVE_RE = re.compile(r"\b(ALWAYS|NEVER|MUST|DO NOT|REQUIRED)\b.*", re.IGNORECASE)
HARDCODED_PATH_RE = re.compile(
    r"(?:[A-Za-z]:[\\/][^\s`\"']+)|(?:/(?:Users|home)/[^\s`\"']+)|(?:\\\\[^\s`\"']+)"
)
NEGATIVE_GUARDRAIL_RE = re.compile(
    r"\b(don't use|do not use|not for|avoid using|skip when|never use|not intended for)\b",
    re.IGNORECASE,
)
URL_RE = re.compile(r"https?://[^\s)`\"'<>]+")
LOCAL_REF_RE = re.compile(r"(?<![\w/])((?:references|scripts|assets|examples)/[\w./-]+)")
MCP_TOOL_RE = re.compile(r"\bmcp__([A-Za-z0-9_]+)__")
MCP_REF_RE = re.compile(r"\bmcp:([a-z0-9][a-z0-9_-]*)", re.IGNORECASE)
SUBAGENT_RE = re.compile(
    r"\b(?:subagent|agent):\s*[`'\"]?([a-z][a-z0-9-]{1,30})[`'\"]?", re.IGNORECASE
)
SUBAGENT_PHRASE_RE = re.compile(
    r"\bsubagent\s+[`'\"]([a-z][a-z0-9-]{1,30})[`'\"]", re.IGNORECASE
)
CLI_RE = re.compile(
    r"\b(?:requires?|needs?|uses?)\s+(?:the\s+)?`([a-z0-9][a-z0-9_.-]{1,30})`"
    r"\s+(?:CLI|command|binary|tool)",
    re.IGNORECASE,
)

_TIKTOKEN_ENCODER = None


def estimate_tokens(text: str) -> int:
    """Estimate token count, using tiktoken when available.

    Falls back to a word/punctuation heuristic that is closer to real tokenizer
    output than the old ``len(text) // 4`` approximation.
    """

    global _TIKTOKEN_ENCODER
    try:
        import tiktoken  # type: ignore[import-not-found]

        if _TIKTOKEN_ENCODER is None:
            _TIKTOKEN_ENCODER = tiktoken.get_encoding("cl100k_base")
        return max(1, len(_TIKTOKEN_ENCODER.encode(text)))
    except Exception:
        units = re.findall(r"\w+|[^\w\s]", text)
        return max(1, round(len(units) * 1.3))


def _as_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [part.strip() for part in re.split(r"[,;\n]", value) if part.strip()]
    if isinstance(value, dict):
        return [str(key).strip() for key in value if str(key).strip()]
    if isinstance(value, (list, tuple, set)):
        result: list[str] = []
        for entry in value:
            if isinstance(entry, dict):
                name = entry.get("name") or entry.get("id")
                if name:
                    result.append(str(name).strip())
            elif entry is not None:
                result.append(str(entry).strip())
        return [entry for entry in result if entry]
    return [str(value).strip()]


def _parse_frontmatter(raw: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(raw)
    if not match:
        return {}, raw
    fm_raw, body = match.group(1), match.group(2)
    try:
        parsed = yaml.safe_load(fm_raw) or {}
    except yaml.YAMLError:
        parsed = {}
    return (parsed if isinstance(parsed, dict) else {}), body


def _extract_references(body: str) -> list[str]:
    references: list[str] = []
    for match in URL_RE.finditer(body):
        url = match.group(0).rstrip(".,;:")
        references.append(url)
    for match in LOCAL_REF_RE.finditer(body):
        reference = match.group(1).rstrip(".,;:")
        references.append(reference)
    return list(dict.fromkeys(references))[:50]


def _extract_dependencies(body: str) -> list[str]:
    dependencies: list[str] = []

    for server in MCP_TOOL_RE.findall(body):
        dependencies.append(f"mcp:{server}")
    for server in MCP_REF_RE.findall(body):
        dependencies.append(f"mcp:{server}")
    for agent in SUBAGENT_RE.findall(body):
        dependencies.append(f"agent:{agent}")
    for agent in SUBAGENT_PHRASE_RE.findall(body):
        dependencies.append(f"agent:{agent}")
    for binary in CLI_RE.findall(body):
        dependencies.append(f"cli:{binary}")

    return list(dict.fromkeys(dependencies))


def parse_skill_file(path: Path, scope: Scope) -> SkillNode | None:
    """Parse a SKILL.md file into a SkillNode."""

    try:
        raw = path.read_text(encoding="utf-8")
        last_modified = path.stat().st_mtime
    except OSError:
        return None

    frontmatter, body = _parse_frontmatter(raw)
    name = str(frontmatter.get("name") or path.parent.name)
    description = str(frontmatter.get("description") or "").strip()

    triggers = _as_list(frontmatter.get("triggers"))
    triggers.extend(_as_list(frontmatter.get("keywords")))
    triggers.extend(_as_list(frontmatter.get("when_to_use") or frontmatter.get("whenToUse")))
    triggers = list(dict.fromkeys(triggers))

    imperative_matches = [match.group(0).strip() for match in IMPERATIVE_RE.finditer(body)]
    imperatives = list(dict.fromkeys(imperative_matches))
    hardcoded_paths = HARDCODED_PATH_RE.findall(body)
    has_guardrail = bool(NEGATIVE_GUARDRAIL_RE.search(description))
    dependencies = _extract_dependencies(body)

    return SkillNode(
        id=f"{scope}:{name}",
        name=name,
        scope=scope,
        path=str(path),
        priority=SCOPE_PRIORITY.get(scope, 0),
        frontmatter=Frontmatter(
            description=description,
            triggers=triggers,
            dependencies=_as_list(frontmatter.get("dependencies"))
            + _as_list(frontmatter.get("requires")),
        ),
        metrics=Metrics(
            token_count=estimate_tokens(raw),
            imperative_count=len(imperative_matches),
            last_modified=last_modified,
        ),
        body=body,
        imperatives=imperatives[:40],
        has_negative_guardrail=has_guardrail,
        hardcoded_paths=list(dict.fromkeys(hardcoded_paths))[:20],
        references=_extract_references(body),
        detected_dependencies=dependencies,
    )


def _project_roots(project_dirs: list[Path]) -> list[tuple[Scope, Path]]:
    roots: list[tuple[Scope, Path]] = []
    for p_dir in project_dirs:
        roots.extend(
            [
                ("project", p_dir / ".agent" / "skills"),
                ("project", p_dir / ".gemini" / "skills"),
                ("project", p_dir / ".claude" / "skills"),
                ("plugin", p_dir / ".agent" / "plugins"),
                ("plugin", p_dir / ".gemini" / "plugins"),
            ]
        )
    return roots


def default_skill_roots(
    project_dir: Path | None = None,
    project_dirs: list[Path] | None = None,
) -> list[tuple[Scope, Path]]:
    """Return standard global, plugin, built-in, and project skill directories."""

    home = Path.home()
    roots: list[tuple[Scope, Path]] = [
        ("global", home / ".gemini" / "config" / "skills"),
        ("global", home / ".agents" / "skills"),
        ("plugin", home / ".gemini" / "plugins"),
        ("plugin", home / ".agents" / "plugins"),
        ("plugin", home / ".claude" / "plugins"),
        ("builtin", BUILTIN_SKILLS_DIR),
    ]

    for raw_dir in os.environ.get("SKILLGUARD_PLUGIN_DIRS", "").split(os.pathsep):
        if raw_dir.strip():
            roots.append(("plugin", Path(raw_dir.strip()).expanduser()))

    dirs: list[Path] = []
    if project_dir:
        dirs.append(project_dir)
    for p_dir in project_dirs or []:
        if p_dir not in dirs:
            dirs.append(p_dir)

    roots.extend(_project_roots(dirs))
    return roots


def scan_skills(
    project_dir: Path | None = None,
    extra_roots: list[tuple[Scope, Path]] | None = None,
    include_defaults: bool = True,
    project_dirs: list[Path] | None = None,
    scopes: list[Scope] | None = None,
) -> list[SkillNode]:
    """Discover and parse all SKILL.md files across configured roots.

    Project roots from ``project_dir``/``project_dirs`` are always scanned.
    ``include_defaults`` controls the shared global/plugin/built-in roots.
    """

    dirs: list[Path] = []
    if project_dir:
        dirs.append(project_dir)
    for p_dir in project_dirs or []:
        if p_dir not in dirs:
            dirs.append(p_dir)

    roots: list[tuple[Scope, Path]] = []
    if include_defaults:
        roots.extend(default_skill_roots())
    roots.extend(_project_roots(dirs))
    if extra_roots:
        roots.extend(extra_roots)

    allowed = set(scopes) if scopes else None
    skills: list[SkillNode] = []
    seen_paths: set[Path] = set()
    id_counts: dict[str, int] = {}

    for scope, root in roots:
        if allowed is not None and scope not in allowed:
            continue
        if not root.exists() or not root.is_dir():
            continue
        for skill_file in sorted(root.rglob("SKILL.md")):
            resolved = skill_file.resolve()
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
            node = parse_skill_file(resolved, scope)
            if node:
                base_id = node.id
                count = id_counts.get(base_id, 0)
                id_counts[base_id] = count + 1
                if count:
                    node.id = f"{base_id}#{count + 1}"
                skills.append(node)

    return sorted(skills, key=lambda s: (-s.priority, s.name.lower(), s.path))
