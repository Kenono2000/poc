"""pytest plugin providing YAML spec auto-discovery and Playwright fixtures."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from uitest.config import UITestSettings
from uitest.core.browser import create_context, launch_browser
from uitest.dsl.runner import load_spec, run_spec
from uitest.dsl.schema import TestCaseSpec
from uitest.fixtures.artifacts import capture_failure_artifacts
from uitest.fixtures.auth import AuthManager


class YAMLSpecItem(pytest.Item):
    """Single executable pytest item compiled from a declarative YAML test spec."""

    def __init__(self, name: str, parent: pytest.Collector, spec: TestCaseSpec, params: dict[str, Any]) -> None:
        super().__init__(name, parent)
        self.spec = spec
        self.params = params
        for tag in spec.tags:
            self.add_marker(tag)

    def runtest(self) -> None:
        from playwright.sync_api import sync_playwright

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
        with sync_playwright() as pw:
            browser = launch_browser(pw, settings)
            context = create_context(browser, settings, storage_state=state_path)
            if settings.trace_on_failure:
                context.tracing.start(screenshots=True, snapshots=True, sources=True)
            page = context.new_page()
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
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
                if not failed and settings.trace_on_failure:
                    context.tracing.stop()
                context.close()
                browser.close()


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
