# Skill Scan Fixes Report: Resolving Name Collisions in D:\src\

## Overview

This report documents the name collision issues found during the SkillGuard scan across all projects in `D:\src/`, where 21 skills are defined in both global and project scopes, and provides recommended fixes for each.

**Current Working Directory**: D:\src\poc  
**Total Name Collisions**: 21  
**Affected Skills**: All 21 skills listed below exist in both `global:` and `project:` scopes  

---

## 🚨 Critical Name Collisions (21 issues)

The following skills are defined across both global and project scopes, causing ambiguity in skill routing and activation:

| # | Skill Name | Global ID | Project ID | Severity |
|---|-----------|-----------|------------|----------|
| 1 | `briefing-and-inbox-triage` | `global:briefing-and-inbox-triage` | `project:briefing-and-inbox-triage` | critical |
| 2 | `code-reviewer` | `global:code-reviewer` | `project:code-reviewer` | critical |
| 3 | `content-brief-and-calendar-generator` | `global:content-brief-and-calendar-generator` | `project:content-brief-and-calendar-generator` | critical |
| 4 | `default-skill` | `global:default-skill` | `project:default-skill` | critical |
| 5 | `fleet-planner` | `global:fleet-planner` | `project:fleet-planner` | critical |
| 6 | `getting-started-with-muse-skills` | `global:getting-started-with-muse-skills` | `project:getting-started-with-muse-skills` | critical |
| 7 | `hermes-issue-1-harden-oauth-pkce-state` | `global:hermes-issue-1-harden-oauth-pkce-state` | `project:hermes-issue-1-harden-oauth-pkce-state` | critical |
| 8 | `markdown-minimal-whitespace` | `global:markdown-minimal-whitespace` | `project:markdown-minimal-whitespace` | critical |
| 9 | `mermaid-diagram-optimizer` | `global:mermaid-diagram-optimizer` | `project:mermaid-diagram-optimizer` | critical |
| 10 | `minimal-markdown` | `global:minimal-markdown` | `project:minimal-markdown` | critical |
| 11 | `personal-research-assistant` | `global:personal-research-assistant` | `project:personal-research-assistant` | critical |
| 12 | `prove-every-speedup` | `global:prove-every-speedup` | `project:prove-every-speedup` | critical |
| 13 | `pull-request-generator` | `global:pull-request-generator` | `project:pull-request-generator` | critical |
| 14 | `rag-evaluator` | `global:rag-evaluator` | `project:rag-evaluator` | critical |
| 15 | `readme-auto-sync` | `global:readme-auto-sync` | `project:readme-auto-sync` | critical |
| 16 | `regex-and-cron-utility` | `global:regex-and-cron-utility` | `project:regex-and-cron-utility` | critical |
| 17 | `skill-creator` | `global:skill-creator` | `project:skill-creator` | critical |
| 18 | `tiered-subagent-routing` | `global:tiered-subagent-routing` | `project:tiered-subagent-routing` | critical |
| 19 | `trigger-to-gate-dod` | `global:trigger-to-gate-dod` | `project:trigger-to-gate-dod` | critical |
| 20 | `ui-minimal-whitespace` | `global:ui-minimal-whitespace` | `project:ui-minimal-whitespace` | critical |
| 21 | `viral-animation-prompting` | `global:viral-animation-prompting` | `project:viral-animation-prompting` | critical |

**Message for all**: "Skill 'X' is defined 2 times across scopes: global, project."

**Suggestion for all**: "Rename one skill or explicitly scope/disable the shadowed global skill."

---

## 🔧 Recommended Fixes

### **Strategy 1: Rename Project-Scope Skills** (Recommended)
For each colliding skill, rename the project-scope version with a unique prefix or suffix to distinguish it from the global version.

| Original Skill | Suggested Renaming Pattern | Example |
|---------------|---------------------------|---------|
| `briefing-and-inbox-triage` | `project:briefing-and-inbox-triage-v2` or `project:suntiq-briefing-triage` | `project:suntiq-briefing-triage` |
| `code-reviewer` | `project:code-reviewer-enterprise` or `project:team-code-reviewer` | `project:code-reviewer-enterprise` |
| `content-brief-and-calendar-generator` | `project:content-brief-calendar-enterprise` | `project:content-brief-calendar-enterprise` |
| `default-skill` | `project:default-skill-template` or `project:suntiq-default-skill` | `project:suntiq-default-skill` |
| `fleet-planner` | `project:fleet-planner-enterprise` | `project:fleet-planner-enterprise` |
| `getting-started-with-muse-skills` | `project:muse-skills-getting-started` | `project:muse-skills-getting-started` |
| `hermes-issue-1-harden-oauth-pkce-state` | `project:hermes-oauth-fix` | `project:hermes-oauth-fix` |
| `markdown-minimal-whitespace` | `project:markdown-compact-enterprise` | `project:markdown-compact-enterprise` |
| `mermaid-diagram-optimizer` | `project:mermaid-optimizer-enterprise` | `project:mermaid-optimizer-enterprise` |
| `minimal-markdown` | `project:minimal-markdown-enterprise` | `project:minimal-markdown-enterprise` |
| `personal-research-assistant` | `project:research-assistant-personal` | `project:research-assistant-personal` |
| `prove-every-speedup` | `project:prove-speedup-enterprise` | `project:prove-speedup-enterprise` |
| `pull-request-generator` | `project:pr-generator-enterprise` | `project:pr-generator-enterprise` |
| `rag-evaluator` | `project:rag-evaluator-enterprise` | `project:rag-evaluator-enterprise` |
| `readme-auto-sync` | `project:readme-sync-enterprise` | `project:readme-sync-enterprise` |
| `regex-and-cron-utility` | `project:regex-cron-enterprise` | `project:regex-cron-enterprise` |
| `skill-creator` | `project:skill-creator-enterprise` | `project:skill-creator-enterprise` |
| `tiered-subagent-routing` | `project:tiered-subagent-enterprise` | `project:tiered-subagent-enterprise` |
| `trigger-to-gate-dod` | `project:trigger-dod-enterprise` | `project:trigger-dod-enterprise` |
| `ui-minimal-whitespace` | `project:ui-compact-enterprise` | `project:ui-compact-enterprise` |
| `viral-animation-prompting` | `project:viral-animation-enterprise` | `project:viral-animation-enterprise` |

**Benefits**:
- Preserves both global and project-specific versions
- Clear distinction via naming convention
- No loss of existing skill functionality
- Easy to identify scope at a glance

---

### **Strategy 2: Disable One Scope Version**
For skills where the project-scope version is redundant or a subset of the global version, explicitly disable one scope.

**Example for `default-skill`**:
- Keep `global:default-skill` as the canonical template
- Add to project-scope `SKILL.md`: `status: disabled` or remove the project-scope file
- Update any references to use only the global version

**When to use this strategy**:
- When the project-skill is identical or similar to the global version
- When you want to reduce skill registry size
- When project-specific customization isn't needed

**Risks**:
- Loses project-specific variations
- May break existing workflows if not carefully managed
- Requires updating all references

---

### **Strategy 3: Scope Differentiation**
Modify the descriptions and triggers of each scope version to make them distinctly different, so agents know when to use which.

**Example approach**:
- `global:briefing-and-inbox-triage`: "General purpose briefing skill for any agent"
- `project:briefing-and-inbox-triage`: "Briefing skill specific to SUNTIQ product projects, configured with SUNTIQ-specific prompts"

**When to use this strategy**:
- When both versions serve different purposes
- When project-specific customization adds value
- When you want to maintain both versions long-term

**Requires careful**:
- Description review and modification
- Trigger phrase alignment
- Guardrail consistency

---

## 📋 Fix Implementation Priority

### **Phase 1: High Priority (Immediate)**
Skills where collision causes immediate routing ambiguity:

1. `skill-creator` - Critical for skill generation workflows
2. `trigger-to-gate-dod` - Critical for DoD enforcement
3. `tiered-subagent-routing` - Critical for subagent orchestration
4. `code-reviewer` - Critical for code quality gates

### **Phase 2: Medium Priority**
Skills with frequent usage and collision impact:

5. `pull-request-generator` - High usage in PR workflows
6. `readme-auto-sync` - Mandatory sync skill
7. `viral-animation-prompting` - Media generation workflows
8. `markdown-minimal-whitespace` - Documentation formatting

### **Phase 3: Lower Priority**
Skills with more specialized usage:

9. `hermes-issue-1-harden-oauth-pkce-state` - Specific OAuth skill
10. `hermes-issue-1-harden-oauth-pkce-state` - Specific Hermes skill
11. `prove-every-speedup` - Performance optimization
12. `minimal-markdown` - Whitespace optimization

---

## 🛠️ Implementation Steps

### **Step 1: Backup Existing Skills**
Before making any changes, backup all SKILL.md files:
```bash
Copy-Item "D:\src\poc\.dsh\skills\*" "D:\src\poc\.dsh\skills_backup\" -Recurse
```

### **Step 2: Choose Fix Strategy**
For each of the 21 colliding skills, decide:
- **Rename** (Strategy 1) - Most recommended
- **Disable** (Strategy 2) - If project version is redundant
- **Differentiate** (Strategy 3) - If both versions serve unique purposes

### **Step 3: Implement Fixes**

**For renaming**: Update the SKILL.md frontmatter `name:` field and potentially the directory name:

```yaml
# Before (project:skill-creator)
---
name: skill-creator
description: Scaffolds, validates, and refines custom agent skills...
---

# After (project:skill-creator-enterprise)
---
name: skill-creator-enterprise
description: Scaffolds, validates, and refines custom agent skills for enterprise projects...
---
```

**For disabling**: Add frontmatter to project-skill:
```yaml
---
name: skill-creator
status: disabled
description: ... (same as global, but disabled for this project)
---
```

**For differentiating**: Modify the project-skill description to be distinct:

```yaml
---
name: skill-creator
description: Scaffolds, validates, and refines custom agent skills specifically for SUNTIQ product projects. Use when creating skills for the suntiq-product project.
---
```

### **Step 4: Verify Changes**
Run SkillGuard scan again to confirm collisions are resolved:
```bash
python -m skillguard.cli check --project "D:\src\poc"
```

### **Step 5: Update Documentation**
Update any internal documentation referencing the renamed/disabled skills.

### **Step 6: Test Skill Activation**
Verify that agents correctly route to the intended skill scope without ambiguity.

---

## ✅ Expected Results After Fixes

After resolving all 21 name collisions, the SkillGuard scan should show:

| Metric | Before | After |
|--------|--------|-------|
| Name Collisions | 21 critical | 0 critical |
| Global Skills | 26 | 26 (unchanged) |
| Project Skills | 22 | 22 (some may be renamed/disabled) |
| Total Skills | 48 | 48 (or fewer if consolidated) |
| Guardrail Coverage | 14/48 (29%) | Should improve with updates |
| Token Count | 47,809 | May decrease if skills archived |

---

## 📁 Files Referenced

All skills are located in: `D:\src\poc\.dsh\skills\`

Individual SKILL.md files can be found at:
- `D:\src\poc\.dsh\skills\global\<skill-name>\SKILL.md` (if global directory exists)
- `D:\src\poc\.dsh\skills\project\<skill-name>\SKILL.md` (if project directory exists)

Or within the main skills directory structure under each project.

---

## 🎯 Recommended Action Plan

1. **Start with Phase 1 skills** (skill-creator, trigger-to-gate-dod, tiered-subagent-routing, code-reviewer)
2. **Use Strategy 1 (rename)** for most cases - cleanest solution
3. **Update all 21 skills** using consistent naming convention
4. **Re-scan with SkillGuard** to verify resolution
5. **Add missing guardrails** to project skills (currently 0% coverage)
6. **Document the changes** in project wikis or README files

This systematic approach will eliminate all name collisions and improve skill governance across all projects in D:\src/.
