# AL Language: ALCops Compilation Rules for Test Apps

**Category**: ⭐ Best Practice\
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, ALCops, Compilation, Test App, Ruleset, Analyzers, AA0021, AA0005, LC0019, LC0020\
**Date Added**: 2026-05-16

> **For AI agents (Claude Code, GitHub Copilot)**: The `al_compile` tool in the AL Language Server
> MCP accepts the same `codeAnalyzers` list and handles `ALCops.Common.dll` ordering automatically.
> See **TM #57** for canonical MCP invocations covering both main app and test app cases.
> The rules in this article (separate ruleset per project, path filters, etc.) apply equally to
> both `alc.exe` direct compilation and the MCP approach.

______________________________________________________________________

## Problem

Using the same build and analysis configuration for a **Test app** as for a main AppSource app causes ~30+ false errors from AppSourceCop rules (AS0011, AS0015, etc.) that are irrelevant to test apps. Additionally, several common ALCops-specific pitfalls cause spurious warnings or hide real errors when using incorrect paths, filter patterns, or `var` block ordering.

______________________________________________________________________

## Six Rules to Always Follow

### Rule 1 — Test App Needs Its Own Ruleset (Not the Main App's)

Test projects targeting **OnPrem** must have a dedicated `ruleset.json` that silences all AppSourceCop (AS0001–AS0090) rules. Do **not** reuse the main app's ruleset.

**Location**: `Be-Terna Retail.Test/ruleset.json`

```json
{
  "name": "BET Test Ruleset",
  "description": "Suppresses AppSourceCop rules — test app targets OnPrem, not AppSource",
  "rules": [
    { "id": "AS0001", "action": "None" },
    { "id": "AS0002", "action": "None" },
    ...
    { "id": "AS0090", "action": "None" }
  ]
}
```

Pass it with the `/ruleset:` flag at compilation:

```powershell
alc.exe /project:"Be-Terna Retail.Test" `
        /packagecachepath:".alpackages" `
        /ruleset:"Be-Terna Retail.Test/ruleset.json"
```

______________________________________________________________________

### Rule 2 — Compilation Output Filter: Use a Broad Regex

ALCops uses multiple two-letter rule prefixes: `LC`, `FC`, `PC`, `AC`, `AA`, `AS` — not just `AL`. Filtering with `"error AL"` or `"warning AL"` silently drops real errors.

**Correct PowerShell filter**:

```powershell
Get-Content compilation.log | Select-String ":\s*(error|warning)\s+[A-Z]{2}\d+"
```

This matches all diagnostic codes regardless of prefix, e.g. `AA0021`, `LC0020`, `AS0011`.

______________________________________________________________________

### Rule 3 — Analyzer Discovery Path: `bin\Analyzers\`, Not `bin\win32\Analyzers\`

ALCops DLLs are located in `bin\Analyzers\`, not the legacy `bin\win32\Analyzers\` path:

```powershell
$analyzerPath = "$($alExt.FullName)\bin\Analyzers\"
```

**Critical**: `ALCops.Common.dll` must always be the **first** `/analyzer:` flag. All other ALCops DLLs follow it.

```powershell
alc.exe /project:. `
        /packagecachepath:.alpackages `
        /analyzer:"$analyzerPath\ALCops.Common.dll" `
        /analyzer:"$analyzerPath\ALCops.CodeCop.dll" `
        /analyzer:"$analyzerPath\ALCops.AppSourceCop.dll"
```

______________________________________________________________________

### Rule 4 — Variable Ordering in `var` Blocks (AA0021)

Enforce strict declaration order in page and procedure `var` blocks:

1. `Record` variables
1. `Codeunit` variables
1. Scalar types: `Decimal`, `Boolean`, `DateTime`, `Text`, etc.

Declaring a `Codeunit` **after** a scalar triggers AA0021.

```al
// ✅ CORRECT
var
    Customer: Record Customer;
    SalesService: Codeunit SalesService;
    TotalAmount: Decimal;
    IsPosted: Boolean;

// ❌ WRONG — Codeunit after Decimal triggers AA0021
var
    Customer: Record Customer;
    TotalAmount: Decimal;
    SalesService: Codeunit SalesService;
```

______________________________________________________________________

### Rule 5 — No `begin..end` Around Single-Statement If Blocks (AA0005)

Write single-statement if blocks without `begin..end`. Use `begin..end` only when there are two or more statements.

```al
// ✅ CORRECT — single statement, no begin..end
if not Customer.Get(CustomerNo) then
    Error('Customer %1 not found.', CustomerNo);

// ✅ CORRECT — multiple statements, begin..end required
if Customer.Get(CustomerNo) then begin
    Customer.Validate(Name, NewName);
    Customer.Modify(true);
end;

// ❌ WRONG — unnecessary begin..end around single statement triggers AA0005
if not Customer.Get(CustomerNo) then begin
    Error('Customer %1 not found.', CustomerNo);
end;
```

______________________________________________________________________

### Rule 6 — No Redundant Field-Level Properties

Avoid repeating table-level properties on individual fields. When a property is declared at the table level, it applies to all fields by default — re-declaring it on each field is redundant and causes LC warnings.

### DataClassification (LC0019)

If `DataClassification` is set at **table level**, do not repeat it on individual fields.

```al
// ✅ CORRECT — table-level classification covers all fields
table 50100 "My Table"
{
    DataClassification = CustomerContent;

    fields
    {
        field(1; "No."; Code[20]) { }          // ✅ no repetition needed
        field(2; Name; Text[100]) { }           // ✅ no repetition needed
    }
}

// ❌ WRONG — repeating on each field triggers LC0019
field(1; "No."; Code[20])
{
    DataClassification = CustomerContent;       // ❌ redundant
}
```

### ApplicationArea (LC0020)

If `ApplicationArea` is set at **page level**, do not repeat it on individual field controls.

```al
// ✅ CORRECT — page-level ApplicationArea covers all fields
page 50100 "My Page"
{
    ApplicationArea = All;

    layout
    {
        area(Content)
        {
            field("No."; Rec."No.") { }         // ✅ no repetition needed
        }
    }
}

// ❌ WRONG — repeating on field control triggers LC0020
field("No."; Rec."No.")
{
    ApplicationArea = All;                      // ❌ redundant
}
```

______________________________________________________________________

## Quick Reference Checklist

Before running ALCops on a test app:

- [ ] `Be-Terna Retail.Test/ruleset.json` exists and suppresses AS0001–AS0090
- [ ] `/ruleset:` flag passed to `alc.exe`
- [ ] Output filtered with `[A-Z]{2}\d+` regex (not `AL` prefix only)
- [ ] Analyzer path uses `bin\Analyzers\` (not `bin\win32\Analyzers\`)
- [ ] `ALCops.Common.dll` is the **first** `/analyzer:` flag
- [ ] `var` blocks ordered: Record → Codeunit → scalars
- [ ] Single-statement `if` blocks have no `begin..end`
- [ ] `DataClassification` not repeated per-field if set at table level
- [ ] `ApplicationArea` not repeated per-field-control if set at page level
