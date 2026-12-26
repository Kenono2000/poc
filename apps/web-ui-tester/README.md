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
  - [11.3. Phase 1 Low-Risk Incident](#113-phase-1-low-risk-incident)
  - [11.4. Phase 2 High-Risk Incident](#114-phase-2-high-risk-incident)
  - [11.5. Phase 3 Inspect Investigation and Remediation Artifacts](#115-phase-3-inspect-investigation-and-remediation-artifacts)
  - [11.6. Phase 4 Negative and Edge Paths](#116-phase-4-negative-and-edge-paths)
  - [11.7. Phase 5 Patch Safety and Rollback Cases](#117-phase-5-patch-safety-and-rollback-cases)
  - [11.8. Phase 6 End-to-End Checklist](#118-phase-6-end-to-end-checklist)
  - [11.9. Environment Knobs](#119-environment-knobs)
  - [11.10. Automated Regression Reference](#1110-automated-regression-reference)
- [12. Companion Repository Test Suites](#12-companion-repository-test-suites)
  - [12.1. Full Workspace Verification](#121-full-workspace-verification)
  - [12.2. Cross-Repo Test Relationships](#122-cross-repo-test-relationships)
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
One-time setup (commands below use Windows PowerShell; on Linux/macOS replace `$env:KEY="val"` with `export KEY="val"` and `\` with `/`):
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
CI invocation (headless, JUnit + HTML artifacts):
```bash
UITEST_HEADLESS=true UITEST_SLOW_MO_MS=0 UITEST_PAUSE_SECONDS=0 \
  uv run uitest run tests/specs -m smoke --html artifacts/report.html --junitxml artifacts/junit.xml
```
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
## 11. Enterprise RAG Incident Intake SDLC Manual Test Case
### 11.1. Overview
End-to-end manual test for `POST /api/v1/incidents` on the Enterprise Zero-Trust RAG API (`http://localhost:8001`). Every submission (bug / feature / incident) triggers the LangGraph SDLC patch pipeline:

1. **Initialize:** parse the incident, fence untrusted issue text, and create/checkout a feature branch named `feature/AGENT-<issue-number>-<title-slug>` (for `/api/v1/incidents`, `<issue-number>` is `1` and `<title-slug>` is the first 40 lowercase slug characters of the title).
2. **Propose and apply patches:** the Architect LLM receives relevant verbatim file excerpts. Patches for existing files must use exact, non-empty, non-no-op `search`/`replace` blocks copied from the file. Python results are syntax-checked before anything is written; failed or no-op patches are recorded as violations and skipped.
3. **Audit:** the Cross-Model Judge audits the effective diff (replacement fragments are dedented so indented snippets are valid), static AST/secret/STRIDE policy runs, and a deterministic requirement-coverage gate verifies the issue's requested test/file scope was not silently dropped during repair.
4. **Test:** the Test-Triager runs `SDLC_TEST_COMMAND` **plus any test files modified or added by the applied patches**. Failures trigger the self-healing repair loop (full issue description + previously touched files + targeted file excerpts, max `SDLC_MAX_REPAIRS` attempts).
5. **Finalize:** low-risk patches commit only the applied files on the feature branch, then optionally push and create a GitHub PR; high-risk patches pause via LangGraph `interrupt()` for human approval via `/api/v1/sdlc/approve`. Rolled-back runs never commit and never synthesize a "verified" Hermes skill.

**Truthful `sdlc.status` values:**

| `sdlc.status` | When it occurs | On-disk outcome |
|---------------|----------------|-----------------|
| `completed` | Patch(es) applied, audit/tests passed (review notes may still be attached) | Commit created on the feature branch; pushed/PR only if actually enabled and requested |
| `rolled_back` | Audit, requirement-coverage gate, or tests failed and could not be repaired | Sandbox files restored to pre-patch state; approval card `rejected` with the violation reason; no commit, no Hermes skill |
| `no_changes` | No patch applied or no staged diff after apply | Nothing committed; `git_error` explains why |
| `failed` | Stagnation circuit breaker tripped (identical failing patch digest repeated) | Nothing committed |
| `pending_approval` | High-risk file patch paused before commit | No commit until approved; resume via `/api/v1/sdlc/approve` |
| `rejected` | Human reviewer rejected the HITL proposal | Nothing committed, no PR |
| `timeout` | Overall workflow exceeded `SDLC_WEBHOOK_TIMEOUT_SECONDS` | Endpoint returns `{ "status": "timeout", ... }` with no `sdlc` payload |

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
$env:SDLC_PUSH="false"   # set "true" only to test push + PR (needs GITHUB_TOKEN + origin remote)
$env:SDLC_MAX_REPAIRS="1"
$env:SDLC_TEST_TIMEOUT_SECONDS="150"
$env:SDLC_WEBHOOK_TIMEOUT_SECONDS="420"
$env:SDLC_TEST_COMMAND="python -m pytest -q tests/test_utilities.py tests/test_rag.py"
$env:SDLC_DEFAULT_REPO="enterprise-rag-pgvector-rbac"
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

> **Notes**
> - `SDLC_TEST_COMMAND` may list an explicit pytest subset; test files modified or created by applied patches are appended automatically so the gate always runs them.
> - `SDLC_PUSH=true` is read from `.env` or the uvicorn process environment. When disabled, finalize logs that push was skipped and returns `pushed: false`. When enabled, the feature branch is pushed with `git push -u origin <branch>`; PR creation needs `GITHUB_TOKEN` and an `owner/repo` slug (`SDLC_DEFAULT_REPO` with owner, or derived from `git remote get-url origin`). Missing token/slug logs a warning and returns `pull_request_url: null`.
> - Model names come from `.env` (`SDLC_CODING_MODEL`, `LLM_CHAT_MODEL`, `EMBEDDING_MODEL`); there are no hard-coded model defaults.

Verify the service is up:

```powershell
curl -s http://localhost:8001/health
```

**Auth header** (required on every request below): `X-User-Roles: ["engineer"]`

Allowed roles for incident submission: `engineer`, `admin`, `executive`. A `guest` role receives `403`; no auth receives `401`.

### 11.3. Phase 1 Low-Risk Incident
**Goal:** Exercise the full SDLC machine autonomously with no human approval required, including a requirement that the issue explicitly asks for a unit test.

**Scenario:** P2 bug touching low-risk files `app/main.py` and `tests/test_observability_and_health.py`. The issue asks for `Cache-Control: no-store` on `/health` and `/healthz` **and** a unit test confirming both probes return `no-store` — this exercises the requirement-coverage gate and automatic execution of modified test files.

Submit the incident:

```powershell
$resp = curl -s -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d '{
    "type": "bug",
    "title": "Disable response caching on /health and /healthz probes",
    "description": "Reverse proxies and CDNs can cache stale 200 responses from GET /health and GET /healthz in app/main.py. Add a Cache-Control: no-store response header via FastAPI Response parameter on both endpoints (keep the existing JSON response bodies unchanged), and add a unit test confirming both probes return no-store.",
    "severity": "P2",
    "service": "api-gateway",
    "source": "alert"
  }'

$resp | ConvertFrom-Json | Select-Object `
  status, incident_id, `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="issue_id";E={$_.sdlc.issue_id}}, `
  @{N="risk_tier";E={$_.sdlc.approval_card.risk_tier}}, `
  @{N="approval_status";E={$_.sdlc.approval_card.status}}, `
  @{N="affected_files";E={$_.sdlc.approval_card.affected_files -join ", "}}, `
  @{N="pushed";E={$_.sdlc.pushed}}, `
  @{N="pr_url";E={$_.sdlc.pull_request_url}}, `
  @{N="branch";E={$_.sdlc.branch}}, `
  @{N="rolled_back";E={$_.sdlc.rolled_back}}
```

**New low-risk incident submission (repeat intake of the same payload):**

```powershell
$resp_new = curl -s -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d '{
    "type": "bug",
    "title": "Disable response caching on /health and /healthz probes",
    "description": "Reverse proxies and CDNs can cache stale 200 responses from GET /health and GET /healthz in app/main.py. Add a Cache-Control: no-store response header via FastAPI Response parameter on both endpoints (keep the existing JSON response bodies unchanged), and add a unit test confirming both probes return no-store.",
    "severity": "P2",
    "service": "api-gateway",
    "source": "alert"
  }'

$resp_new | ConvertFrom-Json | Select-Object `
  status, incident_id, `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="risk_tier";E={$_.sdlc.approval_card.risk_tier}}, `
  @{N="approval_status";E={$_.sdlc.approval_card.status}}
```

| Field | Expected value |
|-------|---------------|
| `status` | `accepted` |
| `sdlc.status` | `completed` |
| `sdlc.issue_id` | `1` |
| `risk_tier` | `low_risk` |
| `approval_status` | `auto_approved` |

**Another incident submission variation — high-risk auth index (Phase 2 HITL):**

```powershell
$resp_variation = curl -s -X POST http://localhost:8001/api/v1/incidents `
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

$resp_variation | ConvertFrom-Json | Select-Object `
  status, `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="risk_tier";E={$_.sdlc.approval_card.risk_tier}}, `
  @{N="approval_status";E={$_.sdlc.approval_card.status}}, `
  @{N="thread_id";E={$_.sdlc.thread_id}}, `
  @{N="interrupted";E={$_.sdlc.interrupted}}
```

| Field | Expected value |
|-------|---------------|
| `status` | `accepted` |
| `sdlc.status` | `pending_approval` |
| `risk_tier` | `high_risk` |
| `approval_status` | `pending_human_approval` |
| `interrupted` | `true` |

**New low-risk incident submission (fresh intake):**

```powershell
$resp_fresh = curl -s -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d '{
    "type": "bug",
    "title": "Disable response caching on /health and /healthz probes",
    "description": "Reverse proxies and CDNs can cache stale 200 responses from GET /health and GET /healthz in app/main.py. Add a Cache-Control: no-store response header via FastAPI Response parameter on both endpoints (keep the existing JSON response bodies unchanged), and add a unit test confirming both probes return no-store.",
    "severity": "P2",
    "service": "api-gateway",
    "source": "alert"
  }'

$resp_fresh | ConvertFrom-Json | Select-Object `
  status, incident_id, `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="risk_tier";E={$_.sdlc.approval_card.risk_tier}}, `
  @{N="approval_status";E={$_.sdlc.approval_card.status}}, `
  @{N="branch";E={$_.sdlc.branch}}, `
  @{N="rolled_back";E={$_.sdlc.rolled_back}}
```

| Field | Expected value |
|-------|---------------|
| `status` | `accepted` |
| `sdlc.status` | `completed` |
| `sdlc.issue_id` | `1` |
| `risk_tier` | `low_risk` |
| `approval_status` | `auto_approved` |
| `branch` | `feature/AGENT-1-disable-response-caching-on-health-and-h` |
| `rolled_back` | `false` |

**Low-risk incident that fails the quality gate (violations present, still auto-approved):**

Same caching payload as above, but the applied patch introduces a quality gate violation (e.g. a lint/ruff finding or a missing/incorrect search block that requires repair). Because the risk tier is `low_risk`, no HITL pause occurs — the workflow self-heals via `repair_patches`, and the commit/PR is created with the violations recorded in the approval card for human review.

Submit the incident:

```powershell
$resp_qgfail = curl -s -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d '{
    "type": "bug",
    "title": "Disable response caching on /health and /healthz probes",
    "description": "Reverse proxies and CDNs can cache stale 200 responses from GET /health and GET /healthz in app/main.py. Add a Cache-Control: no-store response header via FastAPI Response parameter on both endpoints (keep the existing JSON response bodies unchanged), and add a unit test confirming both probes return no-store.",
    "severity": "P2",
    "service": "api-gateway",
    "source": "alert"
  }'

$resp_qgfail | ConvertFrom-Json | Select-Object `
  status, incident_id, `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="risk_tier";E={$_.sdlc.approval_card.risk_tier}}, `
  @{N="approval_status";E={$_.sdlc.approval_card.status}}, `
  @{N="reason";E={$_.sdlc.approval_card.reason}}, `
  @{N="branch";E={$_.sdlc.branch}}, `
  @{N="rolled_back";E={$_.sdlc.rolled_back}}
```

| Field | Expected value |
|-------|---------------|
| `status` | `accepted` |
| `sdlc.status` | `completed` |
| `sdlc.issue_id` | `1` |
| `risk_tier` | `low_risk` |
| `approval_status` | `auto_approved` |
| `approval_card.reason` | Starts with `Quality gate violations found; commit and PR created for review:` and lists the violation(s) |
| `branch` | `feature/AGENT-1-disable-response-caching-on-health-and-h` |
| `rolled_back` | `false` |

The PR description will include a `### Quality Gate Violations (where → what)` section with file/line-level detail for each violation, plus `### Affected Files` listing both `app/main.py` and `tests/test_observability_and_health.py`.

**Expected response (HTTP 200):**

| Field | Expected value |
|-------|---------------|
| `status` | `accepted` |
| `sdlc.status` | `completed` |
| `sdlc.issue_id` | `1` (incident intake maps submissions to issue number `1`) |
| `sdlc.branch` | `feature/AGENT-1-disable-response-caching-on-health-and-h` (pattern `feature/AGENT-<issue-number>-<40-char-slug>`) |
| `risk_tier` | `low_risk` |
| `approval_status` | `auto_approved` |
| `affected_files` | includes both `app/main.py` and `tests/test_observability_and_health.py` |
| `sdlc.judge_verdict.verdict` | `PASS` |
| `pushed` | `true` only when `SDLC_PUSH=true` + remote + push succeeds; otherwise `false` |
| `pull_request_url` | PR URL only when pushed and `GITHUB_TOKEN` + resolvable `owner/repo`; otherwise `null` |
| `rolled_back` | `false` |

`approval_card.reason` should be `All security gates, Judge rubric, and pytest checks passed.` If the patch is good but review notes exist, expect `auto_approved` with the violation/test summary in `reason`.

**Expected `crew_trace` for the clean happy path:**

- `propose_patches` (`completed`): `Proposed 2 file patch(es): app/main.py, tests/test_observability_and_health.py`
- `audit_patches` (`completed`): `Judge verdict=PASS (score=1.0)`
- `run_tests` (`completed`): `All requested test targets passed (returncode=0).` — the modified test file is run even though `SDLC_TEST_COMMAND` lists only `tests/test_utilities.py tests/test_rag.py`
- If repair was needed, extra `repair_patches` → `audit_patches` → `run_tests` entries appear; the repair prompt retains the full issue description and the previously touched files so the test patch is not dropped.

**Watch the uvicorn console** for one line per LangGraph node:

```
[SDLC] 1. initialize | Parsing event, checking policy, resolving active branch
[SDLC] 2. propose_patches | Calling LLM to propose patches
[SDLC] 3. apply_patches | Applying 2 patch(es)
[SDLC] 4. audit_patches | Running Cross-Model Judge on applied patches
[SDLC] 5. run_tests | Attempt 1/1
[SDLC] 7. synthesize_hermes_skill | Synthesizing SKILL.md and RL trajectory
[SDLC] 8. finalize | tests_passed=True
```

**Verify the code change and headers on disk:**

```powershell
curl.exe -s -D - -o nul http://localhost:8001/health
curl.exe -s -D - -o nul http://localhost:8001/healthz
# Expected headers on both: cache-control: no-store, max-age=0 ; pragma: no-cache ; expires: 0

.venv\Scripts\python.exe -m pytest -q tests/test_observability_and_health.py
```

**Verify git state, optional push/PR, and Hermes artifact:**

```powershell
git -C D:\src\enterprise-rag-pgvector-rbac branch --show-current
git -C D:\src\enterprise-rag-pgvector-rbac log --oneline -3
git -C D:\src\enterprise-rag-pgvector-rbac show --stat HEAD
git -C D:\src\enterprise-rag-pgvector-rbac status --short

# Hermes skill artifact synthesized (slug is first 36 chars of title)
ls D:\src\enterprise-rag-pgvector-rbac\.agent\skills\hermes-issue-1-disable-response-caching-on-health-a\

# Only when SDLC_PUSH=true and push/PR succeeded:
git -C D:\src\enterprise-rag-pgvector-rbac ls-remote --heads origin "feature/AGENT-1-*"
gh pr list --repo <owner>/enterprise-rag-pgvector-rbac --head feature/AGENT-1-disable-response-caching-on-health-and-h
```

Expected:
- Current branch is `feature/AGENT-1-disable-response-caching-on-health-and-h`.
- `HEAD` commit subject: `Implement #1: Disable response caching on /health and /healthz probes`.
- `show --stat HEAD` lists both `app/main.py` and `tests/test_observability_and_health.py` (only applied files are staged).
- `SKILL.md` exists under `.agent\skills\hermes-issue-1-disable-response-caching-on-health-a\`.
- With `SDLC_PUSH=true`, the branch exists on `origin`; `pull_request_url` is non-null only if PR creation succeeded (check uvicorn logs for `Created GitHub PR ...` or a `GitHub PR creation skipped/failed` warning).

### 11.4. Phase 2 High-Risk Incident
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
| `sdlc.branch` | `feature/AGENT-1-<title-slug>` (feature branch created in `initialize`) |

The LangGraph `interrupt()` pauses execution inside `finalize()` **before** `git add/commit`. State is checkpointed under `thread_id`. If the high-risk patch fails audit/tests and is rolled back before this point, the workflow does **not** interrupt: it returns `sdlc.status: "rolled_back"` with `approval_card.status: "rejected"` and the rollback reason.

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
  @{N="result_status";E={$_.result.status}}, `
  @{N="approval_status";E={$_.result.approval_card.status}}, `
  @{N="pushed";E={$_.result.pushed}}, `
  @{N="pr_url";E={$_.result.pull_request_url}}, `
  @{N="branch";E={$_.result.branch}}
```

**Expected response (HTTP 200):**

| Field | Expected value |
|-------|---------------|
| `status` | `ok` (approval endpoint envelope) |
| `result.status` | `completed` |
| `approval_status` | `auto_approved` |
| `pushed` | `true` only if `SDLC_PUSH=true` and push succeeded |
| `pull_request_url` | URL (if push + PR enabled and succeeded) or `null` |
| `branch` | `feature/AGENT-<issue-number>-<title-slug>` |

**To reject instead:** send `human_approved: false` → `result.status: "rejected"`, `result.approval_card.status: "rejected"`, no commit/PR.

**Step 2.3 — Verify on disk after approval:**

```powershell
git -C D:\src\enterprise-rag-pgvector-rbac log --oneline -3
git -C D:\src\enterprise-rag-pgvector-rbac show --stat HEAD
git -C D:\src\enterprise-rag-pgvector-rbac status --short
```

Expected: `schema.sql` modified and committed on the `feature/AGENT-<issue-number>-<title-slug>` branch (not directly on `main`).

### 11.5. Phase 3 Inspect Investigation and Remediation Artifacts
After either flow completes, examine these fields from the `/api/v1/incidents` response:

| Field / Location | Meaning |
|------------------|---------|
| `sdlc.status` | Truthful terminal/approval status (`completed`, `rolled_back`, `no_changes`, `failed`, `pending_approval`, `rejected`) |
| `sdlc.branch` | Feature branch created/checked out (`feature/AGENT-<issue-number>-<title-slug>`) |
| `sdlc.tests` | Configured test command (`SDLC_TEST_COMMAND`); modified test files are appended automatically |
| `sdlc.crew_trace` | Architect → Judge → Triager task outcomes, including violation count and first violation when audit gates fail |
| `sdlc.judge_verdict` | PASS/FAIL + rubric score + line references + findings |
| `sdlc.triage_summary` | pytest failure category / passing targets |
| `sdlc.approval_card` | risk tier, `status`, affected files, `patch_sha256`, truthful `reason` (rollback reasons start `Patch rolled back; no changes committed`) |
| `sdlc.hermes_skill` | Portable `SKILL.md` playbook name/path; `null` when rolled back or no verified patch |
| `sdlc.hermes_trajectory` | ShareGPT RL conversation for training (`repairs_used`, reward, judge score) |
| `sdlc.rolled_back` / `sdlc.interrupted` | Whether files were restored / HITL interrupted |
| `sdlc.pushed` / `sdlc.pull_request_url` | Actual push result and PR URL (both reflect real git/GitHub outcomes) |
| `sdlc.git_error` | Explanation when nothing was committed (e.g. `no_changes` or rollback) |
| `git log --oneline -3` | Commit `Implement #<issue-number>: <title>` (only on `completed`) |
| `git show --stat HEAD` | Only files whose patches actually applied |
| `.agent\skills\hermes-issue-*\SKILL.md` | Distilled remediation playbook (verified runs only) |

### 11.6. Phase 4 Negative and Edge Paths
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

### 11.7. Phase 5 Patch Safety and Rollback Cases
These cases verify the workflow never reports a clean `completed` run when a patch was skipped, dropped required scope, or rolled back. Run them by restarting on a clean branch or letting the workflow switch to a feature branch, and inspect both the JSON response and `git status`.

| # | Test case | Setup / Issue | Expected response and disk state |
|---|-----------|---------------|----------------------------------|
| 5a | Missing search block | Issue asks for a change where the LLM emits a stale/incorrect `search` snippet | `apply_patches` records `[<file>] Search block not found in file; patch not applied.`; repair receives targeted file excerpts and a corrected patch is attempted. If still failing: `sdlc.status: "rolled_back"`, `approval_card.status: "rejected"`, reason includes the violation, no commit, `hermes_skill: null` |
| 5b | No-op patch | Model returns `replace` identical to `search` | Rejected as `No-op patch: replace is identical to search; patch not applied.`; repair or `rolled_back`; never committed |
| 5c | Empty search block / broken Python | Empty `search` or replacement that makes the resulting `.py` invalid | Empty search rejected before apply; `.py` result is AST syntax-checked before write, so a `SyntaxError` result is not written. Violation routes to repair or rollback |
| 5d | Requirement coverage gap (missing test) | Issue says "add a unit test confirming ..." but patches only modify `app/main.py` | Audit fails with `Requirement coverage gap: issue explicitly requests tests but no test file is modified by the proposed patches.` Repair prompt includes the full issue description and previously touched files; if test patch is still missing → `rolled_back`, `approval_card.status: "rejected"`, no commit |
| 5e | Missing referenced source file | Issue references `app/main.py` but patches only touch an unrelated file | Audit fails `Requirement coverage gap: issue references app/main.py but none of those files is modified.` → repair or `rolled_back` |
| 5f | Stagnation / repeated failing digest | Repair returns the same patch digest again | `sdlc.status: "failed"` (stagnation circuit breaker); no commit, no Hermes skill |
| 5g | Rolled-back card truthfulness | Any of 5a–5f ending in rollback | `sdlc.rolled_back: true`, `sdlc.interrupted: false`, `approval_card.status: "rejected"`, `approval_card.reason` starts `Patch rolled back; no changes committed: ...`, `sdlc.git_error` set, files on disk restored |
| 5h | Nothing applied / no staged diff | Patch targets unchanged content or all patches skipped | `sdlc.status: "no_changes"`, `approval_card` present, `git_error` mentions no file changes, no commit |
| 5i | Push/PR disabled | `SDLC_PUSH=false` | `sdlc.pushed: false`, `pull_request_url: null`; uvicorn logs `SDLC push skipped for branch ... (SDLC_PUSH is not enabled).`; commit still exists locally on feature branch |
| 5j | Push/PR enabled | `SDLC_PUSH=true`, valid `GITHUB_TOKEN`, origin remote; `SDLC_DEFAULT_REPO` may be `owner/repo` or derived from `origin` | On success `pushed: true` and `pull_request_url` is a URL; logs `Pushed SDLC branch ...` and `Created GitHub PR ...`. Missing token or unresolvable repo slug logs a warning and returns `pull_request_url: null` |
| 5k | Dirty pre-existing working tree | Unrelated local edits exist before the run | Only files whose patches applied are staged and committed; pre-existing unrelated edits remain uncommitted (`git status --short` still lists them) |

**Quick negative smoke examples:**

```powershell
# 5b/5d style payload: issue asks for a unit test but only app/main.py would be changed
$bad = curl -s -X POST http://localhost:8001/api/v1/incidents `
  -H "Content-Type: application/json" `
  -H "X-User-Roles: [\"engineer\"]" `
  -d '{
    "type": "bug",
    "title": "Add cache header to /health",
    "description": "In app/main.py add Cache-Control: no-store to /health and add a unit test confirming it.",
    "severity": "P2",
    "service": "api-gateway",
    "source": "alert"
  }'
$bad | ConvertFrom-Json | Select-Object `
  @{N="sdlc_status";E={$_.sdlc.status}}, `
  @{N="rolled_back";E={$_.sdlc.rolled_back}}, `
  @{N="card_status";E={$_.sdlc.approval_card.status}}, `
  @{N="reason";E={$_.sdlc.approval_card.reason}}, `
  @{N="skill";E={$_.sdlc.hermes_skill}}

# Verify no commit was created and files were restored
git -C D:\src\enterprise-rag-pgvector-rbac status --short
git -C D:\src\enterprise-rag-pgvector-rbac log --oneline -1
```

### 11.8. Phase 6 End-to-End Checklist
- [ ] `/health` returns 200 on `:8001`
- [ ] Low-risk caching incident → `completed`, `auto_approved`, feature branch `feature/AGENT-1-...` created (not a direct commit on `main`)
- [ ] Both source and test patches applied; `tests/test_observability_and_health.py` was actually executed by the gate
- [ ] `/health` and `/healthz` return `Cache-Control: no-store, max-age=0` (plus `Pragma: no-cache`, `Expires: 0`)
- [ ] `SKILL.md` written under `.agent\skills\hermes-issue-1-...\`; `hermes_skill` non-null
- [ ] With `SDLC_PUSH=true`: branch on `origin`, `pushed: true`, and `pull_request_url` non-null when PR creation succeeds
- [ ] With `SDLC_PUSH=false`: `pushed: false`, `pull_request_url: null`, clear push-skipped log line
- [ ] High-risk incident → `pending_approval`, `pending_human_approval`, `interrupted: true`, no commit yet
- [ ] `POST /api/v1/sdlc/approve` with `human_approved: true` → `result.status: "completed"`, commit made on feature branch
- [ ] `POST /api/v1/sdlc/approve` with `human_approved: false` → `result.status: "rejected"`, no commit
- [ ] Missing-test / no-op / bad-search case → `rolled_back`, card `rejected` with violation in `reason`, no commit, `hermes_skill: null`
- [ ] Repeated failing patch digest → `failed` (stagnation), no commit
- [ ] Guest → `403`; no auth → `401`; bad payload → `422`; workflow timeout → `status: "timeout"`

### 11.9. Environment Knobs
Set before starting uvicorn on port 8001:

| Env var | Default | Effect |
|---------|---------|--------|
| `REQUIRE_GOOGLE_AUTH` | `false` | Enables dev `X-User-Roles` header auth |
| `SDLC_PUSH` | `false` | If `true`, runs `git push -u origin <feature-branch>` and calls GitHub to create a PR; skipped pushes are logged |
| `GITHUB_TOKEN` | unset | Required for GitHub PR creation; missing token logs a warning and returns `pull_request_url: null` |
| `SDLC_MAX_REPAIRS` | `1` | Max self-heal repair attempts |
| `SDLC_TEST_COMMAND` | from `.env` (or unset) | pytest command run by the Test-Triager; modified/added test files are appended automatically |
| `SDLC_TEST_TIMEOUT_SECONDS` | `30` | Per-pytest-run timeout (repo `.env` sets `150`) |
| `SDLC_WEBHOOK_TIMEOUT_SECONDS` | `420` | Overall incident-handling timeout (repo `.env` sets `300`) |
| `SDLC_DEFAULT_REPO` | `enterprise-rag-pgvector-rbac` | Repo sent in the event payload; for PR creation an `owner/repo` slug is required or derived from `git remote get-url origin` |
| `SDLC_CODING_MODEL` | required (no default) | LLM used for patch proposal/repair; must be set in `.env` |
| `LLM_CHAT_MODEL` / `EMBEDDING_MODEL` | required (no default) | Chat/embedding model names resolved from `.env` |
| `SDLC_STRICT_INPUT_GUARDRAIL` | `false` | If `true`, prompt-injection findings in issue text block the run instead of only fencing the text |
| `SDLC_RECURSION_LIMIT` | `25` | LangGraph recursion limit |

### 11.10. Automated Regression Reference
Targeted SDLC/guardrail suites backing the manual cases above:

```powershell
cd D:\src\enterprise-rag-pgvector-rbac
.venv\Scripts\python.exe -m pytest -q `
  tests/test_agent.py `
  tests/test_incident_intake_sdlc.py `
  tests/test_enterprise_rag_guardrails_2026_v2.py `
  tests/test_agentic_ai_2026_updates.py `
  tests/test_architectural_invariants.py
# Baseline: 73 passed
```

| Test | Manual cases covered |
|------|----------------------|
| `tests/test_agent.py::test_langgraph_workflow_execution` | Happy path, feature branch naming, routing tiers, commit, Hermes skill |
| `tests/test_agent.py::test_production_rollback_judge_healing_and_hitl` | Judge/repair/rollback and HITL pause |
| `tests/test_agent.py::test_hitl_rejection_resume_flow` | Human rejection returns `rejected`, no commit |
| `tests/test_agent.py::test_langgraph_workflow_parallel_verify` | Parallel Judge + pytest verification path |
| `tests/test_agent.py::test_apply_patches_search_replace_and_missing_block` | Exact search/replace, CRLF normalization, missing block skipped |
| `tests/test_agent.py::test_payload_patch_agent_fences_issues_and_hermes_blocks_poisoned_skills` | ASI01 issue fencing and ASI06 poisoned-skill filtering |
| `tests/test_agent.py::test_evaluate_patch`, `test_ast_verification`, `test_secret_scanning` | AST/secret/policy gates |
| `tests/test_incident_intake_sdlc.py` | `/api/v1/incidents` auth, validation, accepted response shape |
| `tests/test_enterprise_rag_guardrails_2026_v2.py` | Stagnation, repair, and guardrail behavior |
| `tests/test_agentic_ai_2026_updates.py` | Agentic/MCP guardrail updates |
| `tests/test_architectural_invariants.py` | Repo-wide architectural/security invariants |

## 12. Companion Repository Test Suites
The `web-ui-tester` is a companion tool in the `D:\src` workspace alongside `enterprise-rag-pgvector-rbac` and `quality-gate`. The table below summarizes the test commands and coverage from each companion repo so you can run the full workspace verification in one place.

| Repository | Test command | Coverage / Result | Relevant to web-ui-tester |
|------------|-------------|-------------------|---------------------------|
| `enterprise-rag-pgvector-rbac` | `python -m pytest -q` | **473 passed** — offline config in `tests/conftest.py`; retry backoff mocked in `tests/test_utilities.py`; `tests/test_architectural_invariants.py` pins six invariants (in-DB RBAC, empty-role short-circuit, structural subtyping, loop-scoped pools, strict Pydantic, zero AST execution) | SDLC workflow (`agent/workflow.py`) that `/api/v1/incidents` triggers; auth deps (`app/auth/dependencies.py`) used for the `X-User-Roles` header in Phase 1/2 |
| `quality-gate` | `python -m pytest tests/ -q` | **105 passed** — file executor `max_workers` capped to `len(file_meta)` in `quality_gate/pipeline.py` | Policy/guardrail contracts consumed by the RAG repo and its SDLC agents |
| `quality-gate` | `ruff check --select E,W,F,I,B,S quality_gate/ tests/` | exit 0 | Same ruff selector set used by web-ui-tester (`E,W,F,I,B,S`) |
| `quality-gate` | `quality-gate --prove` | Writes a passing `QualityProofAttestation` | Exit codes: `0` pass · `1` blocking findings · `2` config/policy error |

### 12.1. Full Workspace Verification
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

### 12.2. Cross-Repo Test Relationships
- `web-ui-tester` specs (`tests/specs/`) target the Enterprise RAG Streamlit UI on `:8501` (see Section 6.2, Option B) — so the RAG repo must be running and its own test suite green before live UI specs are executed.
- The `/api/v1/incidents` SDLC flow (Section 11) exercises `agent/workflow.py` in the RAG repo; `quality-gate` supplies the AST policy, secret scanning, and HITL approval contracts that guard that workflow.
- All three repos use the same ruff strict selector set (`E,W,F,I,B,S`) for lint consistency.