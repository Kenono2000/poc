"""Browser lifecycle and isolated BrowserContext factory."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from uitest.config import UITestSettings


def launch_browser(playwright: Any, settings: UITestSettings) -> Any:
    """Launch the configured Playwright browser engine."""
    browser_type = getattr(playwright, settings.browser)
    return browser_type.launch(headless=settings.headless, slow_mo=settings.slow_mo_ms)


def create_context(
    browser: Any,
    settings: UITestSettings,
    *,
    storage_state: Path | str | None = None,
    extra_http_headers: dict[str, str] | None = None,
    http_credentials: dict[str, str] | None = None,
) -> Any:
    """Create an isolated BrowserContext with optional pre-authenticated state."""
    kwargs: dict[str, Any] = {"base_url": settings.base_url}
    if storage_state is not None:
        kwargs["storage_state"] = str(storage_state)
    if extra_http_headers:
        kwargs["extra_http_headers"] = extra_http_headers
    if http_credentials:
        kwargs["http_credentials"] = http_credentials
    context = browser.new_context(**kwargs)
    context.set_default_timeout(settings.timeout_ms)
    return context


@contextmanager
def managed_page(
    browser: Any,
    settings: UITestSettings,
    *,
    storage_state: Path | str | None = None,
    extra_http_headers: dict[str, str] | None = None,
) -> Iterator[Any]:
    """Yield a fresh Page in an isolated BrowserContext and always close it on exit."""
    context = create_context(
        browser,
        settings,
        storage_state=storage_state,
        extra_http_headers=extra_http_headers,
    )
    page = context.new_page()
    try:
        yield page
    finally:
        context.close()
