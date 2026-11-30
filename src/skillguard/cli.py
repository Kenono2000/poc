"""Typer CLI for SkillGuard."""

import json
from pathlib import Path

import typer
import uvicorn
from rich.console import Console
from rich.table import Table

from skillguard.analyzer import analyze
from skillguard.scanner import scan_skills
from skillguard.web import create_app

app = typer.Typer(help="SkillGuard: Manage agent skills, evaluate conflicts, and predict problems.")
console = Console()


@app.command()
def scan(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON."),
) -> None:
    """List discovered global and project-specific skills."""
    skills = scan_skills(project_dirs=[p.resolve() for p in project])
    if as_json:
        typer.echo(json.dumps([s.to_dict() for s in skills], indent=2))
        return

    total_tokens = sum(s.token_count for s in skills)
    global_skills = [s for s in skills if s.scope == "global"]
    project_skills = [s for s in skills if s.scope != "global"]
    console.print(
        f"[bold cyan]SkillGuard Scan[/bold cyan] — "
        f"[bold]{len(skills)}[/bold] skills "
        f"(global: {len(global_skills)}, project: {len(project_skills)}) | "
        f"[bold]{total_tokens:,}[/bold] tokens\n"
    )

    table = Table(title=f"Discovered Skills ({len(skills)})", title_justify="left", expand=True)
    table.add_column("Scope", style="cyan", no_wrap=True, width=8)
    table.add_column("Name", style="bold white", no_wrap=True, ratio=2)
    table.add_column("Tokens", justify="right", no_wrap=True, width=7)
    table.add_column("Guard", justify="center", no_wrap=True, width=6)
    table.add_column("Description", style="dim", no_wrap=True, overflow="ellipsis", ratio=4)
    for s in skills:
        guard = "[green]yes[/green]" if s.has_negative_guardrail else "[dim]no[/dim]"
        desc = " ".join(s.description.split())
        table.add_row(s.scope, s.name, f"{s.token_count:,}", guard, desc)
    console.print(table)


@app.command()
def check(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON."),
) -> None:
    """Evaluate skill conflicts and predict potential problems."""
    skills = scan_skills(project_dirs=[p.resolve() for p in project])
    result = analyze(skills)

    if as_json:
        typer.echo(json.dumps(result.to_dict(), indent=2))
        return

    console.print(
        f"[bold cyan]SkillGuard Check[/bold cyan] — "
        f"Skills: [bold]{len(result.skills)}[/bold] | "
        f"Tokens: [bold]{result.total_tokens:,}[/bold] | "
        f"Conflicts: [bold]{len(result.conflicts)}[/bold] | "
        f"Predictions: [bold]{len(result.predictions)}[/bold]\n"
    )

    if result.conflicts:
        ctable = Table(title=f"Conflicts ({len(result.conflicts)})", title_justify="left", expand=True)
        ctable.add_column("Sev", style="bold", no_wrap=True, width=9)
        ctable.add_column("Type", no_wrap=True, width=16)
        ctable.add_column("Skills", no_wrap=True, overflow="ellipsis", ratio=2)
        ctable.add_column("Message", no_wrap=True, overflow="ellipsis", ratio=3)
        for c in result.conflicts:
            color = "red" if c.severity == "critical" else "yellow"
            ctable.add_row(
                f"[{color}]{c.severity}[/{color}]",
                c.conflict_type,
                ", ".join(c.skills),
                c.message,
            )
        console.print(ctable)
        console.print()
    else:
        console.print("[green]No skill conflicts detected.[/green]\n")

    if result.predictions:
        high_preds = [p for p in result.predictions if p.severity in ("critical", "warning")]
        info_preds = [p for p in result.predictions if p.severity == "info"]

        if high_preds:
            ptable = Table(
                title=f"Predicted Problems — Critical & Warning ({len(high_preds)})",
                title_justify="left",
                expand=True,
            )
            ptable.add_column("Sev", style="bold", no_wrap=True, width=9)
            ptable.add_column("Risk", justify="right", no_wrap=True, width=5)
            ptable.add_column("Target", no_wrap=True, overflow="ellipsis", ratio=1)
            ptable.add_column("Message", ratio=3)
            for p in high_preds:
                color = "red" if p.severity == "critical" else "yellow"
                ptable.add_row(f"[{color}]{p.severity}[/{color}]", str(p.risk_score), p.target, p.message)
            console.print(ptable)
            console.print()

        if info_preds:
            g_count = sum(1 for p in info_preds if p.target.startswith("global:"))
            p_count = len(info_preds) - g_count
            console.print(
                f"[dim]Info ({len(info_preds)}): {g_count} global, {p_count} project skills missing "
                f"negative guardrail ('Don't use for...'). Run with --json for full list.[/dim]"
            )
    else:
        console.print("[green]No skill problems predicted.[/green]")


@app.command()
def compact(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
) -> None:
    """Compact all discovered SKILL.md files by stripping blank lines and dividers."""
    skills = scan_skills(project_dirs=[p.resolve() for p in project])
    before_tokens = sum(s.token_count for s in skills)
    changed = 0
    for s in skills:
        p = Path(s.path)
        original = p.read_text(encoding="utf-8")
        out: list[str] = []
        in_fm = False
        fm_done = False
        for i, line in enumerate(original.splitlines()):
            stripped = line.rstrip()
            if i == 0 and stripped == "---":
                in_fm = True
                out.append(stripped)
                continue
            if in_fm and not fm_done:
                out.append(stripped)
                if stripped == "---":
                    fm_done = True
                    in_fm = False
                continue
            if not stripped or stripped in ("---", "***"):
                continue
            out.append(stripped)
        compacted = "\n".join(out) + "\n"
        if compacted != original:
            p.write_text(compacted, encoding="utf-8")
            changed += 1
    after_tokens = sum(s.token_count for s in scan_skills(project_dirs=[p.resolve() for p in project]))
    console.print(
        f"[bold cyan]SkillGuard Compact[/bold cyan] — "
        f"Updated [bold]{changed}[/bold]/{len(skills)} files | "
        f"Tokens: [bold]{before_tokens:,} → {after_tokens:,}[/bold]"
    )


@app.command()
def ui(
    project: list[Path] = typer.Option([Path(".")], "--project", "-p", help="Project root directory."),
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host."),
    port: int = typer.Option(8765, "--port", help="Bind port."),
) -> None:
    """Launch the embedded SkillGuard web dashboard."""
    web_app = create_app(project_dirs=[p.resolve() for p in project])
    console.print(f"[cyan]SkillGuard Dashboard running at http://{host}:{port}[/cyan]")
    uvicorn.run(web_app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    app()

