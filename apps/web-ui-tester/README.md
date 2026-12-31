# 🛡️ Web UI Tester
**One-liner:** Dual-mode Python Web UI automated testing tool powered by Playwright, pytest, Pydantic v2, and declarative YAML specs.
> Companion repos: [`enterprise-rag-pgvector-rbac`](../../../enterprise-rag-pgvector-rbac/README.md) · [`quality-gate`](../../../quality-gate/README.md)
## Table of Contents
- [1. Architecture](#1-architecture)
  - [1.1 Execution Flow](#11-execution-flow)
  - [1.2 Technology Stack](#12-technology-stack)
- [2. Quick Start and Live Testing](#2-quick-start-and-live-testing)
  - [2.1 One-Time Setup](#21-one-time-setup)
  - [2.2 Live Test Scenarios](#22-live-test-scenarios)
  - [2.3 Sample Console Report](#23-sample-console-report)
- [3. Modules and Layout](#3-modules-and-layout)
- [4. Test Case Specification](#4-test-case-specification)
  - [4.1 Authoring Modes](#41-authoring-modes)
  - [4.2 Locator Priority](#42-locator-priority)
  - [4.3 Example YAML Spec](#43-example-yaml-spec)
- [5. Authentication Strategy](#5-authentication-strategy)
  - [5.1 Auth Flow](#51-auth-flow)
  - [5.2 Auth Methods](#52-auth-methods)
- [6. Configuration and Settings](#6-configuration-and-settings)
- [7. CLI Commands and Built-in Specs](#7-cli-commands-and-built-in-specs)
  - [7.1 CLI Commands](#71-cli-commands)
  - [7.2 Built-in Specs](#72-built-in-specs)
- [8. Recording New UI Test Cases](#8-recording-new-ui-test-cases)
- [9. Reporting Status and Artifacts](#9-reporting-status-and-artifacts)
- [10. Reliability Lessons and Verification](#10-reliability-lessons-and-verification)
  - [10.1 Reliability Lessons](#101-reliability-lessons)
  - [10.2 Verification Commands](#102-verification-commands)
- [11. Companion Repositories](#11-companion-repositories)
- [12. Appendix Acronyms and Full Names](#12-appendix-acronyms-and-full-names)
## 1. Architecture
### 1.1 Execution Flow
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart LR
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
    style CLI fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Specs fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style POM fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Cfg fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Parser fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Plugin fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Auth fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style PW fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Assert fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Hooks fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Summary fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Reports fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Gate fill:#0f1623,stroke:#10b981,color:#e2e8f0
```
### 1.2 Technology Stack
**Table 1.1 — Core libraries, runners, and tooling stack.**
| Layer | Recommended Technology | Rationale |
|---|---|---|
| Browser Automation | `playwright` (sync API) | Built-in auto-waiting, network interception, trace viewer, multi-browser support, and isolated `BrowserContext` per test. |
| Test Runner | `pytest` | Fixtures, parameterization, markers, plugin hooks, and native CI exit codes. |
| Parallelism | `pytest-xdist` | Multi-worker execution (`-n auto`) and CI sharding. |
| Config and Validation | `pydantic` v2 + `pydantic-settings` | Strict schema validation (`extra="forbid"`) for settings and YAML test specs. |
| CLI Wrapper | `typer` + `rich` | Friendly commands (`validate`, `list`, `run`, `clear-auth`) delegating execution to pytest. |
| Reporting | `pytest-html` + `RunSummary` + Playwright Trace Viewer | Human-readable reports, machine-readable `summary.json`, and interactive DOM/network replay on failure. |
| Tooling | `uv` + `ruff` | Reproducible environments and strict `E,W,F,I,B,S` lint checks. |
## 2. Quick Start and Live Testing
### 2.1 One-Time Setup
One-time setup (commands below use Windows PowerShell; on Linux/macOS replace `$env:KEY="val"` with `export KEY="val"` and `\` with `/`):
```powershell
cd d:\src\poc\apps\web-ui-tester
uv sync --extra dev
uv run playwright install chromium
Copy-Item .env.example .env
```
### 2.2 Live Test Scenarios
**Table 2.1 — Live test scenarios for the demo app, Enterprise RAG UI, and unattended runner.**
| Option | Step | Terminal | Command |
|---|---|---|---|
| **A: Local demo app** | 1. Start demo website on `:3000` | Terminal 1 | `cd d:\src\poc\apps\web-ui-tester; uv run python tests\demo_app.py` |
| **A: Local demo app** | 2. Run login smoke test (`example_login.yaml`) | Terminal 2 | `cd d:\src\poc\apps\web-ui-tester; $env:UITEST_HEADLESS="false"; $env:UITEST_SLOW_MO_MS="400"; $env:UITEST_PAUSE_SECONDS="5"; uv run uitest run tests/specs/example_login.yaml` |
| **B: Enterprise RAG UI** | 1. Start Streamlit Dev Simulator on `:8501` | Terminal 1 | `cd d:\src\enterprise-rag-pgvector-rbac; $env:REQUIRE_GOOGLE_AUTH="false"; uv run streamlit run streamlit_app.py --server.port 8501 --server.headless true` |
| **B: Enterprise RAG UI** | 2. Run login + chat E2E test (`enterprise_rag_chat_submit.yaml`) | Terminal 2 | `cd d:\src\poc\apps\web-ui-tester; $env:RAG_UI_URL="http://localhost:8501"; $env:UITEST_HEADLESS="false"; $env:UITEST_SLOW_MO_MS="400"; $env:UITEST_PAUSE_SECONDS="10"; uv run uitest run tests/specs/enterprise_rag_chat_submit.yaml` |
| **C: Unattended E2E** | Start Streamlit, wait for `/_stcore/health`, run `rag and dev-auth` headless, stop server | Single terminal | `cd d:\src\poc\apps\web-ui-tester; .\tests\run_rag_e2e.ps1` |
### 2.3 Sample Console Report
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
## 3. Modules and Layout
**Table 3.1 — Repository modules, directories, and responsibilities.**
| Path | Responsibility |
|---|---|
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
| `src/uitest/pytest_plugin.py` | `pytest_collect_file` hook discovering `*.yaml`/`*.yml` under `specs/`, session-scoped Playwright browser reuse (fresh isolated `BrowserContext` per test, torn down in `pytest_sessionfinish`), pause support, and automatic `artifacts/summary.json` hooks. |
| `src/uitest/reporting/summary.py` | `RunSummary` + `TestResult` JSON writer and Rich console report renderer (panel, table, trace hints). |
| `src/uitest/cli.py` | Typer CLI (`validate`, `list`, `run`, `clear-auth`). |
| `pages/` | Example Page Object Model (`BasePage`, `LoginPage`). |
| `tests/demo_app.py` | Minimal stdlib HTTP server (`/login`, `/dashboard`) for zero-dependency live browser smoke tests. |
| `tests/run_rag_e2e.ps1` | Unattended runner: starts Streamlit Dev Simulator, waits for `/_stcore/health`, runs `rag and dev-auth` specs headless, and stops Streamlit. |
| `tests/specs/` | Declarative YAML UI test specifications. |
| `tests/test_schema_and_dsl.py` | Offline unit tests for schema validation, interpolation, locators, runner dispatch, auth TTL, and summary plugin hooks. |
## 4. Test Case Specification
Every UI test case is structured into four canonical parts: **Metadata** (`id`, `name`, `tags`, `timeout_ms`), **Preconditions** (`base_url`, `auth` role, `params`), **Steps** (ordered actions), and **Assertions** (expected outcomes).
### 4.1 Authoring Modes
**Table 4.1 — Supported UI test authoring modes and tradeoffs.**
| Authoring Mode | Best For | Key Tradeoff |
|---|---|---|
| Declarative YAML (`tests/specs/*.yaml`) | Smoke tests, mixed dev/QA teams, AI-generated specs | Strict Pydantic schema validation before execution; easy to diff in Git. |
| Python Page Object Model (`pages/` + `tests/test_*.py`) | Complex flows, loops, API setup/teardown | Full IDE autocomplete and debugging; no DSL parser overhead. |
| BDD / Gherkin (`pytest-bdd`) | Business/product stakeholder collaboration | Optional plain-English layer over the same Playwright runner. |
### 4.2 Locator Priority
**Table 4.2 — Accessibility-first locator strategies ordered by stability.**
| Priority | `by` Strategy | YAML Example | Stability |
|---|---|---|---|
| 1 | `role` | `{ by: role, value: button, name: "Sign in", exact: true }` | Highest (matches accessibility tree) |
| 2 | `label` | `{ by: label, value: "Email" }` | High (watch for tooltip `aria-label` duplicates in Streamlit) |
| 3 | `placeholder` | `{ by: placeholder, value: "e.g. security_auditor" }` | High for optional inputs |
| 4 | `testid` | `{ by: testid, value: "stChatInputTextArea" }` | High (explicit UI contract) |
| 5 | `text` | `{ by: text, value: "Response Streaming", nth: -1 }` | Medium (use `nth: -1` for latest repeated element) |
| 6 | `css` / `xpath` | `{ by: css, value: "#submit" }` | Lowest (last resort only) |
### 4.3 Example YAML Spec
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
## 5. Authentication Strategy
### 5.1 Auth Flow
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart LR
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
    style Env fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style Auth fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style State fill:#0f1623,stroke:#10b981,color:#e2e8f0
    style T1 fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style T2 fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style T3 fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style C1 fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style C2 fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
    style C3 fill:#0f1623,stroke:#06b6d4,color:#e2e8f0
```
### 5.2 Auth Methods
**Table 5.1 — Supported authentication patterns for automated browser tests.**
| Auth Method | Recommended Pattern |
|---|---|
| Form / Session Cookie | Authenticate once per role via API (`POST /api/login`) or one UI login, save `context.storage_state(path=...)`, and reuse across fresh `BrowserContext`s. |
| JWT / Bearer Token | Fetch token via API and inject via `extra_http_headers` or `page.add_init_script()` into `localStorage`. |
| HTTP Basic Auth | Pass `http_credentials={"username": ..., "password": ...}` to `create_context()`. |
| OAuth 2.0 / SSO / Google | Never automate third-party login UIs in CI (CAPTCHAs/breakage). Test the OAuth gate anonymously (`TC-RAG-OAUTH-001`) or use a dev simulator override (`REQUIRE_GOOGLE_AUTH=false`). |
| MFA / 2FA | Use non-MFA test-env service accounts or generate TOTP codes with `pyotp`. |

Security rules: never commit `artifacts/auth/` or `storage_state*.json`; keep dedicated `auth: anonymous` login tests; refresh expired state via `UITEST_AUTH_TTL_SECONDS`; assign separate test accounts per parallel worker if tests mutate profile or log out.
## 6. Configuration and Settings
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
## 7. CLI Commands and Built-in Specs
### 7.1 CLI Commands
**Table 7.1 — Common CLI commands for linting, validating, running, and debugging tests.**
| Task | Command (run inside `d:\src\poc\apps\web-ui-tester`) |
|---|---|
| Lint (Ruff) | `uv run --with ruff python -m ruff check --select E,W,F,I,B,S src pages tests` |
| Offline unit tests | `uv run pytest tests/test_schema_and_dsl.py -q` |
| Validate YAML specs | `uv run uitest validate tests/specs` |
| List YAML specs | `uv run uitest list tests/specs` |
| Run dev login spec | `uv run uitest run tests/specs/enterprise_rag_dev_login.yaml` |
| Run chat E2E spec | `uv run uitest run tests/specs/enterprise_rag_chat_submit.yaml` |
| Run OAuth gate spec | `uv run uitest run tests/specs/enterprise_rag_oauth_gate.yaml` |
| Run demo login spec | `uv run uitest run tests/specs/example_login.yaml` |
| Run unattended RAG E2E | `uv run uitest run tests/specs -m "rag and dev-auth"` (or wrap with `.\tests\run_rag_e2e.ps1` to auto-start/stop Streamlit) |
| Run by marker | `uv run uitest run tests/specs -m smoke` |
| Run in parallel | `uv run uitest run tests/specs -n auto` |
| Generate HTML report | `uv run uitest run tests/specs --html artifacts/report.html` |
| Generate JUnit XML | `uv run pytest tests/specs -p uitest.pytest_plugin --junitxml=artifacts/junit.xml` |
| Inspect failure trace | `uv run playwright show-trace artifacts\<test-name>\trace.zip` |
| Clear cached auth state | `uv run uitest clear-auth --role admin` (omit `--role` to clear all) |
### 7.2 Built-in Specs
**Table 7.2 — Built-in YAML test specifications and target requirements.**
| Spec File | ID | Markers | Target Requirement |
|---|---|---|---|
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

**Table 8.1 — Playwright codegen calls mapped to YAML spec equivalents.**
| Recorded Playwright Call | YAML Spec Equivalent |
|---|---|
| `page.goto("http://localhost:8501/")` | `{ action: goto, value: / }` |
| `page.get_by_role("textbox", name="Email").fill("a@b.com")` | `{ action: fill, locator: { by: role, value: textbox, name: "Email" }, value: "a@b.com" }` |
| `page.get_by_role("button", name="Sign in").click()` | `{ action: click, locator: { by: role, value: button, name: "Sign in" } }` |
| `page.get_by_test_id("stChatInputTextArea").press("Enter")` | `{ action: press, locator: { by: testid, value: stChatInputTextArea }, value: "Enter" }` |
| `expect(page.get_by_text("Done")).to_be_visible()` | `{ type: visible, locator: { by: text, value: "Done" } }` |

Validate and execute any newly recorded spec with `uv run uitest validate tests/specs/<name>.yaml` and `uv run uitest run tests/specs/<name>.yaml`.
## 9. Reporting Status and Artifacts
Each YAML spec executes as a `YAMLSpecItem` inside pytest: **PASS (`.`)** when all steps and assertions succeed within `timeout_ms`, **FAIL (`F`)** on any timeout, strict-mode error, missing env/auth, or assertion failure, and **SKIP (`s`)** when excluded by marker or `skip`.

**Table 9.1 — Test reporting outputs, triggers, and artifact paths.**
| Output | When Created | Path | Purpose |
|---|---|---|---|
| Terminal summary | Every run | stdout | Rich summary panel (`PASS`/`FAIL`, pass rate, duration), per-test table, concise error line, and `show-trace` hint. |
| Exit code | Every run | process | `0` = all passed, `1` = any failed (CI gate). |
| `summary.json` | Every run (auto) | `artifacts/summary.json` | `passed`, `failed`, `skipped`, `total`, `pass_rate`, `duration_seconds`, `failed_tests`, and per-test `results` via `pytest_sessionfinish`. |
| HTML report | `--html` flag | `artifacts/report.html` | Self-contained shareable report (`pytest-html`). |
| JUnit XML | `--junitxml` flag | `artifacts/junit.xml` | Standard CI test result XML. |
| Failure screenshot | On failure (auto) | `artifacts/<test-name>/failure.png` | Full-page screenshot at failure time. |
| Playwright trace | On failure (auto) | `artifacts/<test-name>/trace.zip` | Interactive DOM, console, and network timeline. |
| Console errors | On failure (if any) | `artifacts/<test-name>/console_errors.txt` | Browser console errors and uncaught `pageerror` messages. |

CI invocation (headless, JUnit + HTML artifacts):
```bash
UITEST_HEADLESS=true UITEST_SLOW_MO_MS=0 UITEST_PAUSE_SECONDS=0 \
  uv run uitest run tests/specs -m smoke --html artifacts/report.html --junitxml artifacts/junit.xml
```
## 10. Reliability Lessons and Verification
### 10.1 Reliability Lessons
**Table 10.1 — Common UI testing issues encountered, root causes, and fixes applied.**
| Issue Encountered | Root Cause | Solution Applied |
|---|---|---|
| `KeyError: 'UITEST_BASE_URL'` | `interpolate_value()` only read `os.environ`. | Added `UITestSettings.runtime_env()` merging `.env` + settings defaults + `os.environ`. |
| `get_by_label` strict-mode violation (2 elements) | Streamlit `help="..."` adds a button with `aria-label="Help for ..."`. | Use `{ by: role, value: textbox, name: "..." }`. |
| Duplicate email text strict-mode violation | Streamlit renders email as both sidebar link and alert `<code>`. | Use `{ by: role, value: link, name: "..." }`. |
| Duplicate button strict-mode violation | `"🗑️ Clear"` matched both `"🗑️ Clear Chat History"` and `"🗑️ Clear"`. | Add `exact: true` to the `role` locator. |
| Repeated chat question strict-mode violation | Persisted checkpoint history keeps prior identical `<p>` prompts. | Added `nth` support (`nth: -1` targets `.last`) and click `🗑️ Clear` before submitting. |
| RBAC denial on biblical wisdom prompt | Dev Simulator defaults to `engineer`, not `disciple`. | Fill `➕ Add Custom Role (Optional)` with `disciple` before entering workspace. |
| False pass when LLM errored | Only asserting prompt visibility missed runtime errors. | Assert `"Response Streaming"` visible and `stException`, `stAlertContentError`, `"Access Denied / Not Found"`, `"Token Quota Exceeded / Turn-Off Active"`, and `"No authorized documentation found"` hidden. |
| Deprecated model caught live (`404 gpt-5-mini`) | `enterprise-rag-pgvector-rbac` defaulted to deprecated `gpt-5-mini`. | Updated `app/config.py`, `app/db/llm.py`, `app/db/manager.py`, `streamlit_app.py`, and tests to `gpt-5.4-mini`. |
| Browser closed too fast for visual inspection | Playwright closes immediately after the last assertion. | Added `UITEST_PAUSE_SECONDS` (active only when `UITEST_HEADLESS=false`). |
### 10.2 Verification Commands
```powershell
uv run --with ruff python -m ruff check --select E,W,F,I,B,S src pages tests
uv run pytest tests/test_schema_and_dsl.py -q
uv run uitest validate tests/specs
```
Current baseline: Ruff **All checks passed**, offline unit tests **11 passed**, and all 4 YAML specs validate cleanly.
## 11. Companion Repositories
For backend SDLC incident-intake playbooks, AST/policy guardrails, and full companion test suites, see each repository's own README.md:

**Table 11.1 — Companion repositories and scope.**
| Repository | Path | Covered There |
|---|---|---|
| `enterprise-rag-pgvector-rbac` | [`enterprise-rag-pgvector-rbac/README.md`](../../../enterprise-rag-pgvector-rbac/README.md) | `/api/v1/incidents` SDLC workflow, HITL approval, RBAC/auth deps, and RAG pytest suite |
| `quality-gate` | [`quality-gate/README.md`](../../../quality-gate/README.md) | AST/policy guardrails, secret scanning, `--prove` attestation, and quality-gate pytest suite |
## 12. Appendix Acronyms and Full Names
Shared platform acronyms live in [`enterprise-rag-pgvector-rbac/README.md`](../../../enterprise-rag-pgvector-rbac/README.md#11-appendix-acronyms-and-full-names). Repo-specific acronyms only:

**Table 12.1 — Acronyms and full names used in this README, grouped by category.**
| Category | Acronym | Full Name |
|---|---|---|
| **AI and Testing** | BDD | Behavior-Driven Development |
| **AI and Testing** | DSL | Domain-Specific Language |
| **AI and Testing** | E2E | End-to-End |
| **AI and Testing** | POM | Page Object Model |
| **AI and Testing** | QA | Quality Assurance |
| **Security and Auth** | 2FA | Two-Factor Authentication |
| **Security and Auth** | MFA | Multi-Factor Authentication |
| **Security and Auth** | OAuth | Open Authorization |
| **Security and Auth** | SSO | Single Sign-On |
| **Security and Auth** | TOTP | Time-Based One-Time Password |
| **Web and Formats** | CSS | Cascading Style Sheets |
| **Web and Formats** | DOM | Document Object Model |
| **Web and Formats** | HTML | Hypertext Markup Language |
| **Web and Formats** | URL | Uniform Resource Locator |
| **Web and Formats** | XML | Extensible Markup Language |
| **DevOps and Tooling** | IDE | Integrated Development Environment |
| **DevOps and Tooling** | OS | Operating System |
