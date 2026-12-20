---
name: skillguard-audit
description: >-
  Audit agent SKILL.md files for conflicts, trigger overlap, and context bloat.
  Use when reviewing a skill library or preparing a CI check. Don't use for
  editing application source code.
triggers:
  - audit skill library
  - check SKILL.md conflicts
  - skillguard check
---
# SkillGuard Audit

Use this built-in skill to review the skill registry before changing or shipping
skills.

ALWAYS run `skillguard check --project .` before adding or changing a skill.
NEVER overwrite global skills without a backup.
REQUIRED: keep each description explicit about when not to use the skill.

Review conflicts, trigger overlap, and context bloat in the report. Prefer
relative paths and document fallbacks for external dependencies.
