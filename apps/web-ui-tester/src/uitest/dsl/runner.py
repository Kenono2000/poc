"""YAML loader and executor for declarative UI test cases."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from uitest.core.actions import execute_step
from uitest.core.assertions import execute_assertion
from uitest.dsl.schema import AssertionSpec, LocatorSpec, StepSpec, TestCaseSpec, interpolate_value


def load_spec(path: Path) -> TestCaseSpec:
    """Parse and strictly validate a YAML UI test specification file."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Test spec {path} must be a YAML mapping at the top level.")
    return TestCaseSpec.model_validate(raw)


def discover_specs(root: Path) -> list[Path]:
    """Return sorted YAML spec files under a directory (or single file)."""
    if root.is_file():
        return [root] if root.suffix in {".yaml", ".yml"} else []
    if not root.exists():
        return []
    return sorted([*root.rglob("*.yaml"), *root.rglob("*.yml")])


def _resolve_locator(
    locator: LocatorSpec | None,
    env: Mapping[str, str] | None,
    params: Mapping[str, Any] | None,
) -> LocatorSpec | None:
    if locator is None:
        return None
    updates: dict[str, Any] = {"value": interpolate_value(locator.value, env=env, params=params)}
    if locator.name is not None:
        updates["name"] = interpolate_value(locator.name, env=env, params=params)
    return locator.model_copy(update=updates)


def _resolve_step(step: StepSpec, env: Mapping[str, str] | None, params: Mapping[str, Any] | None) -> StepSpec:
    updates: dict[str, Any] = {"locator": _resolve_locator(step.locator, env, params)}
    if step.value is not None:
        updates["value"] = interpolate_value(step.value, env=env, params=params)
    return step.model_copy(update=updates)


def _resolve_assertion(
    assertion: AssertionSpec,
    env: Mapping[str, str] | None,
    params: Mapping[str, Any] | None,
) -> AssertionSpec:
    updates: dict[str, Any] = {"locator": _resolve_locator(assertion.locator, env, params)}
    if isinstance(assertion.value, str):
        updates["value"] = interpolate_value(assertion.value, env=env, params=params)
    return assertion.model_copy(update=updates)


def run_spec(
    page: Any,
    spec: TestCaseSpec,
    *,
    default_base_url: str,
    default_timeout_ms: int = 10_000,
    env: Mapping[str, str] | None = None,
    params: Mapping[str, Any] | None = None,
    expect_fn: Any | None = None,
) -> None:
    """Execute all steps and assertions of a validated TestCaseSpec."""
    raw_base_url = spec.preconditions.base_url or default_base_url
    base_url = interpolate_value(raw_base_url, env=env, params=params)
    timeout_ms = spec.timeout_ms or default_timeout_ms

    for step in spec.steps:
        execute_step(page, _resolve_step(step, env, params), base_url=base_url, timeout_ms=timeout_ms)

    for assertion in spec.assertions:
        execute_assertion(page, _resolve_assertion(assertion, env, params), timeout_ms=timeout_ms, expect_fn=expect_fn)
