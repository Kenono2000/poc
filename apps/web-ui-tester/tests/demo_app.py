"""Minimal stdlib HTTP server providing /login and /dashboard for live UI smoke tests."""

from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

LOGIN_HTML = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Demo Login</title></head>
<body style="font-family:system-ui;max-width:360px;margin:4rem auto;padding:1.5rem;border:1px solid #ddd;">
  <h1>Sign In</h1>
  {error}
  <form method="post" action="/login">
    <div style="margin-bottom:1rem;">
      <label for="email">Email</label><br/>
      <input id="email" name="email" type="email" required style="width:100%;padding:0.5rem;" />
    </div>
    <div style="margin-bottom:1rem;">
      <label for="password">Password</label><br/>
      <input id="password" name="password" type="password" required style="width:100%;padding:0.5rem;" />
    </div>
    <button type="submit" style="padding:0.5rem 1rem;cursor:pointer;">Sign in</button>
  </form>
</body>
</html>
"""

DASHBOARD_HTML = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Demo Dashboard</title></head>
<body style="font-family:system-ui;max-width:480px;margin:4rem auto;padding:1.5rem;">
  <h1 data-testid="welcome-banner">Welcome, {name}</h1>
  <p>Live browser smoke test passed.</p>
  <a href="/login">Sign out</a>
</body>
</html>
"""


class DemoHandler(BaseHTTPRequestHandler):
    """Serves /login and /dashboard matching tests/specs/example_login.yaml."""

    def do_GET(self) -> None:  # noqa: N802
        if self.path in {"/", "/login"}:
            self._send_html(200, LOGIN_HTML.format(error=""))
        elif self.path.startswith("/dashboard"):
            name = "Alice"
            self._send_html(200, DASHBOARD_HTML.format(name=name))
        else:
            self._send_html(404, "<h1>Not Found</h1>")

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/login":
            self._send_html(404, "<h1>Not Found</h1>")
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        form = parse_qs(body)
        password = form.get("password", [""])[0]
        expected_password = os.environ.get("TEST_PASSWORD", "change-me")
        if password == expected_password:
            self.send_response(302)
            self.send_header("Location", "/dashboard")
            self.end_headers()
        else:
            err = '<p style="color:#b91c1c;" role="alert">Invalid email or password.</p>'
            self._send_html(401, LOGIN_HTML.format(error=err))

    def _send_html(self, status: int, content: str) -> None:
        encoded = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        print(f"[demo-app] {format % args}")


def main() -> None:
    port = int(os.environ.get("DEMO_PORT", "3000"))
    server = HTTPServer(("127.0.0.1", port), DemoHandler)
    print(f"Demo app running at http://localhost:{port}/login (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping demo app.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
