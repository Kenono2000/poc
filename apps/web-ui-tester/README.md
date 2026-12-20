# 🛡️ Web UI Tester
Dual-mode Python Web UI automated testing tool powered by Playwright, pytest, Pydantic v2, and declarative YAML specs.
**Navigation:** [1. Architecture](#1-architecture) | [2. Modules](#2-modules) | [3. Quick Start](#3-quick-start) | [4. CLI Commands](#4-cli-commands) | [5. Authentication](#5-authentication) | [6. Verification](#6-verification)
## 1. Architecture
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart TB
    subgraph S1 ["1. Authoring and Config"]
        direction LR
        CLI["CLI (uitest)"]
        Specs["YAML Specs (tests/specs/)"]
        POM["Python POM (pages/)"]
        Cfg["UITestSettings (Pydantic)"]
    end
    subgraph S2 ["2. Execution Engine"]
        direction LR
        DSL["Schema and Runner (dsl/)"]
        Plugin["pytest Collector (pytest_plugin.py)"]
        Auth["AuthManager (storage_state)"]
    end
    subgraph S3 ["3. Driver and Artifacts"]
        direction LR
        PW["Playwright BrowserContext"]
        Assert["Web-First Assertions"]
        Art["Failure Artifacts (Trace / PNG)"]
    end
    CLI --> Cfg --> Plugin
    Specs --> DSL --> Plugin
    POM --> Plugin
    Auth --> PW
    Plugin --> PW --> Assert -->|"On failure"| Art
    classDef layer fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    class CLI,Specs,POM,Cfg,DSL,Plugin,Auth,PW,Assert,Art layer
```
## 2. Modules
| Path | Responsibility |
| :--- | :--- |
| `src/uitest/config.py` | Typed `UITestSettings` loaded from `UITEST_*` env vars and `.env`. |
| `src/uitest/core/locators.py` | Accessibility-first locator resolver (`role`, `label`, `placeholder`, `testid`, `text`, `css`, `xpath`). |
| `src/uitest/core/browser.py` | Browser launch and isolated `BrowserContext` factory with `storage_state` support. |
| `src/uitest/core/actions.py` | Wrapped UI actions (`goto`, `click`, `fill`, `select`, `check`, `uncheck`, `press`, `wait_for`, `wait_for_url`). |
| `src/uitest/core/assertions.py` | Web-first auto-waiting assertions (`url_contains`, `visible`, `hidden`, `text_visible`, `value_equals`, `count`). |
| `src/uitest/dsl/schema.py` | Strict Pydantic v2 spec models (`extra="forbid"`) and `${ENV}` / `${params.key}` interpolation. |
| `src/uitest/dsl/runner.py` | YAML spec discovery, validation, and execution against a Playwright `Page`. |
| `src/uitest/fixtures/auth.py` | `AuthManager` caching per-role `storage_state.<role>.json` files with TTL expiry. |
| `src/uitest/fixtures/artifacts.py` | Failure capture helpers for full-page PNGs, trace zips, and console errors. |
| `src/uitest/pytest_plugin.py` | `pytest_collect_file` hook discovering `*.yaml` / `*.yml` under `specs/` and auto-writing `artifacts/summary.json`. |
| `src/uitest/reporting/summary.py` | Lightweight `RunSummary` JSON writer for CI pipelines. |
| `src/uitest/cli.py` | Typer CLI (`validate`, `list`, `run`, `clear-auth`). |
| `pages/` | Example Page Object Model (`BasePage`, `LoginPage`). |
| `tests/demo_app.py` | Minimal stdlib HTTP server (`/login`, `/dashboard`) for live browser testing. |
| `tests/specs/example_login.yaml` | Sample declarative login test specification. |
| `tests/specs/enterprise_rag_dev_login.yaml` | Live UI spec for `enterprise-rag-pgvector-rbac` Dev Simulator (`REQUIRE_GOOGLE_AUTH=false`). |
| `tests/specs/enterprise_rag_chat_submit.yaml` | Live UI spec that logs in via Dev Simulator and submits a chat question (`stChatInputTextArea`). |
| `tests/specs/enterprise_rag_oauth_gate.yaml` | Live UI spec for `enterprise-rag-pgvector-rbac` Google OAuth login gate (`REQUIRE_GOOGLE_AUTH=true`). |
## 3. Quick Start
```powershell
cd apps\web-ui-tester
uv sync --extra dev
uv run playwright install chromium
Copy-Item .env.example .env
# Terminal 1: start the local demo target
uv run python tests\demo_app.py
# Terminal 2: watch the live browser run (slow motion + keep window open 5s)
$env:UITEST_HEADLESS="false"; $env:UITEST_SLOW_MO_MS="500"; $env:UITEST_PAUSE_SECONDS="5"; uv run uitest run tests/specs
```
`UITestSettings.runtime_env()` automatically loads `.env` values (without overriding existing OS environment variables) and defaults `UITEST_BASE_URL` to `http://localhost:3000`. Note that `tests/specs/example_login.yaml` is a template spec expecting a live app with `/login` at `UITEST_BASE_URL`.
## 4. CLI Commands
| Command | Purpose |
| :--- | :--- |
| `uv run uitest validate tests/specs` | Strictly validate YAML test specs against `TestCaseSpec`. |
| `uv run uitest list tests/specs` | Render a summary table of discovered YAML test specs. |
| `uv run uitest run tests -m smoke -n auto` | Execute tests with pytest, YAML collector plugin, and parallelism. |
| `uv run uitest clear-auth --role admin` | Remove cached `storage_state.<role>.json` files. |
## 5. Authentication
Tests declare `preconditions.auth: <role>` (default `anonymous`). `AuthManager` caches `artifacts/auth/storage_state.<role>.json` for `UITEST_AUTH_TTL_SECONDS` (default 3600s) so suites authenticate once per role and inject state into fresh isolated `BrowserContext`s per test. Never commit `artifacts/auth/` or `.env`.
## 6. Verification
```powershell
uv run ruff check --select E,W,F,I,B,S src pages tests
uv run pytest tests/test_schema_and_dsl.py
```
Inspect failure traces locally with `uv run playwright show-trace artifacts/<test-name>/trace.zip`.
