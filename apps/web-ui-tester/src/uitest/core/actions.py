"""Wrapped UI actions that translate StepSpec entries into Playwright calls."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import urljoin

from uitest.core.locators import resolve_locator

if TYPE_CHECKING:
    from uitest.dsl.schema import StepSpec


def _resolve_url(base_url: str, target: str) -> str:
    if target.startswith(("http://", "https://")):
        return target
    return urljoin(base_url.rstrip("/") + "/", target.lstrip("/"))


def execute_step(page: Any, step: StepSpec, *, base_url: str, timeout_ms: int) -> None:
    """Execute a single validated UI action step against a Playwright Page."""
    action = step.action
    timeout = step.timeout_ms or timeout_ms

    if action == "goto":
        if step.value is None:
            raise ValueError("'goto' step requires 'value' (relative path or URL).")
        page.goto(_resolve_url(base_url, step.value), timeout=timeout)
        return

    if action == "wait_for_url":
        if step.value is None:
            raise ValueError("'wait_for_url' step requires 'value'.")
        page.wait_for_url(step.value, timeout=timeout)
        return

    if step.locator is None:
        raise ValueError(f"Action {action!r} requires a 'locator'.")

    locator = resolve_locator(page, step.locator)

    if action == "click":
        locator.click(timeout=timeout)
    elif action == "fill":
        if step.value is None:
            raise ValueError("'fill' step requires 'value'.")
        locator.fill(step.value, timeout=timeout)
    elif action == "select":
        if step.value is None:
            raise ValueError("'select' step requires 'value'.")
        locator.select_option(step.value, timeout=timeout)
    elif action == "check":
        locator.check(timeout=timeout)
    elif action == "uncheck":
        locator.uncheck(timeout=timeout)
    elif action == "press":
        if step.value is None:
            raise ValueError("'press' step requires 'value' (key name).")
        locator.press(step.value, timeout=timeout)
    elif action == "wait_for":
        state = step.value or "visible"
        locator.wait_for(state=state, timeout=timeout)
    else:
        raise ValueError(f"Unsupported action: {action!r}")
