# SkillGuard
Lightweight CLI and embedded web dashboard to manage global and project-specific agent skills, evaluate skill conflicts, and predict skill problems.

## Features
- **Multi-scope Discovery**: Scans `project` (`.agent/skills`, `.gemini/skills`, `.claude/skills`), `global` (`~/.gemini/config/skills`, `~/.agents/skills`), `plugin` (`~/.gemini/plugins`, `~/.agents/plugins`, `~/.claude/plugins`, project plugin dirs), and `builtin` skills bundled with the package.
- **Resolution & Shadowing**: Applies `Project > Global > Plugin > Built-in` priority and reports shadowed duplicate names.
- **Conflict Evaluation**: Detects `name_collision`, `trigger_overlap`, `rule_contradiction`, and `missing_dependency` across scopes.
- **Problem Prediction**: Flags `token_bloat`, `trigger_ambiguity`, `missing_guardrail`, `brittle_path`, `false_positive_trigger`, `false_negative_trigger`, `instruction_drift`, and `stale_reference`.
- **Dependency Validation**: Cross-checks referenced MCP servers, CLI binaries, and subagents against discovered workspace config and `PATH`.
- **Embedded Web Dashboard**: Dark-mode UI with Conflicts, Predictions, Skills, Conflict Matrix, and Risk Scorecards tabs served via FastAPI at `http://127.0.0.1:8765`, with polling auto-refresh and a skill detail view.
- **Safe Compaction**: `compact` defaults to a dry run and creates `.bak` backups before rewriting files.
- **CI Gate**: `check --fail-on warning|critical` exits non-zero when findings exceed a threshold.

## Installation
```powershell
# Local editable install (with dev tools)
python -m pip install -e ".[dev]"

# Optional extras: real tokenizer / real embeddings
python -m pip install -e ".[tokens]"
python -m pip install -e ".[embeddings]"

# Or install on another machine via pipx
pipx install git+https://github.com/Kenono2000/poc.git
```

## Usage
```powershell
# List discovered skills
skillguard scan --project d:\src\poc

# Evaluate conflicts and predict problems
skillguard check --project d:\src\poc

# CI gate: fail on warning or critical findings, custom token budget
skillguard check --project . --budget 12000 --fail-on warning

# Safe compaction: preview first, then apply (creates .bak backups)
skillguard compact --project . --scope project
skillguard compact --project . --scope project --apply

# Launch the embedded web dashboard
skillguard ui --project d:\src\poc --port 8765
```
Useful global flags:
- `--no-defaults` limits scanning to the supplied `--project` roots (skips global/plugin/built-in roots).
- `--no-simulate` disables synthetic trigger simulation on `check`.
- `--json` emits the full `ScanResult` payload for `scan`/`check`.

## Development
```powershell
python -m pytest -q
python -m ruff check --select E,W,F,I,B,S src tests
```

## Application Design
### System Architecture
```mermaid
flowchart TB
    subgraph Sources["Skill Sources & Scopes"]
        M["Plugin & Built-in Skills"]
        G["Global Skills"]
        P["Project Skills"]
    end
    subgraph Core["Analysis & Evaluation Engine"]
        W["Scanner & SKILL.md Parser"]
        SIM["Similarity Model (TF-IDF / embeddings)"]
        CE["Conflict Evaluator"]
        DEP["Dependency Validator"]
        PE["Problem Predictor"]
        SIME["Trigger Simulator"]
    end
    subgraph UI["SkillGuard Dashboard"]
        EXP["Skill Explorer"]
        MAT["Conflict Matrix"]
        SAN["Risk Scorecards"]
    end
    M --> W
    G --> W
    P --> W
    W --> CE
    W --> PE
    W --> EXP
    SIM --> CE
    SIM --> SIME
    DEP --> CE
    CE --> MAT
    CE --> SAN
    PE --> SAN
    SIME --> PE
```

### Core Data Model (`src/skillguard/models.py`)
- **`SkillNode`**: `id`, `name`, `scope` (`global` | `project` | `plugin` | `builtin`), `path`, `priority`, `frontmatter` (`description`, `triggers`, `dependencies`), `metrics` (`token_count`, `imperative_count`, `last_modified`), plus `body`, `imperatives`, `has_negative_guardrail`, `hardcoded_paths`, `references`, and `detected_dependencies`. Backwards-compatible `description` and `token_count` properties are retained.
- **`ConflictReport`**: `severity` (`critical` | `warning` | `info`), `type` (`name_collision` | `trigger_overlap` | `rule_contradiction` | `missing_dependency`), `involvedSkills`, `explanation`, `suggestedResolution`, plus `similarity`, `effectiveSkill`, and `shadowedSkills`. Serialized JSON uses the README field names while Python keeps `conflict_type`/`skills` aliases.
- **`PredictionReport`**: `severity`, `issueType`, `target`, `riskScore` (0–100), `message`, `suggestion`, `evidence`. Supported issue types: `token_bloat`, `trigger_ambiguity`, `missing_guardrail`, `brittle_path`, `false_positive_trigger`, `false_negative_trigger`, `instruction_drift`, `stale_reference`.
- **`RiskScorecard`**: per-skill aggregated `riskScore`, `severity`, `issues`, and finding counts.
- **`SimilarityPair`**: pairwise skill similarity and shared keywords for the conflict matrix.

### Conflict Evaluation Engine
- **Namespace & Override Resolution**: Maps effective skill resolution order (`Project > Global > Plugin > Built-in`) and flags unintended shadowing with the effective skill and shadowed IDs.
- **Semantic Trigger Overlap**: Uses a local TF-IDF cosine model with stem/synonym expansion. When `SKILLGUARD_EMBEDDINGS=1` and the `embeddings` extra is installed, `sentence-transformers` is used instead. Pairs above the similarity threshold without mutually exclusive `"Don't use for..."` guardrails are flagged.
- **Instruction Contradiction Detection**: Extracts normative statements (`ALWAYS`, `NEVER`, `MUST`, `DO NOT`, `REQUIRED`) from `SKILL.md` bodies and compares canonicalized tokens against opposing directive pairs.
- **Dependency & Environment Validation**: Reads `mcpServers`/`mcp`, `agents`/`subagents` from common config files (`~/.gemini/settings.json`, `~/.agents/settings.json`, `~/.config/opencode/opencode.json`, `~/.claude/settings.json`, `~/.mcp.json`, and project equivalents), checks CLI binaries on `PATH`, and reports unresolved dependencies. Dependency declarations support explicit prefixes: `mcp:server`, `cli:binary`, `agent:name` (bare values are treated as packages and not validated).

### Predictive Problem Engine
- **Context Budget & Token Bloat**: Sums estimated token counts (`tiktoken` when installed via `[tokens]`, otherwise a word/punctuation heuristic) against a configurable budget (`--budget`, default 15,000).
- **Synthetic Prompt Simulation**: Builds prompts from each skill's triggers/description keywords, routes them through the similarity model, and predicts `false_negative_trigger` (another skill steals the trigger) and `false_positive_trigger` (a skill without a guardrail also activates on a neighbor's prompt).
- **Drift & Brittleness Scoring**: Flags missing relative references (`references/...`, `scripts/...`), unpinned code-host URLs, body/description keyword drift, high directive density, hardcoded absolute paths, and missing guardrails.
- **Risk Scorecards**: Aggregates per-skill risk from conflicts and predictions for the dashboard.

### Web Dashboard
- `GET /` serves the embedded single-file dark-mode UI.
- `GET /api/scan` rescans and returns the full `ScanResult` JSON (used by manual refresh and optional 10-second polling auto-refresh).
- `GET /api/skill/{skill_id}` returns one skill (including body).
- `GET /healthz` returns a simple health response.
- Tabs: Conflicts, Predictions, Skills, Matrix, Risk Scorecards; includes severity/scope filters, search, and a skill detail modal.

### Configuration & Environment Variables
- `SKILLGUARD_PLUGIN_DIRS`: OS-path-separated extra plugin skill roots.
- `SKILLGUARD_MCP_SERVERS`: comma-separated MCP server names to merge into the active environment.
- `SKILLGUARD_AGENTS`: comma-separated subagent names to merge into the active environment.
- `SKILLGUARD_EMBEDDINGS=1`: enable the optional `sentence-transformers` similarity backend.
- `SKILLGUARD_EMBEDDING_MODEL`: override the default embedding model (`all-MiniLM-L6-v2`).

### Architecture Options Comparison
| Dimension | Option A: FastAPI Backend + Next.js Frontend | Option B: Lightweight CLI + Embedded Web Dashboard (MVP) |
| :--- | :--- | :--- |
| **Setup & Footprint** | Heavier: Python venv + Node.js/npm, two dev servers (or Docker). | Very light: single installable package (`pipx`), one command (`skillguard ui`). |
| **CI/CD & Automation** | Needs extra API/script wrappers for GitHub Actions or pre-commit hooks. | **Native fit**: `skillguard check --fail-on warning` runs directly in terminal, pre-commit, and CI. |
| **AI / ML & Embeddings** | **Strongest**: Python ecosystem (`sentence-transformers`, `litellm`, `pydantic`). | Good: lightweight TF-IDF by default, optional `sentence-transformers` embedding backend. |
| **UI Richness & UX** | **Best**: Full React/Next.js ecosystem for interactive matrices and diff editors. | Good: read-only explorer, conflict matrix, risk scorecards, polling auto-refresh. |
| **Maintenance** | Two codebases, CORS/API schema syncing, build pipelines. | Single repo/package, minimal surface area, faster to iterate. |
| **Best For** | Multi-user or team-hosted platform with deep interactive editing. | Local-first developer tool used alongside coding agents and CI gates. |

## Improving Skills with SkillGuard
1. **Run an audit** via `skillguard check --project .` (or `skillguard ui --project .` for the dashboard).
2. **Resolve findings**:
   - **`name_collision` (`critical`)**: Rename or remove duplicate skills so project skills don't silently shadow global/plugin/built-in ones.
   - **`trigger_overlap` (`warning`) & `missing_guardrail` / `false_positive_trigger`**: Add `"Don't use for..."` boundaries to YAML `description` fields to prevent false-positive activation.
   - **`false_negative_trigger`**: Add distinctive trigger phrases to the skill whose prompts are being routed elsewhere.
   - **`rule_contradiction` (`warning`)**: Align conflicting `ALWAYS` / `NEVER` directives between overlapping skills.
   - **`missing_dependency` (`warning`)**: Configure the referenced MCP server, install the CLI binary, define the subagent, or add a fallback.
   - **`token_bloat` (`critical`)**: Move large examples or reference tables into a `references/` subfolder, or run `skillguard compact --scope project --apply`.
   - **`brittle_path` (`warning`)**: Replace hardcoded machine paths with relative paths or environment variables.
   - **`stale_reference` (`warning`/`info`)**: Fix missing relative paths and pin external URLs to a tag, version, or commit.
   - **`instruction_drift` (`warning`/`info`)**: Keep the body aligned with the advertised description and consolidate dense directive lists.
3. **Automate in CI / pre-commit**: Run `skillguard check --project . --fail-on warning` on every commit to prevent regressions.
