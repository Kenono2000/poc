"""pytest plugin providing YAML spec auto-discovery and Playwright fixtures."""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path
from typing import Any

import pytest

from uitest.config import UITestSettings
from uitest.core.browser import create_context, launch_browser
from uitest.dsl.runner import load_spec, run_spec
from uitest.dsl.schema import TestCaseSpec
from uitest.fixtures.artifacts import capture_failure_artifacts, sanitize_artifact_name
from uitest.fixtures.auth import AuthManager
from uitest.reporting.summary import RunSummary, TestResult, render_console_report

_SUMMARY_KEY = pytest.StashKey[RunSummary]()
_START_TIME_KEY = pytest.StashKey[float]()
_ACTIVE_CONFIG: pytest.Config | None = None
_LOGGER = logging.getLogger(__name__)
_SESSION_PW: Any = None
_SESSION_BROWSER: Any = None
_SESSION_BROWSER_KEY: tuple[str, bool, int] | None = None


def _get_session_browser(settings: UITestSettings) -> Any:
    """Reuse one Playwright browser process per session across isolated contexts."""
    global _SESSION_PW, _SESSION_BROWSER, _SESSION_BROWSER_KEY
    key = (settings.browser, settings.headless, settings.slow_mo_ms)
    if (
        _SESSION_BROWSER is not None
        and _SESSION_BROWSER_KEY == key
        and _SESSION_BROWSER.is_connected()
    ):
        return _SESSION_BROWSER
    _close_session_browser()
    from playwright.sync_api import sync_playwright

    _SESSION_PW = sync_playwright().start()
    _SESSION_BROWSER = launch_browser(_SESSION_PW, settings)
    _SESSION_BROWSER_KEY = key
    return _SESSION_BROWSER


def _close_session_browser() -> None:
    """Tear down the session-scoped Playwright browser and driver if active."""
    global _SESSION_PW, _SESSION_BROWSER, _SESSION_BROWSER_KEY
    browser, pw = _SESSION_BROWSER, _SESSION_PW
    _SESSION_BROWSER = None
    _SESSION_PW = None
    _SESSION_BROWSER_KEY = None
    if browser is not None:
        try:
            browser.close()
        except Exception as exc:
            _LOGGER.debug("Ignoring browser close error during teardown: %s", exc)
    if pw is not None:
        try:
            pw.stop()
        except Exception as exc:
            _LOGGER.debug("Ignoring Playwright stop error during teardown: %s", exc)


class YAMLSpecItem(pytest.Item):
    """Single executable pytest item compiled from a declarative YAML test spec."""

    def __init__(self, name: str, parent: pytest.Collector, spec: TestCaseSpec, params: dict[str, Any]) -> None:
        super().__init__(name, parent)
        self.spec = spec
        self.params = params
        for tag in spec.tags:
            self.add_marker(tag)

    def runtest(self) -> None:
        settings = UITestSettings()
        settings.ensure_dirs()
        auth_manager = AuthManager(settings.auth_dir, ttl_seconds=settings.auth_ttl_seconds)
        role = self.spec.preconditions.auth
        state_path = None
        if role != "anonymous":
            candidate = auth_manager.state_path(role)
            if not auth_manager.is_fresh(role):
                raise RuntimeError(
                    f"Missing or expired auth state for role '{role}' at {candidate}. "
                    "Generate it before running authenticated specs."
                )
            state_path = candidate

        console_errors: list[str] = []
        browser = _get_session_browser(settings)
        context = create_context(browser, settings, storage_state=state_path)
        if settings.trace_on_failure:
            context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = context.new_page()
        page.on(
            "console",
            lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
        )
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        failed = False
        try:
            run_spec(
                page,
                self.spec,
                default_base_url=settings.base_url,
                default_timeout_ms=settings.timeout_ms,
                env=settings.runtime_env(),
                params=self.params,
            )
        except Exception:
            failed = True
            capture_failure_artifacts(
                page,
                context,
                base_dir=settings.artifacts_dir,
                test_name=self.nodeid,
                console_errors=console_errors,
                screenshot=settings.screenshot_on_failure,
                trace=settings.trace_on_failure,
            )
            raise
        finally:
            if settings.pause_seconds > 0 and not settings.headless:
                page.wait_for_timeout(int(settings.pause_seconds * 1000))
            if not failed and settings.trace_on_failure:
                context.tracing.stop()
            context.close()


class YAMLSpecFile(pytest.File):
    """pytest collector for *.yaml / *.yml UI test spec files."""

    def collect(self) -> list[YAMLSpecItem]:
        spec = load_spec(Path(str(self.path)))
        if not spec.params:
            return [YAMLSpecItem.from_parent(self, name=spec.id, spec=spec, params={})]
        items: list[YAMLSpecItem] = []
        for idx, param_set in enumerate(spec.params):
            items.append(YAMLSpecItem.from_parent(self, name=f"{spec.id}[{idx}]", spec=spec, params=param_set))
        return items


def pytest_collect_file(parent: pytest.Collector, file_path: Path) -> YAMLSpecFile | None:
    """Collect declarative YAML specs located inside a 'specs' directory."""
    if file_path.suffix in {".yaml", ".yml"} and "specs" in file_path.parts:
        return YAMLSpecFile.from_parent(parent, path=file_path)
    return None


def pytest_sessionstart(session: pytest.Session) -> None:
    """Initialize RunSummary tracking and assign per-worker RAG_UI_URL if configured."""
    global _ACTIVE_CONFIG
    _ACTIVE_CONFIG = session.config
    urls_raw = os.environ.get("RAG_UI_URLS", "")
    worker = os.environ.get("PYTEST_XDIST_WORKER", "")
    if urls_raw and worker.startswith("gw"):
        urls = [u.strip() for u in urls_raw.split(",") if u.strip()]
        if urls:
            try:
                worker_idx = int(worker[2:])
            except ValueError:
                worker_idx = 0
            os.environ["RAG_UI_URL"] = urls[worker_idx % len(urls)]
    session.config.stash[_SUMMARY_KEY] = RunSummary()
    session.config.stash[_START_TIME_KEY] = time.monotonic()


def _extract_error_line(report: pytest.TestReport) -> str:
    longrepr = getattr(report, "longreprtext", "") or ""
    if not longrepr:
        return ""
    for line in reversed(longrepr.splitlines()):
        stripped = line.strip()
        if stripped.startswith("E "):
            return stripped[2:].strip()
        if stripped and not stripped.startswith("="):
            return stripped
    return ""


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    """Record per-test outcome and metadata into RunSummary."""
    config = _ACTIVE_CONFIG
    if config is None or hasattr(config, "workerinput"):
        return
    summary = config.stash.get(_SUMMARY_KEY, None)
    if summary is None:
        return

    meta = getattr(report, "_uitest_meta", None)
    if not meta:
        props = dict(getattr(report, "user_properties", ()) or ())
        meta = props.get("_uitest_meta", {}) or {}
    duration = round(float(getattr(report, "duration", 0.0)), 3)

    if report.when == "call":
        if report.passed:
            summary.passed += 1
            summary.results.append(
                TestResult(
                    nodeid=report.nodeid,
                    status="PASSED",
                    duration_seconds=duration,
                    spec_id=meta.get("spec_id", ""),
                    name=meta.get("name", ""),
                )
            )
        elif report.failed:
            summary.failed += 1
            summary.failed_tests.append(report.nodeid)
            summary.results.append(
                TestResult(
                    nodeid=report.nodeid,
                    status="FAILED",
                    duration_seconds=duration,
                    spec_id=meta.get("spec_id", ""),
                    name=meta.get("name", ""),
                    error=_extract_error_line(report),
                    artifact_dir=meta.get("artifact_dir", ""),
                )
            )
        elif report.skipped:
            summary.skipped += 1
            summary.results.append(
                TestResult(
                    nodeid=report.nodeid,
                    status="SKIPPED",
                    duration_seconds=duration,
                    spec_id=meta.get("spec_id", ""),
                    name=meta.get("name", ""),
                )
            )
    elif report.when == "setup":
        if report.failed:
            summary.failed += 1
            summary.failed_tests.append(report.nodeid)
            summary.results.append(
                TestResult(
                    nodeid=report.nodeid,
                    status="FAILED",
                    duration_seconds=duration,
                    spec_id=meta.get("spec_id", ""),
                    name=meta.get("name", ""),
                    error=_extract_error_line(report),
                )
            )
        elif report.skipped:
            summary.skipped += 1
            summary.results.append(
                TestResult(
                    nodeid=report.nodeid,
                    status="SKIPPED",
                    duration_seconds=duration,
                    spec_id=meta.get("spec_id", ""),
                    name=meta.get("name", ""),
                )
            )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Any:
    """Attach serializable YAML spec metadata to TestReport (xdist-safe)."""
    outcome = yield
    report = outcome.get_result()
    spec = getattr(item, "spec", None)
    artifact_dir = ""
    if report.failed and report.when == "call":
        settings = UITestSettings()
        artifact_dir = str(settings.artifacts_dir / sanitize_artifact_name(item.nodeid))
    meta = {
        "spec_id": getattr(spec, "id", ""),
        "name": getattr(spec, "name", ""),
        "artifact_dir": artifact_dir,
    }
    report._uitest_meta = meta
    if report.when in {"call", "setup"}:
        report.user_properties.append(("_uitest_meta", meta))


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Close shared browser, write artifacts/summary.json, and print console report."""
    global _ACTIVE_CONFIG
    _close_session_browser()
    if hasattr(session.config, "workerinput"):
        return
    summary = session.config.stash.get(_SUMMARY_KEY, None)
    start_time = session.config.stash.get(_START_TIME_KEY, None)
    _ACTIVE_CONFIG = None
    if summary is None:
        return
    if start_time is not None:
        summary.duration_seconds = round(time.monotonic() - start_time, 3)
    settings = UITestSettings()
    summary_path = settings.artifacts_dir / "summary.json"
    summary.write_json(summary_path)
    render_console_report(summary, summary_path)
