# Knowledge Audit: Cyclical Review Schedule

**Doc Type**: Knowledge

**Type**: Best Practice / Meta-Process
**Tags**: Knowledge Management, Maintenance, Audit, Copilot Instructions, Session Log
**Date Added**: 2026-04-30

______________________________________________________________________

## Problem

Knowledge bases and instruction files become stale. Old entries describe completed work, removed patterns, or superseded approaches. Without a scheduled review, noise accumulates and degrades the quality of AI assistance.

## Solution: Cyclical Review Triggers

Run a knowledge optimization audit when **either** trigger fires:

| Trigger         | Condition         |
| --------------- | ----------------- |
| **Usage-based** | Every 10 sessions |
| **Time-based**  | Once per month    |

Whichever comes first triggers the audit.

## Audit Phases

### Phase 1: Fix Serena Memories

1. Run `mcp__{{serena-key}}__list_memories` (or equivalent memory-list tool for your AI assistant) — review all entries
1. **Remove** a memory if: the bug it describes is fixed, the file it references no longer exists, or it duplicates another memory
1. **Add** a memory if: a new critical bug was found in recent code review, or a new critical pattern was confirmed in production

### Phase 2: Clean Up `MANDATORY_READ_BEFORE_STARTING.md`

1. Read the file (≤80 line hard limit enforced)
1. **Remove** a section if: it references a tool/command no longer used, a TM number that was deleted, or content that duplicates Section 5 CRITICAL PATTERNS
1. **Add** only when removing something first; stay under 80 lines

### Phase 3: Create New Knowledge Articles

1. Review `SESSION_LOG.md` recent entries for patterns/bugs noted but not yet formalized
1. For each: create article in `docs/articles/` using `_KNOWLEDGE_TEMPLATE.md`
1. Run integration: `@workspace Integrate knowledge files from docs/articles/`

### Phase 4: Clean Up `INDEX.md`

1. Search for articles tagged SUPERSEDED: `grep -r "SUPERSEDED" docs/articles/`
1. Remove INDEX.md rows for articles where: the source file no longer exists, the article was explicitly replaced, or the feature was removed from the codebase
1. Verify file links: `Get-ChildItem docs/articles/ -Recurse -Name` — cross-check against INDEX.md rows
1. Update stats block (count each category, update Total)

## How to Track Sessions

Count session entries in `SESSION_LOG.md` since the last audit date:

```powershell
Select-String "^## Session" SESSION_LOG.md | Measure-Object | Select-Object -ExpandProperty Count
```

If count ≥ 10 since last audit date → trigger audit.

## How to Trigger the Audit

Use the initialization prompt:

> "Analyze initialization instructions and verify if optimization is needed. Include the initialization folder in this process. Perform a deep analysis of collected knowledge to determine what needs to be removed or added."

Then follow Phases 1–4 in order.

## Reference

- Audit first formalized: **2026-04-30**
- Phases documented in `SESSION_LOG.md` (April 30, 2026 session)
- Guardrail rule added to `MANDATORY_READ_BEFORE_STARTING.md`: mandatory first-response line
