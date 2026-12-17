"""Typer CLI for SkillGuard."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import typer
import uvicorn
from rich.console import Console
from rich.table import Table

from skillguard import __version__
from skillguard.analyzer import analyze
from skillguard.models import ScanResult
from skillguard.scanner import estimate_tokens, scan_skills
from skillguard.web import create_app

app = typer.Typer(help="SkillGuard: Manage agent skills, evaluate conflicts, and predict problems.")
console = Console()

VALID_SCOPES = {"global", "project", "plugin", "builtin"}
SEVERITY_RANK = {"info": 0, "warning": 1, "critical": 2}


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"skillguard {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        None,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Show the SkillGuard version and exit.",
    ),
) -> None:
    """SkillGuard command group."""


def _should_fail(result: ScanResult, fail_on: str) -> bool:
    threshold = SEVERITY_RANK.get(fail_on)
    if threshold is None or fail_on == "none":
        return False
    severities = [c.severity for c in result.conflicts] + [p.severity for p in result.predictions]
    return any(SEVERITY_RANK.get(severity, 0) >= threshold for severity in severities)


@app.command()
def scan(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON."),
    no_defaults: bool = typer.Option(
        False,
        "--no-defaults",
        help="Only scan the supplied project roots (skip global/plugin/builtin roots).",
    ),
) -> None:
    """List discovered global, plugin, built-in, and project-specific skills."""

    skills = scan_skills(
        project_dirs=[p.resolve() for p in project],
        include_defaults=not no_defaults,
    )
    if as_json:
        typer.echo(json.dumps([s.to_dict() for s in skills], indent=2))
        return

    total_tokens = sum(s.token_count for s in skills)
    global_skills = [s for s in skills if s.scope == "global"]
    project_skills = [s for s in skills if s.scope == "project"]
    other_skills = len(skills) - len(global_skills) - len(project_skills)
    console.print(
        f"[bold cyan]SkillGuard Scan[/bold cyan] — "
        f"[bold]{len(skills)}[/bold] skills "
        f"(global: {len(global_skills)}, project: {len(project_skills)}, other: {other_skills}) | "
        f"[bold]{total_tokens:,}[/bold] tokens\n"
    )

    table = Table(title=f"Discovered Skills ({len(skills)})", title_justify="left", expand=True)
    table.add_column("Scope", style="cyan", no_wrap=True, width=8)
    table.add_column("Priority", justify="right", no_wrap=True, width=8)
    table.add_column("Name", style="bold white", no_wrap=True, ratio=2)
    table.add_column("Tokens", justify="right", no_wrap=True, width=7)
    table.add_column("Guard", justify="center", no_wrap=True, width=6)
    table.add_column("Description", style="dim", no_wrap=True, overflow="ellipsis", ratio=4)
    for skill in skills:
        guard = "[green]yes[/green]" if skill.has_negative_guardrail else "[dim]no[/dim]"
        description = " ".join(skill.description.split())
        table.add_row(
            skill.scope,
            str(skill.priority),
            skill.name,
            f"{skill.token_count:,}",
            guard,
            description,
        )
    console.print(table)


@app.command()
def check(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON."),
    budget: int = typer.Option(15000, "--budget", help="Total token budget for all skills."),
    fail_on: str = typer.Option(
        "none",
        "--fail-on",
        help="Exit with status 1 on findings at or above: none|warning|critical.",
    ),
    simulate: bool = typer.Option(
        True,
        "--simulate/--no-simulate",
        help="Run synthetic trigger simulation.",
    ),
    no_defaults: bool = typer.Option(
        False,
        "--no-defaults",
        help="Only scan the supplied project roots (skip global/plugin/builtin roots).",
    ),
) -> None:
    """Evaluate skill conflicts and predict potential problems."""

    fail_on = fail_on.lower()
    if fail_on not in ("none", "warning", "critical"):
        console.print("[red]--fail-on must be one of: none, warning, critical.[/red]")
        raise typer.Exit(code=2)

    project_dirs = [p.resolve() for p in project]
    skills = scan_skills(project_dirs=project_dirs, include_defaults=not no_defaults)
    result = analyze(skills, token_budget=budget, project_dirs=project_dirs, simulate=simulate)

    if as_json:
        typer.echo(json.dumps(result.to_dict(), indent=2))
    else:
        console.print(
            f"[bold cyan]SkillGuard Check[/bold cyan] — "
            f"Skills: [bold]{len(result.skills)}[/bold] | "
            f"Tokens: [bold]{result.total_tokens:,}[/bold]/{budget:,} | "
            f"Conflicts: [bold]{len(result.conflicts)}[/bold] | "
            f"Predictions: [bold]{len(result.predictions)}[/bold]\n"
        )

        if result.conflicts:
            ctable = Table(
                title=f"Conflicts ({len(result.conflicts)})",
                title_justify="left",
                expand=True,
            )
            ctable.add_column("Sev", style="bold", no_wrap=True, width=9)
            ctable.add_column("Type", no_wrap=True, width=18)
            ctable.add_column("Skills", no_wrap=True, overflow="ellipsis", ratio=2)
            ctable.add_column("Message", no_wrap=True, overflow="ellipsis", ratio=3)
            for conflict in result.conflicts:
                color = "red" if conflict.severity == "critical" else "yellow"
                ctable.add_row(
                    f"[{color}]{conflict.severity}[/{color}]",
                    conflict.conflict_type,
                    ", ".join(conflict.skills),
                    conflict.message,
                )
            console.print(ctable)
            console.print()
        else:
            console.print("[green]No skill conflicts detected.[/green]\n")

        if result.predictions:
            high_preds = [
                p for p in result.predictions if p.severity in ("critical", "warning")
            ]
            info_preds = [p for p in result.predictions if p.severity == "info"]

            if high_preds:
                ptable = Table(
                    title=f"Predicted Problems — Critical & Warning ({len(high_preds)})",
                    title_justify="left",
                    expand=True,
                )
                ptable.add_column("Sev", style="bold", no_wrap=True, width=9)
                ptable.add_column("Risk", justify="right", no_wrap=True, width=5)
                ptable.add_column("Type", no_wrap=True, width=22)
                ptable.add_column("Target", no_wrap=True, overflow="ellipsis", ratio=1)
                ptable.add_column("Message", ratio=3)
                for prediction in high_preds:
                    color = "red" if prediction.severity == "critical" else "yellow"
                    ptable.add_row(
                        f"[{color}]{prediction.severity}[/{color}]",
                        str(prediction.risk_score),
                        prediction.issue_type,
                        prediction.target,
                        prediction.message,
                    )
                console.print(ptable)
                console.print()

            if info_preds:
                global_count = sum(1 for p in info_preds if p.target.startswith("global:"))
                console.print(
                    f"[dim]Info ({len(info_preds)}): {global_count} global, "
                    f"{len(info_preds) - global_count} other findings. "
                    "Run with --json for the full list.[/dim]"
                )
        else:
            console.print("[green]No skill problems predicted.[/green]")

    if _should_fail(result, fail_on):
        raise typer.Exit(code=1)


@app.command()
def compact(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
    scopes: list[str] = typer.Option(
        ["project"],
        "--scope",
        help="Scope(s) to compact: global|project|plugin|builtin (repeatable).",
    ),
    apply: bool = typer.Option(
        False,
        "--apply",
        help="Write changes to disk. Without this flag compact is a safe dry run.",
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Preview changes without writing."),
    backup: bool = typer.Option(
        True,
        "--backup/--no-backup",
        help="Create a .bak copy before modifying a SKILL.md file.",
    ),
    no_defaults: bool = typer.Option(
        False,
        "--no-defaults",
        help="Only scan the supplied project roots (skip global/plugin/builtin roots).",
    ),
) -> None:
    """Strip blank lines and dividers from SKILL.md files to save tokens."""

    normalized_scopes = [scope.lower() for scope in scopes]
    invalid = [scope for scope in normalized_scopes if scope not in VALID_SCOPES]
    if invalid:
        console.print(f"[red]Invalid scope(s): {', '.join(invalid)}. Use global|project|plugin|builtin.[/red]")
        raise typer.Exit(code=2)

    project_dirs = [p.resolve() for p in project]
    skills = scan_skills(
        project_dirs=project_dirs,
        include_defaults=not no_defaults,
        scopes=normalized_scopes,  # type: ignore[arg-type]
    )
    write_changes = apply and not dry_run
    before_tokens = sum(s.token_count for s in skills)
    after_tokens = 0
    changed = 0
    skipped = 0
    preview: list[Path] = []

    for skill in skills:
        path = Path(skill.path)
        original = path.read_text(encoding="utf-8")
        out: list[str] = []
        in_frontmatter = False
        frontmatter_done = False
        for index, line in enumerate(original.splitlines()):
            stripped = line.rstrip()
            if index == 0 and stripped == "---":
                in_frontmatter = True
                out.append(stripped)
                continue
            if in_frontmatter and not frontmatter_done:
                out.append(stripped)
                if stripped == "---":
                    frontmatter_done = True
                    in_frontmatter = False
                continue
            if not stripped or stripped in ("---", "***"):
                continue
            out.append(stripped)
        compacted = "\n".join(out) + "\n"
        if compacted == original:
            skipped += 1
            after_tokens += skill.token_count
            continue
        changed += 1
        preview.append(path)
        after_tokens += estimate_tokens(compacted)
        if write_changes:
            if backup:
                shutil.copy2(path, path.with_name(path.name + ".bak"))
            path.write_text(compacted, encoding="utf-8")

    mode = "Applied" if write_changes else "Dry run"
    console.print(
        f"[bold cyan]SkillGuard Compact ({mode})[/bold cyan] — "
        f"{'Updated' if write_changes else 'Would update'} [bold]{changed}[/bold]/{len(skills)} files "
        f"(unchanged: {skipped}) | "
        f"Tokens: [bold]{before_tokens:,} → {after_tokens:,}[/bold]"
    )
    if preview and not write_changes:
        console.print(
            f"[dim]Preview (first {min(10, len(preview))}): "
            f"{', '.join(str(p) for p in preview[:10])}[/dim]"
        )
        console.print("[dim]Re-run with --apply to write changes (backups created by default).[/dim]")


@app.command()
def ui(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host."),
    port: int = typer.Option(8765, "--port", help="Bind port."),
    budget: int = typer.Option(15000, "--budget", help="Total token budget for all skills."),
    no_defaults: bool = typer.Option(
        False,
        "--no-defaults",
        help="Only scan the supplied project roots (skip global/plugin/builtin roots).",
    ),
) -> None:
    """Launch the embedded SkillGuard web dashboard."""

    web_app = create_app(
        project_dirs=[p.resolve() for p in project],
        token_budget=budget,
        include_defaults=not no_defaults,
    )
    console.print(f"[cyan]SkillGuard Dashboard running at http://{host}:{port}[/cyan]")
    uvicorn.run(web_app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    app()
