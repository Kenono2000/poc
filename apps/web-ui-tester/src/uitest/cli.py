"""Typer CLI entrypoint for web-ui-tester."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import typer
from rich.console import Console
from rich.table import Table

from uitest.config import UITestSettings
from uitest.dsl.runner import discover_specs, load_spec
from uitest.fixtures.auth import AuthManager

app = typer.Typer(name="uitest", help="Playwright + pytest + YAML web UI automated testing tool.")
console = Console()


@app.command()
def validate(path: Path = typer.Argument(Path("tests/specs"), help="YAML spec file or directory.")) -> None:
    """Validate declarative YAML UI test specifications against the Pydantic schema."""
    files = discover_specs(path)
    if not files:
        console.print(f"[yellow]No YAML specs found at {path}[/yellow]")
        raise typer.Exit(code=1)

    errors = 0
    for spec_file in files:
        try:
            spec = load_spec(spec_file)
            console.print(f"[green]OK[/green] {spec_file} ({spec.id}: {len(spec.steps)} steps)")
        except Exception as exc:
            errors += 1
            console.print(f"[red]INVALID[/red] {spec_file}: {exc}")

    if errors:
        raise typer.Exit(code=1)


@app.command(name="list")
def list_specs(path: Path = typer.Argument(Path("tests/specs"), help="YAML spec file or directory.")) -> None:
    """Display discovered YAML test cases in a summary table."""
    files = discover_specs(path)
    table = Table(title="Discovered UI Test Specs")
    table.add_column("ID", style="cyan")
    table.add_column("Name")
    table.add_column("Auth")
    table.add_column("Tags")
    table.add_column("File", style="dim")

    for spec_file in files:
        spec = load_spec(spec_file)
        table.add_row(spec.id, spec.name, spec.preconditions.auth, ", ".join(spec.tags), str(spec_file))

    console.print(table)


@app.command()
def run(
    target: str = typer.Argument("tests", help="pytest path (tests/, test file, or YAML spec dir)."),
    marker: str | None = typer.Option(None, "-m", "--marker", help="Run only tests matching pytest marker."),
    workers: str | None = typer.Option(None, "-n", "--workers", help="Parallel worker count (e.g. 'auto' or '4')."),
    html_report: Path | None = typer.Option(None, "--html", help="Optional pytest-html report output path."),
) -> None:
    """Execute UI tests via pytest with the built-in YAML spec collector plugin."""
    args: list[str] = [target, "-p", "uitest.pytest_plugin"]
    if marker:
        args.extend(["-m", marker])
    if workers:
        args.extend(["-n", workers])
    if html_report:
        html_report.parent.mkdir(parents=True, exist_ok=True)
        args.extend(["--html", str(html_report), "--self-contained-html"])
    raise typer.Exit(code=pytest.main(args))


@app.command(name="clear-auth")
def clear_auth(
    role: str | None = typer.Option(None, "--role", help="Clear cached storage_state for one role."),
) -> None:
    """Remove cached Playwright storage_state files."""
    settings = UITestSettings()
    manager = AuthManager(settings.auth_dir, ttl_seconds=settings.auth_ttl_seconds)
    removed = manager.clear(role)
    console.print(f"Removed {removed} auth state file(s) from {settings.auth_dir}.")


if __name__ == "__main__":
    sys.exit(app())
