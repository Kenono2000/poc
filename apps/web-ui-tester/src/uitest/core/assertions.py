"""Web-first assertion helpers backed by Playwright expect()."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from uitest.core.locators import resolve_locator

if TYPE_CHECKING:
    from uitest.dsl.schema import AssertionSpec


def _get_expect() -> Any:
    from playwright.sync_api import expect

    return expect


def execute_assertion(page: Any, assertion: AssertionSpec, *, timeout_ms: int, expect_fn: Any | None = None) -> None:
    """Evaluate a single validated AssertionSpec using web-first auto-waiting assertions."""
    expect = expect_fn or _get_expect()
    timeout = assertion.timeout_ms or timeout_ms
    kind = assertion.type

    if kind == "url_contains":
        if assertion.value is None:
            raise ValueError("'url_contains' assertion requires 'value'.")
        expect(page).to_have_url(re.compile(re.escape(str(assertion.value))), timeout=timeout)
        return

    if assertion.locator is None:
        raise ValueError(f"Assertion {kind!r} requires a 'locator'.")

    locator = resolve_locator(page, assertion.locator)

    if kind == "visible":
        expect(locator).to_be_visible(timeout=timeout)
    elif kind == "hidden":
        expect(locator).to_be_hidden(timeout=timeout)
    elif kind == "text_visible":
        if assertion.value is None:
            raise ValueError("'text_visible' assertion requires 'value'.")
        expect(locator).to_contain_text(str(assertion.value), timeout=timeout)
    elif kind == "value_equals":
        if assertion.value is None:
            raise ValueError("'value_equals' assertion requires 'value'.")
        expect(locator).to_have_value(str(assertion.value), timeout=timeout)
    elif kind == "count":
        if assertion.value is None:
            raise ValueError("'count' assertion requires integer 'value'.")
        expect(locator).to_have_count(int(assertion.value), timeout=timeout)
    else:
        raise ValueError(f"Unsupported assertion type: {kind!r}")
