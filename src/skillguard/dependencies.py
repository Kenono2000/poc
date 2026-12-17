"""Dependency and environment validation.

Skills frequently reference MCP servers, CLI binaries, and subagents that may
not exist on the current machine. This module discovers the active environment
and reports dependencies that cannot be resolved.
"""

from __future__ import annotations

import json
import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from skillguard.models import ConflictReport, SkillNode

KNOWN_AGENTS = {"explore", "general", "build", "plan", "review", "test"}


@dataclass
class Environment:
    """Resolved capabilities available to skills on this machine."""

    mcp_servers: set[str] = field(default_factory=set)
    agents: set[str] = field(default_factory=set)
    config_sources: list[str] = field(default_factory=list)

    @property
    def loaded(self) -> bool:
        return bool(self.config_sources)

    def to_dict(self) -> dict:
        return {
            "mcpServers": sorted(self.mcp_servers),
            "agents": sorted(self.agents),
            "configSources": list(self.config_sources),
        }


def _read_json(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _add_mcp_servers(data: dict, environment: Environment) -> None:
    for key in ("mcpServers", "mcp_servers", "mcp"):
        value = data.get(key)
        if isinstance(value, dict):
            environment.mcp_servers.update(str(name) for name in value)
        elif isinstance(value, list):
            for entry in value:
                if isinstance(entry, str):
                    environment.mcp_servers.add(entry)
                elif isinstance(entry, dict) and "name" in entry:
                    environment.mcp_servers.add(str(entry["name"]))


def _add_agents(data: dict, environment: Environment) -> None:
    for key in ("agents", "subagents", "agent"):
        value = data.get(key)
        if isinstance(value, dict):
            environment.agents.update(str(name) for name in value)
        elif isinstance(value, list):
            for entry in value:
                if isinstance(entry, str):
                    environment.agents.add(entry)
                elif isinstance(entry, dict) and "name" in entry:
                    environment.agents.add(str(entry["name"]))


def _config_paths(project_dirs: list[Path]) -> list[Path]:
    home = Path.home()
    paths = [
        home / ".gemini" / "settings.json",
        home / ".agents" / "settings.json",
        home / ".config" / "opencode" / "opencode.json",
        home / ".claude" / "settings.json",
        home / ".mcp.json",
    ]
    for project_dir in project_dirs:
        paths.extend(
            [
                project_dir / ".gemini" / "settings.json",
                project_dir / ".agent" / "settings.json",
                project_dir / ".opencode" / "opencode.json",
                project_dir / "opencode.json",
                project_dir / ".mcp.json",
                project_dir / ".claude" / "settings.json",
            ]
        )
    return paths


def load_environment(project_dirs: list[Path] | None = None) -> Environment:
    """Load MCP servers and agents from common workspace config files."""

    environment = Environment(agents=set(KNOWN_AGENTS))
    for path in _config_paths(project_dirs or []):
        data = _read_json(path)
        if data is None:
            continue
        environment.config_sources.append(str(path))
        _add_mcp_servers(data, environment)
        _add_agents(data, environment)

    if servers := os.environ.get("SKILLGUARD_MCP_SERVERS"):
        environment.mcp_servers.update(part.strip() for part in servers.split(",") if part.strip())
    if agents := os.environ.get("SKILLGUARD_AGENTS"):
        environment.agents.update(part.strip() for part in agents.split(",") if part.strip())
    return environment


def classify_dependency(dependency: str) -> tuple[str, str]:
    """Return ``(kind, name)`` for a dependency declaration.

    Explicit prefixes are supported: ``mcp:``, ``cli:``, ``agent:`` and
    ``package:``. Bare values are treated as packages and are not validated.
    """

    value = dependency.strip()
    lowered = value.lower()
    if lowered.startswith("mcp__"):
        parts = value.split("__")
        return "mcp", parts[1] if len(parts) > 1 else value
    for prefix in ("mcp:", "mcp/", "server:"):
        if lowered.startswith(prefix):
            return "mcp", value[len(prefix):].strip()
    for prefix in ("cli:", "bin:", "command:", "tool:"):
        if lowered.startswith(prefix):
            return "cli", value[len(prefix):].strip()
    for prefix in ("agent:", "subagent:"):
        if lowered.startswith(prefix):
            return "agent", value[len(prefix):].strip()
    for prefix in ("package:", "pkg:", "pip:"):
        if lowered.startswith(prefix):
            return "package", value[len(prefix):].strip()
    return "package", value


def validate_dependencies(
    skills: list[SkillNode],
    environment: Environment | None = None,
) -> list[ConflictReport]:
    """Flag dependencies that the current environment cannot resolve."""

    environment = environment or load_environment()
    conflicts: list[ConflictReport] = []

    for skill in skills:
        declarations = list(dict.fromkeys([*skill.dependencies, *skill.detected_dependencies]))
        for declaration in declarations:
            kind, name = classify_dependency(declaration)
            if not name:
                continue

            if kind == "mcp":
                if name not in environment.mcp_servers:
                    conflicts.append(
                        ConflictReport(
                            severity="warning",
                            conflict_type="missing_dependency",
                            skills=[skill.id],
                            message=(
                                f"Skill references MCP server '{name}', but it is not present in "
                                f"the active MCP configuration."
                            ),
                            suggestion=(
                                "Install/configure the MCP server, or remove the reference and add a "
                                "fallback path to the skill."
                            ),
                        )
                    )
            elif kind == "cli":
                if shutil.which(name) is None:
                    conflicts.append(
                        ConflictReport(
                            severity="warning",
                            conflict_type="missing_dependency",
                            skills=[skill.id],
                            message=f"Skill requires CLI binary '{name}', which is not on PATH.",
                            suggestion=(
                                f"Install '{name}' or document a fallback that works without it."
                            ),
                        )
                    )
            elif kind == "agent":
                if name not in environment.agents:
                    conflicts.append(
                        ConflictReport(
                            severity="warning",
                            conflict_type="missing_dependency",
                            skills=[skill.id],
                            message=(
                                f"Skill references subagent '{name}', but it is not defined in the "
                                f"active agent configuration."
                            ),
                            suggestion="Define the subagent or replace it with an existing agent.",
                        )
                    )

    return conflicts
