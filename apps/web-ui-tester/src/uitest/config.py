"""Typed runtime configuration loaded from environment variables and .env."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BrowserName = Literal["chromium", "firefox", "webkit"]


class UITestSettings(BaseSettings):
    """Configuration for browser execution, timeouts, auth state, and artifacts."""

    model_config = SettingsConfigDict(
        env_prefix="UITEST_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    base_url: str = Field(default="http://localhost:3000", description="Default target application base URL.")
    browser: BrowserName = Field(default="chromium", description="Playwright browser engine.")
    headless: bool = Field(default=True, description="Run browser in headless mode.")
    timeout_ms: int = Field(default=10_000, ge=500, le=120_000, description="Default action/assertion timeout.")
    slow_mo_ms: int = Field(default=0, ge=0, le=5_000, description="Optional delay between actions in ms.")
    pause_seconds: float = Field(default=0.0, ge=0.0, le=300.0, description="Hold browser open after test finishes.")
    trace_on_failure: bool = Field(default=True, description="Record Playwright trace zip on failure.")
    screenshot_on_failure: bool = Field(default=True, description="Capture full-page screenshot on failure.")
    auth_ttl_seconds: int = Field(default=3_600, ge=60, description="Max age for cached storage_state files.")
    artifacts_dir: Path = Field(default=Path("artifacts"), description="Directory for traces and screenshots.")
    auth_dir: Path = Field(default=Path("artifacts/auth"), description="Directory for cached storage_state files.")

    def ensure_dirs(self) -> None:
        """Create runtime artifact and auth directories if missing."""
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
        self.auth_dir.mkdir(parents=True, exist_ok=True)

    def runtime_env(self, env_file: Path = Path(".env")) -> dict[str, str]:
        """Build env mapping merging .env defaults, settings defaults, and os.environ (highest priority)."""
        merged: dict[str, str] = {"UITEST_BASE_URL": self.base_url}
        if env_file.exists():
            for raw_line in env_file.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                merged[key.strip()] = value.strip().strip('"').strip("'")
        merged.update(os.environ)
        return merged
