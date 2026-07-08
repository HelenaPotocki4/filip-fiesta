# TM #96: Check the Existing Codebase Before Implementing Any AL Pattern

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, AL Language, Business Central, Pattern Implementation, Codebase Search, Anti-Pattern, Serena
**Date Added**: 2026-06-28

______________________________________________________________________

## What Happened

A user reported: a new gift card created from the card page produced a blank `No.` field —
no No. Series was assigned.

Three wrong implementations were produced before the correct fix was applied:

**Incident 1 — Wrong mechanism (`InsertAllowed = false`):**\
The agent added `InsertAllowed = false` and `DeleteAllowed = false` to the GC card page.\
User challenge: "wait, so your idea is to forbid insert and delete? WHY?"\
Root cause: intent was misread — user wanted a working No. Series, not a locked page.

**Incident 2 — Wrong hook (`OnNewRecord` on the page):**\
The agent implemented No. Series assignment in `OnNewRecord` on the page.\
User challenge: "so you put OnNewRecord No Series? Are you serious? Is there no other pattern
that you could check? There is like a Retail Header document that you could analyze and see
how it is implemented."\
Root cause: used training-data knowledge of BC platform without checking how THIS project
implements No. Series. `OnNewRecord` fires only in the UI — it silently skips all programmatic
inserts (e.g. batch posting codeunits). Also missing: `"No. Series"` field tracking and
`TestManual()` for manual entry.

**Additional AL syntax error:** A trigger was placed between `fields { }` and `keys { }` blocks
— AL0104 syntax error. Triggers must come AFTER `keys { }`.

**Correct fix (found by reading the project's existing document header table):**

- `OnInsert` trigger in the TABLE (not `OnNewRecord` on the page)
- Guard: `if "No." = '' then` — leaves programmatic paths that pre-set `"No."` unaffected
- Field `"No. Series"` on the record
- `OnValidate` on `"No."` calling `TestManual()` for manual override support

______________________________________________________________________

## Root Cause

The task assessment rule was skipped. Before implementing any AL pattern with a likely
existing example in the codebase, the rule requires searching the codebase first. The agent
reached for BC training-data knowledge instead.

One Serena search would have found the correct pattern immediately:

```text
search_for_pattern("OnInsert")
-- finds the existing document header table → correct pattern visible in seconds
```

The project's existing implementation already used the right hook, guard, field, and
`TestManual()` call. Training-data knowledge of BC conventions is not a substitute for
reading the actual project code.

______________________________________________________________________

## Rule

**Before implementing any AL pattern — No. Series, posting, ledger entries, permission checks,
field validation — search the codebase for an existing implementation first.**

BC platform training knowledge is not a substitute. The project may use a different hook,
codeunit, or field layout than the "standard" BC approach. The only way to know is to read
the code.

Mandatory pre-implementation check (using Serena):

```text
search_for_pattern("<pattern keyword>")
find_symbol("<object that likely implements this>")
```

Companion rule: `.claude/rules/check_codebase_before_al_pattern.md`

______________________________________________________________________

## Solution — Corrected Workflow

```text
Task: "implement No. Series for X"
→ search_for_pattern("NoSeriesManagement")      ← find existing usage
→ find_symbol("RetailHeader")                   ← read an existing document header
→ identify: hook (OnInsert), guard, field, TestManual()
→ replicate the pattern exactly
```

This applies to any AL pattern: posting, permission checks, field validation, status flows,
ledger entry creation. If the project already implements it somewhere, that implementation
is canonical — not training-data knowledge.

______________________________________________________________________

## Why Training-Data Knowledge Is Insufficient

BC has evolved significantly across versions. A project may:

- Use a codeunit wrapper instead of direct `NoSeriesManagement` calls
- Have a project-specific `OnInsert` guard pattern that differs from base app
- Add extra fields (`"No. Series"`, `"Posting No. Series"`) with project-specific validation
- Override standard BC behavior through event subscribers not visible in training data

The only reliable source of truth is the project's own code. Serena's `search_for_pattern`
and `find_symbol` tools are the correct first step — not recalling BC platform defaults.

______________________________________________________________________

## Source

2026-06-28 — observed during an AL implementation task in a BC project. Two wrong
implementations before the user directed the agent to check an existing document table.
One Serena search would have resolved it in seconds. Ported to this template repo as TM #96
because the rule applies universally to any AL project using Serena.
