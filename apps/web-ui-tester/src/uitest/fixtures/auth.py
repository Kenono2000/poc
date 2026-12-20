"""Role-based authentication state caching ('login once, reuse storage_state')."""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import Any


class AuthManager:
    """Manages per-role Playwright storage_state.<role>.json files with TTL expiry."""

    def __init__(self, auth_dir: Path, *, ttl_seconds: int = 3_600) -> None:
        self.auth_dir = auth_dir
        self.ttl_seconds = ttl_seconds

    def state_path(self, role: str) -> Path:
        """Return the storage_state file path for a given role."""
        safe_role = "".join(ch for ch in role if ch.isalnum() or ch in {"-", "_"})
        if not safe_role:
            raise ValueError(f"Invalid role name: {role!r}")
        return self.auth_dir / f"storage_state.{safe_role}.json"

    def is_fresh(self, role: str, *, now: float | None = None) -> bool:
        """Return True if the role's storage_state file exists and is within TTL."""
        path = self.state_path(role)
        if not path.exists():
            return False
        current_time = time.time() if now is None else now
        age = current_time - path.stat().st_mtime
        return age < self.ttl_seconds

    def ensure_state(self, role: str, login_fn: Callable[[Path], Any]) -> Path | None:
        """Return cached storage_state for role, calling login_fn if missing or expired."""
        if role == "anonymous":
            return None
        path = self.state_path(role)
        if not self.is_fresh(role):
            self.auth_dir.mkdir(parents=True, exist_ok=True)
            login_fn(path)
        return path

    def clear(self, role: str | None = None) -> int:
        """Delete cached storage_state for one role (or all roles). Returns removed count."""
        if role is not None:
            path = self.state_path(role)
            if path.exists():
                path.unlink()
                return 1
            return 0
        if not self.auth_dir.exists():
            return 0
        removed = 0
        for item in self.auth_dir.glob("storage_state.*.json"):
            item.unlink()
            removed += 1
        return removed
