# Check Codebase Before AL Pattern Rule

## Rule

**Before implementing any AL pattern — No. Series, posting, ledger entries, permission checks,
field validation, status flows — use Serena to search the codebase for an existing
implementation first.**

BC platform training knowledge is not a substitute. The project may use a different hook,
codeunit, or field layout than the "standard" BC approach.

## Mandatory pre-implementation check

```
search_for_pattern("<pattern keyword>")
find_symbol("<object that likely implements this>")
```

Examples:
- Implementing No. Series → `search_for_pattern("NoSeriesManagement")` + read an existing document header table
- Adding ledger entries → `find_symbol("G/L Entry")` + read how the project posts them
- Permission check → `search_for_pattern("TestField(Status")` + read an existing posting codeunit

## Why this matters

The project may:
- Use a codeunit wrapper instead of direct platform calls
- Have a project-specific guard pattern (`if "No." = '' then`)
- Add extra fields with project-specific validation
- Override standard BC behavior through event subscribers

The project's own code is the canonical source. Training-data knowledge of BC conventions
is a starting point for understanding the platform — not a substitute for reading the code.

## If Serena is unavailable

Surface this immediately: "Serena is offline — I cannot verify how this project implements
[pattern]. Proceeding with platform defaults may produce the wrong hook/guard/field layout."
Wait for the user to decide how to proceed.

## Source

TM #96 — 2026-06-28. Two wrong implementations before user directed agent to check an
existing document header table. One Serena search resolved it in seconds.
Copilot equivalent: `.github/instructions/check-codebase-before-al-pattern.instructions.md`
