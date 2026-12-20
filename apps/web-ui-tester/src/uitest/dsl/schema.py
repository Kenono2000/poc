"""Strict Pydantic v2 schema for declarative YAML UI test cases."""

from __future__ import annotations

import os
import re
from collections.abc import Mapping
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

LocatorBy = Literal["role", "label", "placeholder", "testid", "text", "css", "xpath"]
ActionType = Literal["goto", "click", "fill", "select", "check", "uncheck", "press", "wait_for", "wait_for_url"]
AssertionType = Literal["url_contains", "visible", "hidden", "text_visible", "value_equals", "count"]

_PLACEHOLDER_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_.]*)\}")


class LocatorSpec(BaseModel):
    """Structured locator specification preferring accessibility selectors."""

    model_config = ConfigDict(extra="forbid")

    by: LocatorBy
    value: str = Field(min_length=1)
    name: str | None = None
    exact: bool | None = None
    nth: int | None = None


class StepSpec(BaseModel):
    """Single user action step in a UI test case."""

    model_config = ConfigDict(extra="forbid")

    action: ActionType
    locator: LocatorSpec | None = None
    value: str | None = None
    timeout_ms: int | None = Field(default=None, ge=100, le=120_000)

    @model_validator(mode="after")
    def validate_required_fields(self) -> StepSpec:
        if self.action in {"goto", "wait_for_url"} and not self.value:
            raise ValueError(f"Action '{self.action}' requires a non-empty 'value'.")
        if self.action not in {"goto", "wait_for_url"} and self.locator is None:
            raise ValueError(f"Action '{self.action}' requires a 'locator'.")
        if self.action in {"fill", "select", "press"} and self.value is None:
            raise ValueError(f"Action '{self.action}' requires a 'value'.")
        return self


class AssertionSpec(BaseModel):
    """Single expected-outcome assertion in a UI test case."""

    model_config = ConfigDict(extra="forbid")

    type: AssertionType
    locator: LocatorSpec | None = None
    value: str | int | None = None
    timeout_ms: int | None = Field(default=None, ge=100, le=120_000)

    @model_validator(mode="after")
    def validate_required_fields(self) -> AssertionSpec:
        if self.type == "url_contains" and self.value is None:
            raise ValueError("Assertion 'url_contains' requires a 'value'.")
        if self.type != "url_contains" and self.locator is None:
            raise ValueError(f"Assertion '{self.type}' requires a 'locator'.")
        if self.type in {"text_visible", "value_equals", "count"} and self.value is None:
            raise ValueError(f"Assertion '{self.type}' requires a 'value'.")
        if self.type == "count":
            int(self.value)  # type: ignore[arg-type]
        return self


class PreconditionSpec(BaseModel):
    """Preconditions applied before test steps execute."""

    model_config = ConfigDict(extra="forbid")

    base_url: str | None = None
    auth: str = Field(default="anonymous", description="Role name matching storage_state.<role>.json or 'anonymous'.")


class TestCaseSpec(BaseModel):
    """Top-level declarative UI test case specification."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)
    timeout_ms: int | None = Field(default=None, ge=500, le=120_000)
    preconditions: PreconditionSpec = Field(default_factory=PreconditionSpec)
    params: list[dict[str, Any]] = Field(default_factory=list)
    steps: list[StepSpec] = Field(min_length=1)
    assertions: list[AssertionSpec] = Field(default_factory=list)


def interpolate_value(
    value: str,
    *,
    env: Mapping[str, str] | None = None,
    params: Mapping[str, Any] | None = None,
    strict: bool = True,
) -> str:
    """Resolve ${ENV_VAR} and ${params.key} placeholders safely."""
    env_map = os.environ if env is None else env
    param_map = params or {}

    def _replace(match: re.Match[str]) -> str:
        token = match.group(1)
        if token.startswith("params."):
            key = token.removeprefix("params.")
            if key in param_map:
                return str(param_map[key])
            if strict:
                raise KeyError(f"Missing parameter placeholder: '{token}'")
            return match.group(0)
        if token in env_map:
            return env_map[token]
        if strict:
            raise KeyError(f"Missing environment variable placeholder: '{token}'")
        return match.group(0)

    return _PLACEHOLDER_RE.sub(_replace, value)
