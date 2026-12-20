"""Structured JSON summary and Rich console report renderer for UI test runs."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


@dataclass
class TestResult:
    """Outcome record for a single executed UI test case."""

    nodeid: str
    status: str
    duration_seconds: float = 0.0
    spec_id: str = ""
    name: str = ""
    error: str = ""
    artifact_dir: str = ""


@dataclass
class RunSummary:
    """Aggregated outcome metrics and per-test details for a UI test run."""

    passed: int = 0
    failed: int = 0
    skipped: int = 0
    duration_seconds: float = 0.0
    failed_tests: list[str] = field(default_factory=list)
    results: list[TestResult] = field(default_factory=list)

    @property
    def total(self) -> int:
        return self.passed + self.failed + self.skipped

    @property
    def pass_rate(self) -> float:
        return round((self.passed / self.total) * 100.0, 1) if self.total else 0.0

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["total"] = self.total
        payload["pass_rate"] = self.pass_rate
        return payload

    def write_json(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return path


def _status_badge(status: str) -> Text:
    upper = status.upper()
    if upper == "PASSED":
        return Text("PASS", style="bold green")
    if upper == "FAILED":
        return Text("FAIL", style="bold red")
    return Text("SKIP", style="bold yellow")


def _truncate(text: str, limit: int = 90) -> str:
    compact = " ".join(text.split())
    return compact if len(compact) <= limit else compact[: limit - 3] + "..."


def render_console_report(summary: RunSummary, summary_path: Path, console: Console | None = None) -> None:
    """Render a color-coded Rich summary panel and per-test table to the console."""
    out = console or Console()
    overall_style = "green" if summary.failed == 0 and summary.total > 0 else ("red" if summary.failed else "yellow")
    overall_label = "ALL PASSED" if summary.failed == 0 and summary.total > 0 else (
        "FAILED" if summary.failed else "NO TESTS RUN"
    )

    stats = (
        f"[bold {overall_style}]{overall_label}[/bold {overall_style}]  |  "
        f"[green]Passed: {summary.passed}[/green]  "
        f"[red]Failed: {summary.failed}[/red]  "
        f"[yellow]Skipped: {summary.skipped}[/yellow]  "
        f"Total: {summary.total}  ({summary.pass_rate}%)  |  "
        f"Duration: {summary.duration_seconds:.2f}s"
    )
    out.print()
    out.print(Panel.fit(stats, title="Web UI Tester Summary", border_style=overall_style))

    if summary.results:
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Status", width=6)
        table.add_column("ID", style="cyan", no_wrap=True)
        table.add_column("Test Case")
        table.add_column("Time", justify="right", no_wrap=True)
        table.add_column("Details / Artifacts")

        for item in summary.results:
            label = item.name or item.nodeid
            spec_id = item.spec_id or "-"
            details_parts: list[str] = []
            if item.error:
                details_parts.append(f"[red]{_truncate(item.error)}[/red]")
            if item.artifact_dir:
                details_parts.append(f"[dim]{item.artifact_dir}[/dim]")
            details = "\n".join(details_parts) if details_parts else "[dim]-[/dim]"
            table.add_row(
                _status_badge(item.status),
                spec_id,
                label,
                f"{item.duration_seconds:.2f}s",
                details,
            )
        out.print(table)

    out.print(f"[dim]Summary JSON:[/dim] {summary_path}")
    for item in summary.results:
        if item.status.upper() == "FAILED" and item.artifact_dir:
            trace_path = Path(item.artifact_dir) / "trace.zip"
            out.print(f"[dim]Inspect trace:[/dim] uv run playwright show-trace {trace_path}")
