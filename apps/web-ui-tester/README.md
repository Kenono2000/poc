# 🛡️ Web UI Tester
Dual-mode Python Web UI automated testing tool powered by Playwright, pytest, Pydantic v2, and declarative YAML specs.
## Table of Contents
- [1. Architecture](#1-architecture)
  - [1.1. Execution Flow](#11-execution-flow)
  - [1.2. Technology Stack](#12-technology-stack)
- [2. Modules and Layout](#2-modules-and-layout)
- [3. Test Case Specification](#3-test-case-specification)
  - [3.1. Authoring Modes](#31-authoring-modes)
  - [3.2. Locator Priority](#32-locator-priority)
  - [3.3. Example YAML Spec](#33-example-yaml-spec)
- [4. Authentication Strategy](#4-authentication-strategy)
  - [4.1. Auth Flow](#41-auth-flow)
  - [4.2. Auth Methods](#42-auth-methods)
- [5. Configuration and Settings](#5-configuration-and-settings)
- [6. Quick Start and Live Testing](#6-quick-start-and-live-testing)
  - [6.1. One-Time Setup](#61-one-time-setup)
  - [6.2. Live Test Scenarios](#62-live-test-scenarios)
  - [6.3. Sample Console Report](#63-sample-console-report)
- [7. CLI Commands and Built-in Specs](#7-cli-commands-and-built-in-specs)
  - [7.1. CLI Commands](#71-cli-commands)
  - [7.2. Built-in Specs](#72-built-in-specs)
- [8. Recording New UI Test Cases](#8-recording-new-ui-test-cases)
- [9. Reporting Status and Artifacts](#9-reporting-status-and-artifacts)
- [10. Reliability Lessons and Verification](#10-reliability-lessons-and-verification)
  - [10.1. Reliability Lessons](#101-reliability-lessons)
  - [10.2. Verification Commands](#102-verification-commands)
- [11. Enterprise RAG Incident Intake SDLC Manual Test Case](#11-enterprise-rag-incident-intake-sdlc-manual-test-case)
  - [11.1. Overview](#111-overview)
  - [11.2. Prerequisites](#112-prerequisites)
  - [11.3. Phase 1 — Low-Risk Incident (Auto-Approve → Commit/PR)](#113-phase-1--low-risk-incident-auto-approve--commitpr)
  - [11.4. Phase 2 — High-Risk Incident (HITL Pause → Approve → PR)](#114-phase-2--high-risk-incident-hitl-pause--approve--pr)
  - [11.5. Phase 3 — Inspect Investigation & Remediation Artifacts](#115-phase-3--inspect-investigation--remediation-artifacts)
  - [11.6. Phase 4 — Negative / Edge Paths](#116-phase-4--negative--edge-paths)
  - [11.7. Phase 5 — End-to-End Checklist](#117-phase-5--end-to-end-checklist)
  - [11.8. Environment Knobs](#118-environment-knobs)
- [12. Companion Repository Test Suites](#12-companion-repository-test-suites)
  - [12.1. Full workspace verification (single terminal)](#121-full-workspace-verification-single-terminal)
  - [12.2. Cross-repo test relationships](#122-cross-repo-test-relationships)
## 1. Architecture
### 1.1. Execution Flow
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart TB
    subgraph S1 ["1. Authoring and Config"]
        direction TB
        CLI["CLI (uitest)"]
        Specs["YAML Specs<br/>(tests/specs/)"]
        POM["Python POM<br/>(pages/)"]
        Cfg["Config Loader<br/>(UITestSettings)"]
    end
    subgraph S2 ["2. Execution Engine"]
        direction TB
        Parser["DSL Schema and<br/>Runner (Pydantic)"]
        Plugin["pytest Collector<br/>(pytest_plugin.py)"]
        Auth["AuthManager<br/>(storage_state)"]
    end
    subgraph S3 ["3. Driver and Checks"]
        direction TB
        PW["Playwright Context<br/>(Chromium / Firefox)"]
        Assert["Web-First Assertions<br/>(Auto-wait)"]
        Hooks["Failure Hooks<br/>(Trace / PNG)"]
    end
    subgraph S4 ["4. Reporting and CI"]
        direction TB
        Summary["artifacts/summary.json<br/>(RunSummary)"]
        Reports["HTML and JUnit<br/>Reports"]
        Gate["CI Gate<br/>(Exit Code 0 or 1)"]
    end
    CLI --> Cfg --> Plugin
    Specs --> Parser --> Plugin
    POM --> Plugin
    Auth --> PW
    Plugin --> PW --> Assert
    Assert -->|"On failure"| Hooks
    Plugin --> Summary --> Reports --> Gate
    classDef layer fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    class CLI,Specs,POM,Cfg,Parser,Plugin,Auth,PW,Assert,Hooks,Summary,Reports,Gate layer
```
### 1.2. Technology Stack
| Layer | Recommended Technology | Rationale |
| :--- | :--- | :--- |
| Browser Automation | `playwright` (sync API) | Built-in auto-waiting, network interception, trace viewer, multi-browser support, and isolated `BrowserContext` per test. |
| Test Runner | `pytest` | Fixtures, parameterization, markers, plugin hooks, and native CI exit codes. |
| Parallelism | `pytest-xdist` | Multi-worker execution (`-n auto`) and CI sharding. |
| Config and Validation | `pydantic` v2 + `pydantic-settings` | Strict schema validation (`extra="forbid"`) for settings and YAML test specs. |
| CLI Wrapper | `typer` + `rich` | Friendly commands (`validate`, `list`, `run`, `clear-auth`) delegating execution to pytest. |
| Reporting | `pytest-html` + `RunSummary` + Playwright Trace Viewer | Human-readable reports, machine-readable `summary.json`, and interactive DOM/network replay on failure. |
| Tooling | `uv` + `ruff` | Reproducible environments and strict `E,W,F,I,B,S` lint checks. |
## 2. Modules and Layout
| Path | Responsibility |
| :--- | :--- |
| `pyproject.toml` | Package metadata, dependencies, `uitest` CLI script, pytest markers, and ruff rules. |
| `.env.example` / `.env` | Environment settings template and local overrides (never commit `.env`). |
| `src/uitest/config.py` | Typed `UITestSettings` (`UITEST_*` env vars) and `runtime_env()` merging `.env` + defaults + `os.environ`. |
| `src/uitest/core/locators.py` | Accessibility-first locator resolver (`role`, `label`, `placeholder`, `testid`, `text`, `css`, `xpath`) with `nth` support. |
| `src/uitest/core/browser.py` | Browser launch and isolated `BrowserContext` factory with `storage_state`, `extra_http_headers`, and `http_credentials`. |
| `src/uitest/core/actions.py` | Wrapped UI actions (`goto`, `click`, `fill`, `select`, `check`, `uncheck`, `press`, `wait_for`, `wait_for_url`). |
| `src/uitest/core/assertions.py` | Web-first auto-waiting assertions (`url_contains`, `visible`, `hidden`, `text_visible`, `value_equals`, `count`). |
| `src/uitest/dsl/schema.py` | Strict Pydantic v2 models (`LocatorSpec`, `StepSpec`, `AssertionSpec`, `PreconditionSpec`, `TestCaseSpec`) and `${VAR}` / `${params.key}` interpolation. |
| `src/uitest/dsl/runner.py` | YAML spec discovery, validation, placeholder interpolation (including `locator.value` and `locator.name`), and execution. |
| `src/uitest/fixtures/auth.py` | `AuthManager` caching per-role `storage_state.<role>.json` files with TTL expiry and `clear()`. |
| `src/uitest/fixtures/artifacts.py` | Failure capture helpers for full-page `failure.png`, `trace.zip`, and `console_errors.txt`. |
| `src/uitest/pytest_plugin.py` | `pytest_collect_file` hook discovering `*.yaml`/`*.yml` under `specs/`, pause support, and automatic `artifacts/summary.json` hooks. |
| `src/uitest/reporting/summary.py` | `RunSummary` + `TestResult` JSON writer and Rich console report renderer (panel, table, trace hints). |
| `src/uitest/cli.py` | Typer CLI (`validate`, `list`, `run`, `clear-auth`). |
| `pages/` | Example Page Object Model (`BasePage`, `LoginPage`). |
| `tests/demo_app.py` | Minimal stdlib HTTP server (`/login`, `/dashboard`) for zero-dependency live browser smoke tests. |
| `tests/run_rag_e2e.ps1` | Unattended runner: starts Streamlit Dev Simulator, waits for `/_stcore/health`, runs `rag and dev-auth` specs headless, and stops Streamlit. |
| `tests/specs/` | Declarative YAML UI test specifications. |
| `tests/test_schema_and_dsl.py` | Offline unit tests for schema validation, interpolation, locators, runner dispatch, auth TTL, and summary plugin hooks. |
## 3. Test Case Specification
Every UI test case is structured into four canonical parts: **Metadata** (`id`, `name`, `tags`, `timeout_ms`), **Preconditions** (`base_url`, `auth` role, `params`), **Steps** (ordered actions), and **Assertions** (expected outcomes).
### 3.1. Authoring Modes
| Authoring Mode | Best For | Key Tradeoff |
| :--- | :--- | :--- |
| Declarative YAML (`tests/specs/*.yaml`) | Smoke tests, mixed dev/QA teams, AI-generated specs | Strict Pydantic schema validation before execution; easy to diff in Git. |
| Python Page Object Model (`pages/` + `tests/test_*.py`) | Complex flows, loops, API setup/teardown | Full IDE autocomplete and debugging; no DSL parser overhead. |
| BDD / Gherkin (`pytest-bdd`) | Business/product stakeholder collaboration | Optional plain-English layer over the same Playwright runner. |
### 3.2. Locator Priority
| Priority | `by` Strategy | YAML Example | Stability |
| :--- | :--- | :--- | :--- |
| 1 | `role` | `{ by: role, value: button, name: "Sign in", exact: true }` | Highest (matches accessibility tree) |
| 2 | `label` | `{ by: label, value: "Email" }` | High (watch for tooltip `aria-label` duplicates in Streamlit) |
| 3 | `placeholder` | `{ by: placeholder, value: "e.g. security_auditor" }` | High for optional inputs |
| 4 | `testid` | `{ by: testid, value: "stChatInputTextArea" }` | High (explicit UI contract) |
| 5 | `text` | `{ by: text, value: "Response Streaming", nth: -1 }` | Medium (use `nth: -1` for latest repeated element) |
| 6 | `css` / `xpath` | `{ by: css, value: "#submit" }` | Lowest (last resort only) |
### 3.3. Example YAML Spec
```yaml
id: TC-AUTH-001
name: Successful user login
tags: [smoke, auth]
preconditions:
  base_url: "${UITEST_BASE_URL}"
  auth: anonymous
timeout_ms: 10000
params:
  - { email: "alice@example.com", expected_name: "Alice" }
steps:
  - { action: goto, value: /login }
  - { action: fill, locator: { by: label, value: Email }, value: "${params.email}" }
  - { action: fill, locator: { by: label, value: Password }, value: "${TEST_PASSWORD}" }
  - { action: click, locator: { by: role, value: button, name: Sign in } }
assertions:
  - { type: url_contains, value: /dashboard }
  - { type: text_visible, locator: { by: testid, value: welcome-banner }, value: "Welcome, ${params.expected_name}" }
```
Placeholder rules: `${ENV_VAR}` resolves from OS env vars, `.env`, or `UITEST_BASE_URL` default; `${params.key}` resolves from each entry in `params` (works in `step.value`, `assertion.value`, `locator.value`, and `locator.name`).
## 4. Authentication Strategy
### 4.1. Auth Flow
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart TB
    subgraph S1 ["1. Setup Phase (Once per Role)"]
        direction TB
        Env["CI Secrets / .env"] --> Auth["AuthManager<br/>(API or UI Login)"]
        Auth --> State["storage_state.&lt;role&gt;.json<br/>(Cookies + localStorage)"]
    end
    subgraph S2 ["2. Test Execution (Per Test)"]
        direction TB
        T1["Test 1 (admin)"] --> C1["Fresh BrowserContext<br/>with admin state"]
        T2["Test 2 (viewer)"] --> C2["Fresh BrowserContext<br/>with viewer state"]
        T3["Test 3 (login)"] --> C3["Fresh BrowserContext<br/>(anonymous)"]
    end
    State --> C1
    State --> C2
    classDef box fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    class Env,Auth,State,T1,T2,T3,C1,C2,C3 box
```
### 4.2. Auth Methods
| Auth Method | Recommended Pattern |
| :--- | :--- |
| Form / Session Cookie | Authenticate once per role via API (`POST /api/login`) or one UI login, save `context.storage_state(path=...)`, and reuse across fresh `BrowserContext`s. |
| JWT / Bearer Token | Fetch token via API and inject via `extra_http_headers` or `page.add_init_script()` into `localStorage`. |
| HTTP Basic Auth | Pass `http_credentials={"username": ..., "password": ...}` to `create_context()`. |
| OAuth 2.0 / SSO / Google | Never automate third-party login UIs in CI (CAPTCHAs/breakage). Test the OAuth gate anonymously (`TC-RAG-OAUTH-001`) or use a dev simulator override (`REQUIRE_GOOGLE_AUTH=false`). |
| MFA / 2FA | Use non-MFA test-env service accounts or generate TOTP codes with `pyotp`. |

Security rules: never commit `artifacts/auth/` or `storage_state*.json`; keep dedicated `auth: anonymous` login tests; refresh expired state via `UITEST_AUTH_TTL_SECONDS`; assign separate test accounts per parallel worker if tests mutate profile or log out.
## 5. Configuration and Settings
Precedence order: **OS environment variables** > **`.env`** > defaults in `src/uitest/config.py`.
```dotenv
# Core target and browser
UITEST_BASE_URL=http://localhost:3000
RAG_UI_URL=http://localhost:8501
UITEST_BROWSER=chromium          # chromium | firefox | webkit
UITEST_HEADLESS=false            # true for CI, false to watch live
UITEST_TIMEOUT_MS=10000
UITEST_SLOW_MO_MS=400            # ms delay between actions (0 for fast)
UITEST_PAUSE_SECONDS=10          # keep headed browser open before closing (0 in CI)
# Artifacts and auth cache
UITEST_TRACE_ON_FAILURE=true
UITEST_SCREENSHOT_ON_FAILURE=true
UITEST_AUTH_TTL_SECONDS=3600
UITEST_ARTIFACTS_DIR=artifacts
UITEST_AUTH_DIR=artifacts/auth
# Demo app credentials (never commit real secrets)
TEST_USER=alice@example.com
TEST_PASSWORD=change-me
```
## 6. Quick Start and Live Testing
### 6.1. One-Time Setup
One-time setup (run once in `d:\src\poc\apps\web-ui-tester`):
```powershell
cd d:\src\poc\apps\web-ui-tester
uv sync --extra dev
uv run playwright install chromium
Copy-Item .env.example .env
```
### 6.2. Live Test Scenarios
| Option | Step | Terminal | Command |
| :--- | :--- | :--- | :--- |
| **A: Local demo app** | 1. Start demo website on `:3000` | Terminal 1 | `cd d:\src\poc\apps\web-ui-tester; uv run python tests\demo_app.py` |
| **A: Local demo app** | 2. Run login smoke test (`example_login.yaml`) | Terminal 2 | `cd d:\src\poc\apps\web-ui-tester; $env:UITEST_HEADLESS="false"; $env:UITEST_SLOW_MO_MS="400"; $env:UITEST_PAUSE_SECONDS="5"; uv run uitest run tests/specs/example_login.yaml` |
| **B: Enterprise RAG UI** | 1. Start Streamlit Dev Simulator on `:8501` | Terminal 1 | `cd d:\src\enterprise-rag-pgvector-rbac; $env:REQUIRE_GOOGLE_AUTH="false"; uv run streamlit run streamlit_app.py --server.port 8501 --server.headless true` |
| **B: Enterprise RAG UI** | 2. Run login + chat E2E test (`enterprise_rag_chat_submit.yaml`) | Terminal 2 | `cd d:\src\poc\apps\web-ui-tester; $env:RAG_UI_URL="http://localhost:8501"; $env:UITEST_HEADLESS="false"; $env:UITEST_SLOW_MO_MS="400"; $env:UITEST_PAUSE_SECONDS="10"; uv run uitest run tests/specs/enterprise_rag_chat_submit.yaml` |
| **C: Unattended E2E** | Start Streamlit, wait for `/_stcore/health`, run `rag and dev-auth` headless, stop server | Single terminal | `cd d:\src\poc\apps\web-ui-tester; .\tests\run_rag_e2e.ps1` |
### 6.3. Sample Console Report
Sample console test result report (rendered automatically by `render_console_report()` after every run):
```text
╭────────────────────────────── Web UI Tester Summary ──────────────────────────────╮
│ FAILED  |  Passed: 1  Failed: 1  Skipped: 0  Total: 2  (50.0%)  |  Duration: 4.5s │
╰───────────────────────────────────────────────────────────────────────────────────╯
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Status ┃ ID              ┃ Test Case   ┃  Time ┃ Details / Artifacts              ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ PASS   │ TC-RAG-DEV-001  │ Dev login   │ 1.50s │ -                                │
│ FAIL   │ TC-RAG-CHAT-001 │ Chat submit │ 3.00s │ AssertionError: stException ...  │
│        │                 │             │       │ artifacts\...\trace.zip          │
└────────┴─────────────────┴─────────────┴───────┴──────────────────────────────────┘
Summary JSON: artifacts\summary.json
Inspect trace: uv run playwright show-trace artifacts\...\trace.zip
```
## 7. CLI Commands and Built-in Specs
### 7.1. CLI Commands
| Task | Command (run inside `d:\src\poc\apps\web-ui-tester`) |
| :--- | :--- |
| Lint (Ruff) | `uv run --with ruff python -m ruff check --select E,W,F,I,B,S src pages tests` |
| Offline unit tests | `uv run pytest tests/test_schema_and_dsl.py -q` |
| Validate YAML specs | `uv run uitest validate tests/specs` |
| List YAML specs | `uv run uitest list tests/specs` |
| Run dev login spec | `uv run uitest run tests/specs/enterprise_rag_dev_login.yaml` |
| Run chat E2E spec | `uv run uitest run tests/specs/enterprise_rag_chat_submit.yaml` |
| Run OAuth gate spec | `uv run uitest run tests/specs/enterprise_rag_oauth_gate.yaml` |
| Run demo login spec | `uv run uitest run tests/specs/example_login.yaml` |
| Run unattended RAG E2E | `.\tests\run_rag_e2e.ps1` |
| Run by marker | `uv run uitest run tests/specs -m smoke` |
| Run in parallel | `uv run uitest run tests/specs -n auto` |
| Generate HTML report | `uv run uitest run tests/specs --html artifacts/report.html` |
| Generate JUnit XML | `uv run pytest tests/specs -p uitest.pytest_plugin --junitxml=artifacts/junit.xml` |
| Inspect failure trace | `uv run playwright show-trace artifacts\<test-name>\trace.zip` |
| Clear cached auth state | `uv run uitest clear-auth --role admin` (omit `--role` to clear all) |
### 7.2. Built-in Specs
| Spec File | ID | Markers | Target Requirement |
| :--- | :--- | :--- | :--- |
| `tests/specs/example_login.yaml` | `TC-AUTH-001` | `smoke`, `auth` | `tests/demo_app.py` on `:3000` |
| `tests/specs/enterprise_rag_dev_login.yaml` | `TC-RAG-DEV-001` | `smoke`, `rag`, `dev-auth` | Streamlit on `:8501` (`REQUIRE_GOOGLE_AUTH=false`) |
| `tests/specs/enterprise_rag_chat_submit.yaml` | `TC-RAG-CHAT-001` | `smoke`, `rag`, `dev-auth` | Streamlit on `:8501` (`REQUIRE_GOOGLE_AUTH=false`, `disciple` role, `gpt-5.4-mini`) |
| `tests/specs/enterprise_rag_oauth_gate.yaml` | `TC-RAG-OAUTH-001` | `smoke`, `rag`, `oauth-gate` | Streamlit on `:8501` (`REQUIRE_GOOGLE_AUTH=true`) |
## 8. Recording New UI Test Cases
```powershell
uv run playwright codegen http://localhost:8501
# Optional: save directly to pytest-playwright or load cached auth state
uv run playwright codegen http://localhost:8501 --target pytest-playwright -o tests\test_recorded.py
uv run playwright codegen http://localhost:8501 --load-storage artifacts\auth\storage_state.admin.json
```
| Recorded Playwright Call | YAML Spec Equivalent |
| :--- | :--- |
| `page.goto("http://localhost:8501/")` | `{ action: goto, value: / }` |
| `page.get_by_role("textbox", name="Email").fill("a@b.com")` | `{ action: fill, locator: { by: role, value: textbox, name: "Email" }, value: "a@b.com" }` |
| `page.get_by_role("button", name="Sign in").click()` | `{ action: click, locator: { by: role, value: button, name: "Sign in" } }` |
| `page.get_by_test_id("stChatInputTextArea").press("Enter")` | `{ action: press, locator: { by: testid, value: stChatInputTextArea }, value: "Enter" }` |
| `expect(page.get_by_text("Done")).to_be_visible()` | `{ type: visible, locator: { by: text, value: "Done" } }` |

Validate and execute any newly recorded spec with `uv run uitest validate tests/specs/<name>.yaml` and `uv run uitest run tests/specs/<name>.yaml`.
## 9. Reporting Status and Artifacts
Each YAML spec executes as a `YAMLSpecItem` inside pytest: **PASS (`.`)** when all steps and assertions succeed within `timeout_ms`, **FAIL (`F`)** on any timeout, strict-mode error, missing env/auth, or assertion failure, and **SKIP (`s`)** when excluded by marker or `skip`.
| Output | When Created | Path | Purpose |
| :--- | :--- | :--- | :--- |
| Terminal summary | Every run | stdout | Rich summary panel (`PASS`/`FAIL`, pass rate, duration), per-test table, concise error line, and `show-trace` hint. |
| Exit code | Every run | process | `0` = all passed, `1` = any failed (CI gate). |
| `summary.json` | Every run (auto) | `artifacts/summary.json` | `passed`, `failed`, `skipped`, `total`, `pass_rate`, `duration_seconds`, `failed_tests`, and per-test `results` via `pytest_sessionfinish`. |
| HTML report | `--html` flag | `artifacts/report.html` | Self-contained shareable report (`pytest-html`). |
| JUnit XML | `--junitxml` flag | `artifacts/junit.xml` | Standard CI test result XML. |
| Failure screenshot | On failure (auto) | `artifacts/<test-name>/failure.png` | Full-page screenshot at failure time. |
| Playwright trace | On failure (auto) | `artifacts/<test-name>/trace.zip` | Interactive DOM, console, and network timeline. |
| Console errors | On failure (if any) | `artifacts/<test-name>/console_errors.txt` | Browser console errors and uncaught `pageerror` messages. |
## 10. Reliability Lessons and Verification
### 10.1. Reliability Lessons
| Issue Encountered | Root Cause | Solution Applied |
| :--- | :--- | :--- |
| `KeyError: 'UITEST_BASE_URL'` | `interpolate_value()` only read `os.environ`. | Added `UITestSettings.runtime_env()` merging `.env` + settings defaults + `os.environ`. |
| `get_by_label` strict-mode violation (2 elements) | Streamlit `help="..."` adds a button with `aria-label="Help for ..."`. | Use `{ by: role, value: textbox, name: "..." }`. |
| Duplicate email text strict-mode violation | Streamlit renders email as both sidebar link and alert `<code>`. | Use `{ by: role, value: link, name: "..." }`. |
| Duplicate button strict-mode violation | `"🗑️ Clear"` matched both `"🗑️ Clear Chat History"` and `"🗑️ Clear"`. | Add `exact: true` to the `role` locator. |
| Repeated chat question strict-mode violation | Persisted checkpoint history keeps prior identical `<p>` prompts. | Added `nth` support (`nth: -1` targets `.last`) and click `🗑️ Clear` before submitting. |
| RBAC denial on biblical wisdom prompt | Dev Simulator defaults to `engineer`, not `disciple`. | Fill `➕ Add Custom Role (Optional)` with `disciple` before entering workspace. |
| False pass when LLM errored | Only asserting prompt visibility missed runtime errors. | Assert `"Response Streaming"` visible and `stException`, `stAlertContentError`, `"Access Denied / Not Found"`, `"Token Quota Exceeded / Turn-Off Active"`, and `"No authorized documentation found"` hidden. |
| Deprecated model caught live (`404 gpt-5-mini`) | `enterprise-rag-pgvector-rbac` defaulted to deprecated `gpt-5-mini`. | Updated `app/config.py`, `app/db/llm.py`, `app/db/manager.py`, `streamlit_app.py`, and tests to `gpt-5.4-mini`. |
| Browser closed too fast for visual inspection | Playwright closes immediately after the last assertion. | Added `UITEST_PAUSE_SECONDS` (active only when `UITEST_HEADLESS=false`). |
### 10.2. Verification Commands
```powershell
uv run --with ruff python -m ruff check --select E,W,F,I,B,S src pages tests
uv run pytest tests/test_schema_and_dsl.py -q
uv run uitest validate tests/specs
```
Current baseline: Ruff **All checks passed**, offline unit tests **11 passed**, and all 4 YAML specs validate cleanly.

## 12. Companion Repository Test Suites

The `web-ui-tester` is a companion tool in the `D:\src` workspace alongside `enterprise-rag-pgvector-rbac` and `quality-gate`. The table below summarizes the test commands and coverage from each companion repo so you can run the full workspace verification in one place.

| Repository | Test command | Coverage / Result | Relevant to web-ui-tester |
|------------|-------------|-------------------|---------------------------|
| `enterprise-rag-pgvector-rbac` | `python -m pytest -q` | **473 passed** — offline config in `tests/conftest.py`; retry backoff mocked in `tests/test_utilities.py`; `tests/test_architectural_invariants.py` pins six invariants (in-DB RBAC, empty-role short-circuit, structural subtyping, loop-scoped pools, strict Pydantic, zero AST execution) | SDLC workflow (`agent/workflow.py`) that `/api/v1/incidents` triggers; auth deps (`app/auth/dependencies.py`) used for the `X-User-Roles` header in Phase 1/2 |
| `quality-gate` | `python -m pytest tests/ -q` | **105 passed** — file executor `max_workers` capped to `len(file_meta)` in `quality_gate/pipeline.py` | Policy/guardrail contracts consumed by the RAG repo and its SDLC agents |
| `quality-gate` | `ruff check --select E,W,F,I,B,S quality_gate/ tests/` | exit 0 | Same ruff selector set used by web-ui-tester (`E,W,F,I,B,S`) |
| `quality-gate` | `quality-gate --prove` | Writes a passing `QualityProofAttestation` | Exit codes: `0` pass · `1` blocking findings · `2` config/policy error |

### 12.1. Full workspace verification (single terminal)

From `D:\src`:

```powershell
# 1. Enterprise RAG — 473 tests
cd D:\src\enterprise-rag-pgvector-rbac
python -m pytest -q

# 2. Quality Gate — 105 tests + ruff
cd D:\src\quality-gate
python -m pytest tests/ -q
ruff check --select E,W,F,I,B,S quality_gate/ tests/

# 3. Web UI Tester — 11 offline unit tests + ruff + YAML validation
cd D:\src\poc\apps\web-ui-tester
uv run pytest tests/test_schema_and_dsl.py -q
uv run --with ruff python -m ruff check --select E,W,F,I,B,S src pages tests
uv run uitest validate tests/specs
```

### 12.2. Cross-repo test relationships

- `web-ui-tester` specs (`tests/specs/`) target the Enterprise RAG Streamlit UI on `:8501` (see Section 6.2, Option B) — so the RAG repo must be running and its own test suite green before live UI specs are executed.
- The `/api/v1/incidents` SDLC flow (Section 11) exercises `agent/workflow.py` in the RAG repo; `quality-gate` supplies the AST policy, secret scanning, and HITL approval contracts that guard that workflow.
- All three repos use the same ruff strict selector set (`E,W,F,I,B,S`) for lint consistency.


## 11. Enterprise RAG Incident Intake SDLC Manual Test Case

### 11.1. Overview
End-to-end manual test for `POST /api/v1/incidents` on the Enterprise Zero-Trust RAG API (`http://localhost:8001`). Every submission (bug / feature / incident) triggers the LangGraph SDLC patch pipeline:

- **Investigate:** Architect proposes patches → Cross-Model Judge audits → Test-Triager runs pytest
- **Remediate:** Self-healing repair loop (max 1 attempt) → rollback on stagnation
- **Code change + PR:** Auto-commit + optional GitHub PR (low-risk), or Human-in-the-Loop pause then resume via `/api/v1/sdlc/approve` (high-risk)

### 11.2. Prerequisites
Run the setup script (from `D:\src\enterprise-rag-pgvector-rbac`):

```powershell
cd D:\src\enterprise-rag-pgvector-rbac
.\start-sdlc-demo.ps1
```

Or set up manually:

```powershell
git checkout main
git pull origin main
$env:REQUIRE_GOOGLE_AUTH="false"
$env:SDLC_PUSH="false"
$env:SDLC_MAX_REPAIRS="1"
$env:SDLC_TEST_TIMEOUT_SECONDS="30"
$env:SDLC_WEBHOOK_TIMEOUT_SECONDS="420"
$env:SDLC_DEFAULT_REPO="enterprise-rag-pgvector-rbac"
python -m uvicorn app.main:app --port 8001
```

Verify the service is up:

```powershell
curl -s http://localhost:8001/health
```

**Auth header** (required on every request below): `X-User-Roles: ["engineer"]`

Allowed roles for incident submission: `engineer`, `admin`, `executive`. A `guest` role receives `403`; no auth receives `401`.

### 11.3. Phase 1 — Low-Risk Incident (Auto-Approve → Commit/PR)
**Goal:** Exercise the full SDLC machine autonomously with no human approval required.

**Scenario:** P2 bug touching a low-risk file.

Submit the incident:

```powershell
$resp = curl -s -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d '{
    "type": "bug",
    "title": "Fix hardcoded timeout in health checker",
    "description": "The /health endpoint returns 503 when the DB is slow because the timeout is hardcoded to 1 second. Make it configurable via an env var with a 5s default.",
    "severity": "P2",
    "service": "api-gateway",
    "source": "alert"
  }'

$resp | ConvertFrom-Json | Select-Object `
  status, incident_id, `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="risk_tier";E={$_.sdlc.approval_card.risk_tier}}, `
  @{N="approval_status";E={$_.sdlc.approval_card.status}}, `
  @{N="pr_url";E={$_.sdlc.pull_request_url}}, `
  @{N="branch";E={$_.sdlc.branch}}
```

**Expected response (HTTP 200):**

| Field | Expected value |
|-------|---------------|
| `status` | `accepted` |
| `sdlc.status` | `completed` |
| `risk_tier` | `low_risk` |
| `approval_status` | `auto_approved` |
| `pull_request_url` | `null` (unless `SDLC_PUSH=true` + `GITHUB_TOKEN`) |
| `branch` | `fix-inc-<ID>` |

**Watch the uvicorn console** for one line per LangGraph node:

```
[SDLC] 1. initialize | Parsing event, checking policy, resolving active branch
[SDLC] 2. propose_patches | Calling LLM to propose patches
[SDLC] 3. apply_patches | Applying 1 patch(es)
[SDLC] 4. audit_patches | Running Cross-Model Judge on applied patches
[SDLC] 5. run_tests | Attempt 1/1
[SDLC] 7. synthesize_hermes_skill | Synthesizing SKILL.md and RL trajectory
[SDLC] 8. finalize | tests_passed=True
```

**Verify the code change on disk:**

```powershell
git -C D:\src\enterprise-rag-pgvector-rbac branch --list "fix-inc-*"
git -C D:\src\enterprise-rag-pgvector-rbac log --oneline -3
git -C D:\src\enterprise-rag-pgvector-rbac diff HEAD~1 --stat

# Hermes skill artifact synthesized
ls D:\src\enterprise-rag-pgvector-rbac\.agent\skills\hermes-inc-*-*\
```

Expected: a new branch `fix-inc-<ID>` with commit `Implement #INC-<ID>: Fix hardcoded timeout in health checker`, plus a `SKILL.md` under `.agent\skills\`.

### 11.4. Phase 2 — High-Risk Incident (HITL Pause → Approve → PR)
**Goal:** Exercise Human-in-the-Loop on a protected path, observe `pending_approval`, then resume via `/api/v1/sdlc/approve`.

High-risk prefixes (from `PolicyEngine.HIGH_RISK_PREFIXES`): `schema.sql`, `app/auth/`, `app/db/`, `Dockerfile`, `docker-compose.yml`.

**Step 2.1 — Submit the high-risk incident:**

```powershell
$resp2 = curl -s -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d '{
    "type": "bug",
    "title": "Add missing index on users.email for login lookup",
    "description": "Add a GIN index on users.email in schema.sql to speed up login lookups under load.",
    "severity": "P1",
    "service": "auth",
    "source": "alert"
  }'

$threadId = ($resp2 | ConvertFrom-Json).sdlc.thread_id
$patchSha = ($resp2 | ConvertFrom-Json).sdlc.approval_card.patch_sha256

$resp2 | ConvertFrom-Json | Select-Object `
  status, `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="risk_tier";E={$_.sdlc.approval_card.risk_tier}}, `
  @{N="approval_status";E={$_.sdlc.approval_card.status}}, `
  @{N="thread_id";E={$_.sdlc.thread_id}}, `
  @{N="interrupted";E={$_.sdlc.interrupted}}
```

**Expected response (HTTP 200):**

| Field | Expected value |
|-------|---------------|
| `sdlc.status` | `pending_approval` |
| `risk_tier` | `high_risk` |
| `approval_status` | `pending_human_approval` |
| `interrupted` | `true` |

The LangGraph `interrupt()` pauses execution inside `finalize()` **before** `git add/commit`. State is checkpointed under `thread_id`.

**Step 2.2 — Approve via HITL endpoint:**

```powershell
$approveResp = curl -s -X POST http://localhost:8001/api/v1/sdlc/approve `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d "{
    `\"thread_id`\": `\"$threadId`\",
    `\"human_approved`\": true,
    `\"expected_patch_sha256`\": `\"$patchSha`\"
  }"

$approveResp | ConvertFrom-Json | Select-Object `
  status, `
  @{N="approval_status";E={$_.result.approval_card.status}}, `
  @{N="pr_url";E={$_.result.pull_request_url}}, `
  @{N="branch";E={$_.result.branch}}
```

**Expected response (HTTP 200):**

| Field | Expected value |
|-------|---------------|
| `status` | `completed` |
| `approval_status` | `auto_approved` |
| `pull_request_url` | URL (if push enabled) or `null` |

**To reject instead:** send `human_approved: false` → `status: "rejected"`, no commit/PR.

**Step 2.3 — Verify on disk after approval:**

```powershell
git -C D:\src\enterprise-rag-pgvector-rbac log --oneline -3
git -C D:\src\enterprise-rag-pgvector-rbac show --stat HEAD
```

Expected: `schema.sql` modified and committed on `fix-inc-<ID>`.

### 11.5. Phase 3 — Inspect Investigation & Remediation Artifacts
After either flow completes, examine these fields from the `/api/v1/incidents` response:

| Field / Location | Meaning |
|------------------|---------|
| `sdlc.branch` | Git branch created (`fix-inc-<ID>`) |
| `sdlc.crew_trace` | Architect → Judge → Triager task outcomes |
| `sdlc.judge_verdict` | PASS/FAIL + rubric score + line references |
| `sdlc.triage_summary` | pytest failure category / passing targets |
| `sdlc.approval_card` | risk tier, affected files, `patch_sha256`, reason |
| `sdlc.hermes_skill` | Portable `SKILL.md` playbook name/path |
| `sdlc.hermes_trajectory` | ShareGPT RL conversation for training |
| `sdlc.pull_request_url` | Proposed PR (only if pushed) |
| `git log --oneline -3` | Commit `Implement #INC-<ID>: <title>` |
| `git show --stat HEAD` | Files changed by the remediation |
| `.agent\skills\hermes-inc-*\SKILL.md` | Distilled remediation playbook |

### 11.6. Phase 4 — Negative / Edge Paths
| # | Test | Header / Body | Expected |
|---|------|--------------|----------|
| 4a | Forbidden role | `X-User-Roles: ["guest"]` | `403 Forbidden` |
| 4b | No auth header | omit header | `401 Unauthorized` |
| 4c | Missing required fields | omit `title`/`description` | `422 Unprocessable` |
| 4d | Invalid type | `"type": "outage"` | `422 Unprocessable` |
| 4e | Extra unknown field | add `"junk": 1` | `422 Unprocessable` |
| 4f | Workflow timeout | exceed 420s | `status: "timeout"` |

**Example — 403 check:**

```powershell
curl -s -o nul -w "%{http_code}" -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"guest\"]" `
  -d '{"type":"bug","title":"x","description":"y"}'
# → 403
```

### 11.7. Phase 5 — End-to-End Checklist
- [ ] `/health` returns 200 on `:8001`
- [ ] Low-risk incident → `completed`, `auto_approved`, commit on `fix-inc-<ID>`
- [ ] `SKILL.md` written under `.agent\skills\`
- [ ] High-risk incident → `pending_approval`, `pending_human_approval`
- [ ] `POST /api/v1/sdlc/approve` with `human_approved: true` → `completed`, commit made
- [ ] `POST /api/v1/sdlc/approve` with `human_approved: false` → `rejected`, no commit
- [ ] Guest → `403`; no auth → `401`; bad payload → `422`

### 11.8. Environment Knobs
Set before starting uvicorn on port 8001:

| Env var | Default | Effect |
|---------|---------|--------|
| `REQUIRE_GOOGLE_AUTH` | `false` | Enables dev `X-User-Roles` header auth |
| `SDLC_PUSH` | `false` | If `true`, runs `git push` + calls GitHub to create PR (needs `GITHUB_TOKEN`) |
| `SDLC_MAX_REPAIRS` | `1` | Max self-heal repair attempts |
| `SDLC_TEST_TIMEOUT_SECONDS` | `30` | Per-pytest-run timeout |
| `SDLC_WEBHOOK_TIMEOUT_SECONDS` | `420` | Overall incident-handling timeout |
| `SDLC_DEFAULT_REPO` | `enterprise-rag-pgvector-rbac` | Repo name in GitHub PR payload |

