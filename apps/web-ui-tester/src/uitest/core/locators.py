"""Accessibility-first locator resolution following role -> label -> testid -> text -> css."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from uitest.dsl.schema import LocatorSpec

LOCATOR_PRIORITY = ("role", "label", "placeholder", "testid", "text", "css", "xpath")


def resolve_locator(page: Any, spec: LocatorSpec) -> Any:
    """Resolve a structured LocatorSpec into a Playwright Locator (or compatible object)."""
    by = spec.by
    if by == "role":
        kwargs: dict[str, Any] = {}
        if spec.name is not None:
            kwargs["name"] = spec.name
        if spec.exact is not None:
            kwargs["exact"] = spec.exact
        return page.get_by_role(spec.value, **kwargs)
    if by == "label":
        return page.get_by_label(spec.value, exact=bool(spec.exact))
    if by == "placeholder":
        return page.get_by_placeholder(spec.value, exact=bool(spec.exact))
    if by == "testid":
        return page.get_by_test_id(spec.value)
    if by == "text":
        return page.get_by_text(spec.value, exact=bool(spec.exact))
    if by == "css":
        return page.locator(spec.value)
    if by == "xpath":
        prefix = "" if spec.value.startswith("xpath=") else "xpath="
        return page.locator(f"{prefix}{spec.value}")
    raise ValueError(f"Unsupported locator strategy: {by!r}")
