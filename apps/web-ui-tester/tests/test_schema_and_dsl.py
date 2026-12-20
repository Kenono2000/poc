"""Offline unit tests for schema validation, DSL runner, locators, and auth caching."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from uitest.config import UITestSettings
from uitest.core.locators import resolve_locator
from uitest.dsl.runner import discover_specs, load_spec, run_spec
from uitest.dsl.schema import LocatorSpec, TestCaseSpec, interpolate_value
from uitest.fixtures.artifacts import sanitize_artifact_name
from uitest.fixtures.auth import AuthManager
from uitest.reporting.summary import RunSummary


class FakeLocator:
    def __init__(self, description: str, calls: list[tuple[str, Any]]) -> None:
        self.description = description
        self.calls = calls

    def click(self, *, timeout: int | None = None) -> None:
        self.calls.append(("click", self.description, timeout))

    def fill(self, value: str, *, timeout: int | None = None) -> None:
        self.calls.append(("fill", self.description, value, timeout))

    def select_option(self, value: str, *, timeout: int | None = None) -> None:
        self.calls.append(("select", self.description, value, timeout))

    def check(self, *, timeout: int | None = None) -> None:
        self.calls.append(("check", self.description, timeout))

    def uncheck(self, *, timeout: int | None = None) -> None:
        self.calls.append(("uncheck", self.description, timeout))

    def press(self, key: str, *, timeout: int | None = None) -> None:
        self.calls.append(("press", self.description, key, timeout))

    def wait_for(self, *, state: str, timeout: int | None = None) -> None:
        self.calls.append(("wait_for", self.description, state, timeout))


class FakePage:
    def __init__(self) -> None:
        self.calls: list[tuple[Any, ...]] = []

    def goto(self, url: str, *, timeout: int | None = None) -> None:
        self.calls.append(("goto", url, timeout))

    def wait_for_url(self, pattern: str, *, timeout: int | None = None) -> None:
        self.calls.append(("wait_for_url", pattern, timeout))

    def get_by_role(self, role: str, **kwargs: Any) -> FakeLocator:
        return FakeLocator(f"role:{role}:{kwargs}", self.calls)

    def get_by_label(self, label: str, *, exact: bool = False) -> FakeLocator:
        return FakeLocator(f"label:{label}:exact={exact}", self.calls)

    def get_by_placeholder(self, text: str, *, exact: bool = False) -> FakeLocator:
        return FakeLocator(f"placeholder:{text}:exact={exact}", self.calls)

    def get_by_test_id(self, test_id: str) -> FakeLocator:
        return FakeLocator(f"testid:{test_id}", self.calls)

    def get_by_text(self, text: str, *, exact: bool = False) -> FakeLocator:
        return FakeLocator(f"text:{text}:exact={exact}", self.calls)

    def locator(self, selector: str) -> FakeLocator:
        return FakeLocator(f"locator:{selector}", self.calls)


class FakeExpectTarget:
    def __init__(self, target: Any, assertions: list[tuple[Any, ...]]) -> None:
        self.target = target
        self.assertions = assertions

    def to_have_url(self, pattern: Any, *, timeout: int | None = None) -> None:
        self.assertions.append(("to_have_url", pattern.pattern, timeout))

    def to_be_visible(self, *, timeout: int | None = None) -> None:
        self.assertions.append(("to_be_visible", self.target.description, timeout))

    def to_be_hidden(self, *, timeout: int | None = None) -> None:
        self.assertions.append(("to_be_hidden", self.target.description, timeout))

    def to_contain_text(self, text: str, *, timeout: int | None = None) -> None:
        self.assertions.append(("to_contain_text", self.target.description, text, timeout))

    def to_have_value(self, value: str, *, timeout: int | None = None) -> None:
        self.assertions.append(("to_have_value", self.target.description, value, timeout))

    def to_have_count(self, count: int, *, timeout: int | None = None) -> None:
        self.assertions.append(("to_have_count", self.target.description, count, timeout))


def test_load_example_yaml_spec() -> None:
    spec_path = Path(__file__).parent / "specs" / "example_login.yaml"
    spec = load_spec(spec_path)
    assert spec.id == "TC-AUTH-001"
    assert spec.preconditions.auth == "anonymous"
    assert len(spec.steps) == 4
    assert len(spec.assertions) == 2
    assert spec_path in discover_specs(spec_path.parent)


def test_schema_rejects_unknown_fields_and_missing_locator() -> None:
    with pytest.raises(ValidationError):
        TestCaseSpec.model_validate(
            {
                "id": "TC-BAD-1",
                "name": "Extra field rejected",
                "unknown_key": True,
                "steps": [{"action": "goto", "value": "/"}],
            }
        )

    with pytest.raises(ValidationError):
        TestCaseSpec.model_validate(
            {
                "id": "TC-BAD-2",
                "name": "Click missing locator",
                "steps": [{"action": "click"}],
            }
        )


def test_interpolate_value_env_and_params() -> None:
    resolved = interpolate_value(
        "Hello ${params.name} from ${APP_ENV}",
        env={"APP_ENV": "staging"},
        params={"name": "Alice"},
    )
    assert resolved == "Hello Alice from staging"

    with pytest.raises(KeyError):
        interpolate_value("${MISSING_VAR}", env={}, params={})

    assert interpolate_value("${MISSING_VAR}", env={}, strict=False) == "${MISSING_VAR}"


def test_resolve_all_locator_strategies() -> None:
    page = FakePage()
    assert resolve_locator(page, LocatorSpec(by="role", value="button", name="Sign in")).description.startswith(
        "role:button:"
    )
    assert resolve_locator(page, LocatorSpec(by="label", value="Email")).description == "label:Email:exact=False"
    assert (
        resolve_locator(page, LocatorSpec(by="placeholder", value="Search")).description
        == "placeholder:Search:exact=False"
    )
    assert resolve_locator(page, LocatorSpec(by="testid", value="nav")).description == "testid:nav"
    assert resolve_locator(page, LocatorSpec(by="text", value="Save", exact=True)).description == "text:Save:exact=True"
    assert resolve_locator(page, LocatorSpec(by="css", value="#submit")).description == "locator:#submit"
    assert resolve_locator(page, LocatorSpec(by="xpath", value="//button")).description == "locator:xpath=//button"


def test_run_spec_dispatches_steps_and_assertions() -> None:
    spec_path = Path(__file__).parent / "specs" / "example_login.yaml"
    spec = load_spec(spec_path)
    page = FakePage()
    assertions: list[tuple[Any, ...]] = []

    run_spec(
        page,
        spec,
        default_base_url="https://fallback.example.com",
        env={"UITEST_BASE_URL": "https://app.example.com", "TEST_PASSWORD": "secret"},
        params={"email": "alice@example.com", "expected_name": "Alice"},
        expect_fn=lambda target: FakeExpectTarget(target, assertions),
    )

    assert page.calls[0] == ("goto", "https://app.example.com/login", 10000)
    assert page.calls[1] == ("fill", "label:Email:exact=False", "alice@example.com", 10000)
    assert page.calls[2] == ("fill", "label:Password:exact=False", "secret", 10000)
    assert page.calls[3][0] == "click"
    assert assertions[0] == ("to_have_url", "/dashboard", 10000)
    assert assertions[1] == ("to_contain_text", "testid:welcome-banner", "Welcome, Alice", 10000)


def test_auth_manager_caching_ttl_and_clear(tmp_path: Path) -> None:
    manager = AuthManager(tmp_path / "auth", ttl_seconds=120)
    calls = 0

    def fake_login(target: Path) -> None:
        nonlocal calls
        calls += 1
        target.write_text('{"cookies": []}', encoding="utf-8")

    assert manager.ensure_state("anonymous", fake_login) is None
    assert calls == 0

    state_file = manager.ensure_state("admin", fake_login)
    assert state_file is not None and state_file.exists()
    assert calls == 1

    # Fresh cache hit: login_fn is not called again
    manager.ensure_state("admin", fake_login)
    assert calls == 1

    # Expire file via mtime
    old = time.time() - 300
    os.utime(state_file, (old, old))
    assert not manager.is_fresh("admin")
    manager.ensure_state("admin", fake_login)
    assert calls == 2

    assert manager.clear("admin") == 1
    assert not state_file.exists()


def test_settings_artifact_name_and_summary(tmp_path: Path) -> None:
    settings = UITestSettings(artifacts_dir=tmp_path / "artifacts", auth_dir=tmp_path / "auth")
    settings.ensure_dirs()
    assert settings.artifacts_dir.exists()
    assert settings.auth_dir.exists()

    assert sanitize_artifact_name("tests/specs/login.yaml::TC-AUTH-001[0]") == "tests_specs_login.yaml_TC-AUTH-001_0"

    summary = RunSummary(passed=3, failed=1, skipped=0, duration_seconds=4.2, failed_tests=["TC-2"])
    out = summary.write_json(tmp_path / "summary.json")
    assert summary.total == 4
    assert '"failed": 1' in out.read_text(encoding="utf-8")


def test_runtime_env_merges_dotenv_and_defaults(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("# comment\nTEST_PASSWORD=from-dotenv\nCUSTOM_FLAG=yes\n", encoding="utf-8")
    monkeypatch.setenv("CUSTOM_FLAG", "from-os")
    monkeypatch.delenv("TEST_PASSWORD", raising=False)
    monkeypatch.delenv("UITEST_BASE_URL", raising=False)

    settings = UITestSettings(base_url="http://localhost:4000")
    merged = settings.runtime_env(env_file=env_file)
    assert merged["UITEST_BASE_URL"] == "http://localhost:4000"
    assert merged["TEST_PASSWORD"] == "from-dotenv"
    assert merged["CUSTOM_FLAG"] == "from-os"


def test_run_spec_interpolates_locator_placeholders() -> None:
    spec = TestCaseSpec.model_validate(
        {
            "id": "TC-INTERP-1",
            "name": "Interpolate locator value and name",
            "steps": [
                {"action": "wait_for", "locator": {"by": "text", "value": "${params.msg}"}, "value": "visible"},
                {"action": "click", "locator": {"by": "role", "value": "button", "name": "${params.btn}"}},
            ],
            "assertions": [
                {"type": "text_visible", "locator": {"by": "text", "value": "${params.msg}"}, "value": "${params.msg}"}
            ],
        }
    )
    page = FakePage()
    assertions: list[tuple[Any, ...]] = []
    run_spec(
        page,
        spec,
        default_base_url="http://localhost:8501",
        params={"msg": "Hello world", "btn": "Submit"},
        expect_fn=lambda target: FakeExpectTarget(target, assertions),
    )
    assert page.calls[0] == ("wait_for", "text:Hello world:exact=False", "visible", 10000)
    assert page.calls[1] == ("click", "role:button:{'name': 'Submit'}", 10000)
    assert assertions[0] == ("to_contain_text", "text:Hello world:exact=False", "Hello world", 10000)


def test_pytest_plugin_writes_summary_json(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace

    from uitest import pytest_plugin

    monkeypatch.setenv("UITEST_ARTIFACTS_DIR", str(tmp_path / "artifacts"))
    stash = pytest.Stash()
    config = SimpleNamespace(stash=stash, pluginmanager=SimpleNamespace(get_plugin=lambda _name: None))
    session = SimpleNamespace(config=config)

    pytest_plugin.pytest_sessionstart(session)  # type: ignore[arg-type]

    pass_report = SimpleNamespace(
        when="call", passed=True, failed=False, skipped=False, nodeid="t::pass", _uitest_config=config
    )
    fail_report = SimpleNamespace(
        when="call", passed=False, failed=True, skipped=False, nodeid="t::fail", _uitest_config=config
    )
    skip_report = SimpleNamespace(
        when="setup", passed=False, failed=False, skipped=True, nodeid="t::skip", _uitest_config=config
    )

    pytest_plugin.pytest_runtest_logreport(pass_report)  # type: ignore[arg-type]
    pytest_plugin.pytest_runtest_logreport(fail_report)  # type: ignore[arg-type]
    pytest_plugin.pytest_runtest_logreport(skip_report)  # type: ignore[arg-type]
    pytest_plugin.pytest_sessionfinish(session, 1)  # type: ignore[arg-type]

    summary_file = tmp_path / "artifacts" / "summary.json"
    assert summary_file.exists()
    content = summary_file.read_text(encoding="utf-8")
    assert '"passed": 1' in content
    assert '"failed": 1' in content
    assert '"skipped": 1' in content
    assert '"total": 3' in content
    assert '"pass_rate": 33.3' in content
    assert '"t::fail"' in content
    assert '"results"' in content


def test_render_console_report_outputs_table_and_trace_hint(tmp_path: Path) -> None:
    from io import StringIO

    from rich.console import Console

    from uitest.reporting.summary import TestResult, render_console_report

    summary = RunSummary(
        passed=1,
        failed=1,
        skipped=0,
        duration_seconds=4.5,
        failed_tests=["tests/specs/chat.yaml::TC-RAG-CHAT-001"],
        results=[
            TestResult(
                nodeid="tests/specs/login.yaml::TC-RAG-DEV-001",
                spec_id="TC-RAG-DEV-001",
                name="Dev login",
                status="PASSED",
                duration_seconds=1.5,
            ),
            TestResult(
                nodeid="tests/specs/chat.yaml::TC-RAG-CHAT-001",
                spec_id="TC-RAG-CHAT-001",
                name="Chat submit",
                status="FAILED",
                duration_seconds=3.0,
                error="AssertionError: stException visible",
                artifact_dir=str(tmp_path / "chat_fail"),
            ),
        ],
    )
    buf = StringIO()
    console = Console(file=buf, force_terminal=False, width=140)
    render_console_report(summary, tmp_path / "summary.json", console=console)
    output = buf.getvalue()
    assert "Web UI Tester Summary" in output
    assert "FAILED" in output
    assert "TC-RAG-DEV-001" in output
    assert "TC-RAG-CHAT-001" in output
    assert "AssertionError: stException visible" in output
    assert "playwright show-trace" in output
