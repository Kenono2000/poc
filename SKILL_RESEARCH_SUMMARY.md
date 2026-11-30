# Skill Research Summary: All Projects in D:\src\

## Overview

This report presents a comprehensive skill research analysis across all 11 projects under `D:\src\`, using the SkillGuard system to discover, evaluate, and predict problems with agent skills.

**Current Working Directory**: D:\src\poc  
**Total Projects Scanned**: 11  
**Total Skills Discovered**: 148  
**Total Token Footprint**: 69,602 tokens  

---

## 🚨 Critical Issues

### 1. Token Bloat (Critical)
- **Issue**: Total skill footprint (69,602 tokens) exceeds budget (12,000 tokens)
- **Risk Score**: 100/100
- **Suggestion**: Archive unused skills or move large reference tables into `references/`

### 2. Name Collisions (Critical - 6 conflicts)
Skills defined in both global and project scopes, causing ambiguity:

| Skill Name | Conflict Type | Scopes | Message |
|------------|--------------|--------|---------|
| `skill-creator` | name_collision | global, project | "Skill 'skill-creator' is defined 2 times across scopes: global, project." |
| `tiered-subagent-routing` | name_collision | global, project | "Skill 'tiered-subagent-routing' is defined 2 times across scopes: global, project." |
| `trigger-to-gate-dod` | name_collision | global, project | "Skill 'trigger-to-gate-dod' is defined 2 times across scopes: global, project." |
| `ui-minimal-whitespace` | name_collision | global, project | "Skill 'ui-minimal-whitespace' is defined 2 times across scopes: global, project." |
| `viral-animation-prompting` | name_collision | global, project | "Skill 'viral-animation-prompting' is defined 2 times across scopes: global, project." |

**Suggestion**: Rename one skill or explicitly scope/disable the shadowed global skill.

---

## ⚠️ Warning Issues

### 3. Trigger Overlaps (19 conflicts)
Many skills have overlapping trigger descriptions between global and project scopes:

| Similarity | Skill Pairs |
|------------|-------------|
| 100% | `hermes-issue-1-harden-oauth-pkce-state`, `mermaid-diagram-optimizer` |
| 93% | `tiered-subagent-routing` |
| 91% | `markdown-minimal-whitespace` (global vs project), `minimal-markdown` (global vs project), `personal-research-assistant`, `prove-every-speedup`, `pull-request-generator`, `rag-evaluator`, `readme-auto-sync`, `regex-and-cron-utility`, `skill-creator`, `trigger-to-gate-dod`, `ui-minimal-whitespace`, `viral-animation-prompting` |
| 90% | `trigger-to-gate-dod` |
| 89% | `briefing-and-inbox-triage`, `code-reviewer`, `content-brief-and-calendar-generator`, `enforcing-resource-attribution`, `getting-started-with-muse-skills`, `code-reviewer` (global), `personal-research-assistant`, `prove-every-speedup` |
| 88% | `code-reviewer` (project), `content-brief-and-calendar-generator`, `fleet-planner`, `getting-started-with-muse-skills`, `pull-request-generator`, `rag-evaluator`, `readme-auto-sync`, `regex-and-cron-utility`, `skill-creator`, `tiered-subagent-routing`, `ui-minimal-whitespace`, `viral-animation-prompting` |
| 87% | `code-reviewer` (global), `fleet-planner` |
| 85% | `getting-started-with-muse-skills` |

**Suggestion**: Add 'Don't use for...' guardrails to disambiguate activation.

### 4. Rule Contradictions (6 conflicts)
Potentially opposing ALWAYS/NEVER rules detected between overlapping skills:

| Skill Pairs | Issue |
|-------------|-------|
| `markdown-minimal-whitespace` vs `minimal-markdown` (global) | Opposing ALWAYS/NEVER rules |
| `markdown-minimal-whitespace` vs `project:minimal-markdown` | Opposing ALWAYS/NEVER rules |
| `mermaid-diagram-optimizer` (global vs project) | Opposing ALWAYS/NEVER rules |
| `personal-research-assistant` (global vs project) | Opposing ALWAYS/NEVER rules |
| `prove-every-speedup` (global vs project) | Opposing ALWAYS/NEVER rules |
| `regex-and-cron-utility` (global vs project) | Opposing ALWAYS/NEVER rules |

**Suggestion**: Review ALWAYS/NEVER rules in both skills to ensure compatibility.

---

## 📋 Information Issues

### 5. Missing Negative Guardrails (42 occurrences)
Many skills lack "Don't use for..." boundaries, risking false-positive activation:

- **Global skills missing guardrails**: hermes-issue-1-harden-oauth-pkce-state, mermaid-diagram-optimizer
- **Project skills missing guardrails**: briefing-and-inbox-triage, code-reviewer, content-brief-and-calendar-generator, default-skill, enterprise-rag-skill, fastapi-async-architecture, fleet-planner, getting-started-with-muse-skills, hermes-issue-1-harden-oauth-pkce-state, markdown-minimal-whitespace, minimal-markdown, personal-research-assistant, prove-every-speedup, pull-request-generator, rag-evaluator, readme-auto-sync, regex-and-cron-utility, sdlc-self-healing-agent-workflow, skill-creator, test-automation-and-tdd, tiered-subagent-routing, trigger-to-gate-dod, ui-minimal-whitespace, viral-animation-prompting, zero-trust-rbac-coding

**Suggestion**: Add a negative boundary to prevent false-positive activation.

### 6. Brittle Paths (3 occurrences)
Hardcoded absolute paths found in skills that are machine-specific:

| Target | Hardcoded Paths | Risk Score |
|--------|-----------------|------------|
| `global:hindsight-coding-agent` | 1 path (e.g., `/Users/me/work/client-x`) | 55 |
| `project:default-skill` | 1 path (e.g., `C:\src\enterprise-rag-pgvector-rbac.`) | 55 |
| `project:markdown-minimal-whitespace` | 3 paths (e.g., `c:\src\abyssium-studio`) | 55 |
| `project:readme-auto-sync` | 3 paths (e.g., `c:\src\abyssium-studio`) | 55 |

**Suggestion**: Replace user/machine-specific paths with relative paths or env vars.

---

## 📊 Statistics Summary

| Metric | Value |
|--------|-------|
| Total Projects | 11 |
| Total Skills Discovered | 148 |
| Total Tokens | 69,602 |
| Critical Conflicts | 6 (name collisions) + 1 (token_bloat) |
| Warning Conflicts | 19 (trigger_overlap) + 6 (rule_contradiction) + 3 (brittle_path) |
| Info Issues | 42 (missing_guardrail) |
| Global Skills | 18 |
| Project Skills | 130 |

---

## 🎯 Recommendations

### Priority 1: Reduce Token Footprint
- Archive or remove ~57,602 tokens of unused/duplicate skills
- Target: Reduce from 69,602 to under 12,000 tokens

### Priority 2: Resolve Name Collisions
- For each of the 6 colliding skills, either:
  - Rename the project-scope version with a unique prefix
  - Explicitly disable the global version in the project scope
  - Or consolidate into a single well-scoped skill

### Priority 3: Add Negative Guardrails
- Add "Don't use for..." statements to all 148 skills
- Especially important for skills with high trigger overlap

### Priority 4: Fix Hardcoded Paths
- Replace all absolute paths with relative paths or environment variables
- Critical for machine-portable skill usage

### Priority 5: Resolve Trigger Overlaps
- Review the 19 trigger overlap pairs
- Add distinguishing trigger phrases or guardrails
- Particularly important for 100% similarity matches

### Priority 6: Review Rule Contradictions
- Resolve 6 pairs of opposing ALWAYS/NEVER rules
- Ensure skills can coexist without causing agent confusion

---

## Files Affected

The following projects under D:\src\ were scanned:
- `abyssium-studio`
- `dths-admin-flutter`
- `dths-discover-api-server`
- `dths-flutter`
- `dths-recommend`
- `enterprise-rag-pgvector-rbac`
- `poc` (current working directory)
- `quality-gate`
- `suntiq-infra`
- `suntiq-product`

---

*This research was generated using SkillGuard's scan and analyze capabilities, covering all agent skills discovered across all projects in D:\src/.*