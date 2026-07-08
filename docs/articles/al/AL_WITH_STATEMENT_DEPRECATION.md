# AL with Statement Deprecation

**Category**: Workaround
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, with Statement, Deprecated, Refactoring, Naming Ambiguity, Code Quality

______________________________________________________________________

## Overview

The `with` statement has been deprecated in AL since 2020 wave 2. The compiler now issues a warning (CodeCop AA0036); a future release will make it a compiler error. All new code must avoid `with`, and existing uses should be refactored.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

When multiple extensions add fields to the same table, `with Rec do` creates naming ambiguity — the compiler cannot determine which extension's field is meant when two extensions declare a field with the same name. Behavior is undefined and can silently change between compiler versions.

### When Does This Problem Occur?

Any `with Rec do begin ... end;` block on a table that is, or could be, extended by multiple apps. This is true for all base application tables in a multi-extension environment.

### Impact

- Compiler ambiguity errors when two extensions have fields with the same name on the same table
- Silent behavior changes between compiler versions when field resolution order changes
- CodeCop AA0036 warning fires on every `with` occurrence, blocking clean linting pipelines
- Future BC release will promote AA0036 from a warning to a hard compiler error — all uses must be removed before that release

______________________________________________________________________

## Solution

### Approach

The refactor is purely mechanical — replace every implicit field reference inside a `with` block with an explicit record-qualified reference. No business logic changes. No behavior change. The result is unambiguous AL that works correctly regardless of how many extensions add fields to the table.

### Implementation Steps

1. **Find all `with` usages** — enable CodeCop AA0036 in `ruleset.json` to get a full list, or use the VS Code search pattern `with \w+ do`.
1. **For each `with` block**: prefix every field reference and method call with the record variable name.
1. **For nested `with` (two records)**: qualify every reference with the correct record variable — the outer and inner records become explicit.
1. **Remove the `with` line** once all references inside are qualified.
1. **Suppress temporarily only during a planned migration sprint** — using `#pragma warning disable AA0036` to defer large files, then remove all suppressions before the sprint ends.

### Key Points

- AA0036 is currently a warning; it will become a compiler error in a future BC release
- Never introduce NEW `with` statements in any code written after 2020 wave 2
- The refactor is purely mechanical — there is no behavior change
- VS Code snippet `tfield` does not generate `with` — it is already safe to use
- The `with` deprecation affects AL only; C/AL (the predecessor language) used `with` extensively, so imported C/AL code may have many occurrences

______________________________________________________________________

## Examples

### Example 1: Simple Single-Record Refactor

**Context**: A codeunit initializes a sales header inside a `with` block. The AA0036 warning fires on the `with` line.

```al
// BEFORE (deprecated — triggers AA0036)
with Rec do begin
    "No." := GetNextNo();
    "Customer No." := CustomerNo;
    "Posting Date" := WorkDate();
    Insert(true);
end;

// AFTER (correct)
Rec."No." := GetNextNo();
Rec."Customer No." := CustomerNo;
Rec."Posting Date" := WorkDate();
Rec.Insert(true);
```

**Explanation**: Every field reference and method call (`Insert`) is prefixed with `Rec.`. The `with` line is deleted. Compilation succeeds with no warnings; field resolution is unambiguous.

### Example 2: Nested with — Two Records

**Context**: A nested `with` on two records makes field references completely ambiguous. `"No."` could refer to either `SalesHeader."No."` or `SalesLine."No."`.

```al
// BEFORE (two-level with — completely ambiguous)
with SalesHeader do
    with SalesLine do begin
        "Document Type" := SalesHeader."Document Type";
        "Document No." := "No.";  // Which "No."? Ambiguous!
    end;

// AFTER
SalesLine."Document Type" := SalesHeader."Document Type";
SalesLine."Document No." := SalesHeader."No.";
```

**Explanation**: After the refactor, every reference is qualified. The previously ambiguous `"No."` is now explicitly `SalesHeader."No."` — the intent is clear to both the compiler and future maintainers.

### Example 3: Finding All Usages

**Context**: A codebase needs a full inventory of `with` statements before starting a migration sprint.

```al
// Search pattern in VS Code: Ctrl+Shift+F
// Regex pattern: with \w+ do
// This finds all with-statement occurrences across all AL files
```

**Explanation**: Enable CodeCop AA0036 in `ruleset.json` and compile the project. The compiler outputs one warning per `with` statement — use the warning list as the migration work item list.

### Example 4: Temporary Suppression During Migration (Temporary Only)

**Context**: A large legacy codeunit has 40 `with` blocks. The migration will be done over multiple sprints. A temporary suppression allows the file to compile cleanly while the migration is in progress.

```al
#pragma warning disable AA0036
with Rec do begin
    // ... legacy code being migrated — suppression is tracked in sprint backlog
end;
#pragma warning restore AA0036
```

**Explanation**: This suppression is ONLY acceptable during a planned migration sprint. It must not remain in committed code long-term. Every suppression must have a corresponding backlog item and be removed by the end of the sprint.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Use when: migrating any existing AL codeunit that still has `with` statements
- Use when: setting up a linting pipeline — enable AA0036 in `ruleset.json` to discover all occurrences in the codebase
- Use when: reviewing imported C/AL-converted code — it will contain many `with` statements

### When NOT to Apply This Knowledge

- Don't suppress permanently — it is code quality debt that will become a compiler error in a future BC release
- Don't treat the temporary `#pragma` suppression as a permanent solution

______________________________________________________________________

## Related Knowledge

- `AL_ALCOPS_COMPILATION_RULES.md` — CodeCop rule configuration and ruleset.json setup
- `AL_CLEAN_CODE_CHECKLIST.md` — pre-commit checklist that includes the `with` check

______________________________________________________________________

## References

- Microsoft Learn: "Deprecating the With Statement" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-with-statement
- CodeCop Rule AA0036: "Do not use with statement"
- BC 2020 Wave 2 Release Notes — with statement deprecation announcement
