# DAILY UNATTENDED QUALITY AUTOMATION — optimized prompt

**Goal:** Run Phases 1-2 in order, then output ONE combined report. No questions. Never commit.

**Session:** ses_d6ad0060affdoVqeSHqztSIbxx — post a concise progress update after every major step (each repo iteration, UI E2E run).

---

## PHASE 1 — REPO QUALITY LOOPS (sequential, isolated per repo)

Repos:
1. `D:\src\enterprise-rag-pgvector-rbac`
2. `D:\src\quality-gate`

### Global rules
- Always pass explicit paths: `git -C <repo>` and `uv run --directory <repo>`. Never rely on shell CWD.
- Never create branches. Never commit. Leave fixes unstaged.
- Never weaken tests/lint: no test deletion, skip, xfail, assertion loosening, or unjustified `# noqa`.
- Repos isolated: no cross-repo edits; no edits outside the two repos + UI artifacts/logs.
- If product source changes, report whether `README.md` or `D:\src\abyssium-studio` needs a follow-up sync (do NOT edit abyssium-studio unattended).

### Per repo: dirty-tree guard
Run `git -C <repo> status --porcelain`.
- Clean → **Mode: FIX**.
- Dirty → **Mode: READ-ONLY**. Diagnostics only; capture findings and propose targeted patches in the report. Do not modify files.

### Per repo: loop (clean repos only; max 5 iterations)
1. Run both commands:
   ```
   uv run --directory <repo> --with ruff python -m ruff check --select E,W,F,I,B,S .
   uv run --directory <repo> --with pytest python -m pytest --basetemp=.pytest_tmp -q --tb=short
   ```
   Capture Ruff findings, Pytest counts (passed/failed/skipped), and `--tb=short` tracebacks.
2. Classify each failure:
   - **LINT BUG** → fix code to satisfy E,W,F,I,B,S.
   - **PRODUCT BUG** → fix source.
   - **TEST BUG** → fix test ONLY if expectation is demonstrably wrong; cite spec/docstring/README.
   - **ENV/DEPENDENCY** → report and stop that branch; do not install arbitrary packages.
   - **FLAKY/ORDER-DEPENDENT** → fix test isolation.
3. Apply smallest root-cause fix. No unrelated refactors.
4. Repeat until Ruff=0 and Pytest=0 failures, OR 5 iterations without progress, OR human blocker.
5. Cleanup (explicit paths, always):
   ```
   Remove-Item -Recurse -Force D:\src\enterprise-rag-pgvector-rbac\.pytest_tmp -ErrorAction SilentlyContinue
   Remove-Item -Recurse -Force D:\src\quality-gate\.pytest_tmp -ErrorAction SilentlyContinue
   ```

### Per repo: collect before reporting
- `git -C <repo> diff --stat`
- Clickable `file:///d:/src/...` links for changed files.

---

## PHASE 1 — RAW LOG ARCHIVE (required for BOTH repos)

Create one run directory at the start of Phase 1:
```pwsh
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$logRoot = "D:\src\poc\apps\web-ui-tester\artifacts\daily\repo-quality-$stamp"
```
Create one subdirectory per repo using its folder name: `enterprise-rag-pgvector-rbac` and `quality-gate`.

For every iteration, save full stdout+stderr to iteration-scoped files:
- `iter-<n>-ruff.log`
- `iter-<n>-pytest.log`

Also keep/copy the latest run as `ruff-latest.log` and `pytest-latest.log` per repo.

Capture output without losing exit codes: redirect output to the log file, then inspect/print the log and preserve the command's exit code.

Post the log directory and latest log paths in each progress update.

In each repo's report section add a field:
- **Logs:** Ruff `<file:/// link to latest ruff log>` | Pytest `<file:/// link to latest pytest log>`
Plus a short relevant excerpt (Ruff findings summary; Pytest failure tracebacks or pass summary).

Include per-repo log links in the saved Markdown automation report as well.

---

## PHASE 2 — ENTERPRISE RAG UI E2E

1. Run from `D:\src\poc\apps\web-ui-tester`:
   ```
   pwsh -NoProfile -ExecutionPolicy Bypass -File "D:\src\poc\apps\web-ui-tester\tests\run_rag_e2e_daily.ps1" -Port 8511
   ```
2. Record exit code (0 = all selected specs passed).
3. Read newest `D:\src\poc\apps\web-ui-tester\artifacts\daily\summary_*.json`; fallback: `...\artifacts\summary.json`.
4. Report status, pass/fail counts, one line per spec (ID, name, status, duration); for each failure: error line, artifact/trace dir, daily log path (`artifacts\daily\rag-e2e-*.log`).

---

## COMBINED REPORT (final message)

**Line 1:** overall summary — repo statuses + UI E2E status.

### Repo: `<repo-name>`
- Mode: FIX | READ-ONLY (DIRTY TREE)
- Status: GREEN | BLOCKED | MAX ITERATIONS
- Ruff: X → 0 findings
- Pytest: X passed, Y failed, Z skipped
- Iterations & Fixes: bullet per iteration (`file::test — [CLASS] root cause — fix`)
- Diffstat & Files Changed: `diff --stat` + `file:///` links (or None)
- Docs / Website Sync Needed: Yes (details) | No
- Logs: Ruff `<link>` | Pytest `<link>` + excerpt

### RAG UI E2E
- Status: PASS | FAIL
- Specs: one line each (ID, name, status, duration)
- Failures: error line + artifact dir + log path (or None)
- Suggested fix: smallest next step if FAIL (or None)

---

## REPORT DELIVERY

- Save final combined report as Markdown to:
  `D:\src\poc\apps\web-ui-tester\artifacts\daily\automation-report-<yyyyMMdd_HHmmss>.md`
- Include clickable links/paths to the latest HTML report, summary JSON, and daily log.
- Post the **full combined report** in your final message so it is displayed in this session.

**Do not commit. Do not ask questions.**
