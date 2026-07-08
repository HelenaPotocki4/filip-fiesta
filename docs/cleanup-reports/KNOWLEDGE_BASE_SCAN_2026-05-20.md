# Knowledge Base Scan — 2026-05-20

**Issue**: [SCAN] New knowledge  
**Date**: 2026-05-20  
**Performed by**: Researcher Agent (automated scan)

---

## Summary

Scanned `.github/docs/new-knowledge/` for articles missing from `INDEX.md`.

**Result**: 5 unindexed articles found and integrated.

| Metric | Before | After |
|--------|--------|-------|
| Total articles | 115 | 120 |
| 🎯 Patterns | 49 | 52 |
| ⭐ Best Practices | 49 | 51 |

---

## Articles Integrated

### 1. AL_CONFIRM_MANAGEMENT_PATTERN.md
- **Moved to**: `al/AL_CONFIRM_MANAGEMENT_PATTERN.md`
- **Category**: 🎯 Pattern
- **Title**: AL Language: Confirm Management — Safe Confirmation Pattern
- **Tags**: AL Language, Business Central, Confirm, ConfirmManagement, Testing, Non-Interactive, Labels, Transaction Safety
- **Summary**: Use `Codeunit "Confirm Management".GetResponseOrDefault()` instead of bare `Confirm()` to avoid blocking dialogs in automated AL tests.

### 2. AL_PAGE_GROUP_EDITABLE_PATTERN.md
- **Moved to**: `al/AL_PAGE_GROUP_EDITABLE_PATTERN.md`
- **Category**: 🎯 Pattern
- **Title**: AL Language: Page Group-Level Editable Pattern
- **Tags**: AL Language, Business Central, Page Objects, Editable, Group, Field Override, Posted Records, UI Patterns
- **Summary**: Set `Editable = false` at the GROUP level to propagate to all fields; use field-level overrides only for exceptions. Applies to the common posted-record read-only pattern.

### 3. AL_TABLERELATION_VALIDATION_PATTERN.md
- **Moved to**: `al/AL_TABLERELATION_VALIDATION_PATTERN.md`
- **Category**: 🎯 Pattern
- **Title**: AL Language: TableRelation as Sole Field Validation
- **Tags**: AL Language, Business Central, TableRelation, OnValidate, Field Validation, G/L Account, Clean Code, Anti-Pattern
- **Summary**: A `TableRelation` with `where(...)` filter is sufficient to restrict field values; adding `OnValidate` for the same check is redundant and should be removed.

### 4. SESSION_SUMMARY_DRIFT_GUARDRAIL.md
- **Location**: root (no move needed)
- **Category**: ⭐ Best Practice
- **Title**: Guardrail: Session Summary ≠ Current State
- **Tags**: AI Agent Behaviour, Anti-Hallucination, Session Summary, Context Compaction, Verification, State Drift
- **Summary**: Session summaries describe past state, not current state. Agents must run a fresh tool call to verify any current-state claim. Never assert file, git, or PR state from summary data alone.

### 5. al/AL_ALCOPS_COMPILATION_RULES.md
- **Location**: `al/AL_ALCOPS_COMPILATION_RULES.md` (already in correct folder)
- **Category**: ⭐ Best Practice
- **Title**: AL Language: ALCops Compilation Rules for Test Apps
- **Tags**: AL Language, Business Central, ALCops, Compilation, Test App, Ruleset, Analyzers, AA0021, AA0005, LC0019, LC0020
- **Summary**: Six rules for using ALCops with test apps: dedicated ruleset, broad regex filter, correct analyzer path, var block ordering (AA0021), single-statement if blocks (AA0005), and no redundant field-level properties (LC0019/LC0020).

---

## File Moves Performed

| From | To |
|------|----|
| `AL_CONFIRM_MANAGEMENT_PATTERN.md` | `al/AL_CONFIRM_MANAGEMENT_PATTERN.md` |
| `AL_PAGE_GROUP_EDITABLE_PATTERN.md` | `al/AL_PAGE_GROUP_EDITABLE_PATTERN.md` |
| `AL_TABLERELATION_VALIDATION_PATTERN.md` | `al/AL_TABLERELATION_VALIDATION_PATTERN.md` |

---

## Knowledge Base Health

- **Template compliance**: All 5 articles contain sufficient structure (problem, solution, examples)
- **INDEX.md accuracy**: Now 100% synchronized (120/120 articles indexed)
- **No orphaned articles**: All .md files in new-knowledge/ are either indexed or are special files (README.md, INDEX.md, _KNOWLEDGE_TEMPLATE.md)
- **No duplicate entries**: Verified no duplicates exist

---

## Next Steps

No further action needed. Knowledge base is fully synchronized.
