"""Failure artifact helpers: Playwright traces, screenshots, and console errors."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def sanitize_artifact_name(test_name: str) -> str:
    """Convert a pytest node name into a filesystem-safe directory name."""
    cleaned = _SAFE_NAME_RE.sub("_", test_name).strip("_")
    return cleaned or "unnamed_test"


def artifact_dir_for(base_dir: Path, test_name: str) -> Path:
    """Create and return the per-test artifact directory."""
    target = base_dir / sanitize_artifact_name(test_name)
    target.mkdir(parents=True, exist_ok=True)
    return target


def capture_failure_artifacts(
    page: Any,
    context: Any,
    *,
    base_dir: Path,
    test_name: str,
    console_errors: list[str] | None = None,
    screenshot: bool = True,
    trace: bool = True,
) -> Path:
    """Persist screenshot, Playwright trace zip, and console errors for a failed test."""
    target = artifact_dir_for(base_dir, test_name)
    if screenshot:
        page.screenshot(path=str(target / "failure.png"), full_page=True)
    if trace:
        context.tracing.stop(path=str(target / "trace.zip"))
    if console_errors:
        (target / "console_errors.txt").write_text("\n".join(console_errors), encoding="utf-8")
    return target
