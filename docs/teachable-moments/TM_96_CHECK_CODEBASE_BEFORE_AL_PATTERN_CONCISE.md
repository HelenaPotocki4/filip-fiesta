# TM #96: Check the Existing Codebase Before Implementing Any AL Pattern (June 2026)

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, AL Language, Business Central, Pattern Implementation, Codebase Search, Anti-Pattern, Serena
**Date Added**: 2026-06-28

## What Happened

User reported: new gift card produced blank `No.` field. Two wrong implementations before the
correct fix was applied — `InsertAllowed = false` (wrong mechanism), then `OnNewRecord` on
the page (wrong hook). User had to point the agent to the existing document header table.
One Serena search would have found the correct pattern (`OnInsert` in the TABLE, with guard,
`"No. Series"` field, `TestManual()`) immediately.

## Root Cause

Agent reached for BC training-data knowledge of No. Series instead of checking how THIS
project implements it. Training-data knowledge of BC conventions is not a substitute for
reading the actual project code.

## Rule

**Before implementing any AL pattern — No. Series, posting, permission checks, field
validation — use Serena to search the codebase first:**

```
search_for_pattern("<pattern keyword>")
find_symbol("<object that likely implements this>")
```

If the project already implements it, that implementation is canonical.

## Fix

Companion rule: `.claude/rules/check_codebase_before_al_pattern.md`

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_96_CHECK_CODEBASE_BEFORE_AL_PATTERN.md`
- 🔗 Rule: `.claude/rules/check_codebase_before_al_pattern.md`
