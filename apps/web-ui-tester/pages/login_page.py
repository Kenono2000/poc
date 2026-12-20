"""Example LoginPage Page Object Model using accessibility-first locators."""

from __future__ import annotations

from typing import Any

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates selectors and user actions for the login screen."""

    def __init__(self, page: Any, base_url: str) -> None:
        super().__init__(page, base_url)
        self.email_input = page.get_by_label("Email")
        self.password_input = page.get_by_label("Password")
        self.submit_button = page.get_by_role("button", name="Sign in")

    def open_login(self) -> None:
        self.open("/login")

    def sign_in(self, email: str, password: str) -> None:
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.submit_button.click()
