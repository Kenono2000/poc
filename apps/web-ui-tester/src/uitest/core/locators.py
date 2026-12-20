"""Accessibility-first locator resolution following role -> label -> testid -> text -> css."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from uitest.dsl.schema import LocatorSpec

LOCATOR_PRIORITY = ("role", "label", "placeholder", "testid", "text", "css", "xpath")


def _apply_nth(locator: Any, nth: int | None) -> Any:
    if nth is None:
        return locator
    return locator.last if nth == -1 else locator.nth(nth)


def resolve_locator(page: Any, spec: LocatorSpec) -> Any:
    """Resolve a structured LocatorSpec into a Playwright Locator (or compatible object)."""
    by = spec.by
    if by == "role":
        kwargs: dict[str, Any] = {}
        if spec.name is not None:
            kwargs["name"] = spec.name
        if spec.exact is not None:
            kwargs["exact"] = spec.exact
        locator = page.get_by_role(spec.value, **kwargs)
    elif by == "label":
        locator = page.get_by_label(spec.value, exact=bool(spec.exact))
    elif by == "placeholder":
        locator = page.get_by_placeholder(spec.value, exact=bool(spec.exact))
    elif by == "testid":
        locator = page.get_by_test_id(spec.value)
    elif by == "text":
        locator = page.get_by_text(spec.value, exact=bool(spec.exact))
    elif by == "css":
        locator = page.locator(spec.value)
    elif by == "xpath":
        prefix = "" if spec.value.startswith("xpath=") else "xpath="
        locator = page.locator(f"{prefix}{spec.value}")
    else:
        raise ValueError(f"Unsupported locator strategy: {by!r}")
    return _apply_nth(locator, spec.nth)
