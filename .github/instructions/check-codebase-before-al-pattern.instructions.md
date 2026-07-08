---
applyTo: "**"
---

# Check Codebase Before AL Pattern Rule

## Rule

**Before implementing any AL pattern — No. Series, posting, ledger entries, permission checks,
field validation, status flows — search the codebase for an existing implementation first.**

BC platform training knowledge is not a substitute. The project may use a different hook,
codeunit, or field layout than the "standard" BC approach.

## Mandatory pre-implementation check

Use Serena (or the project's symbol search tool):

```
search_for_pattern("<pattern keyword>")
find_symbol("<object that likely implements this>")
```

Examples:
- Implementing No. Series → search for `NoSeriesManagement` + read an existing document header table
- Adding ledger entries → find the G/L Entry object + read how the project posts them
- Permission check → search for `TestField(Status` + read an existing posting codeunit

## Why this matters

The project may:
- Use a codeunit wrapper instead of direct platform calls
- Have a project-specific guard pattern (e.g. `if "No." = '' then`)
- Add extra fields with project-specific validation
- Override standard BC behavior through event subscribers not visible in training data

The project's own code is the canonical source. Training-data knowledge of BC conventions
is a starting point for understanding the platform — not a substitute for reading the code.

## Incident that established this rule

No. Series on a new card page. Two wrong implementations:
1. `InsertAllowed = false` (wrong mechanism — locked the page)
2. `OnNewRecord` on the page (wrong hook — fires UI only, skips programmatic inserts)

Correct pattern (found by reading an existing document header table):
- `OnInsert` trigger in the TABLE
- Guard: `if "No." = '' then`
- Field: `"No. Series"` on the record
- `OnValidate` on `"No."` calling `TestManual()`

One codebase search would have found this immediately.

## Source

TM #96 — 2026-06-28.
