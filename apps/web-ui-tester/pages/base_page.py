"""Base Page Object Model providing common navigation helpers."""

from __future__ import annotations

from typing import Any
from urllib.parse import urljoin


class BasePage:
    """Base class for application-specific Page Objects."""

    def __init__(self, page: Any, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self, path: str = "/") -> None:
        target = urljoin(f"{self.base_url}/", path.lstrip("/"))
        self.page.goto(target)
