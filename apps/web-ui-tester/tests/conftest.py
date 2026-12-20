"""Shared pytest fixtures for web-ui-tester tests."""

from __future__ import annotations

import pytest

from uitest.config import UITestSettings
from uitest.fixtures.auth import AuthManager


@pytest.fixture(scope="session")
def uitest_settings() -> UITestSettings:
    """Return typed UITestSettings loaded from environment / .env."""
    return UITestSettings()


@pytest.fixture(scope="session")
def auth_manager(uitest_settings: UITestSettings) -> AuthManager:
    """Return an AuthManager configured for the current auth directory."""
    return AuthManager(uitest_settings.auth_dir, ttl_seconds=uitest_settings.auth_ttl_seconds)
