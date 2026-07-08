# AL Object Types Reference

**Category**: Other
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Object Types, Reference, Codeunit SubTypes, Table, Page, Enum, Interface, Query

______________________________________________________________________

## Overview

Complete reference of every AL object type with key properties, snippets, and sub-type variants. Use this as a quick lookup when creating a new object or choosing the right object type.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Developers starting a new object must remember the correct syntax, available sub-types, and which properties are mandatory.

### When Does This Problem Occur?

Any time a new AL file is created — whether a codeunit, report, query, enum, interface, or permissionset.

### Impact

- Wrong object type chosen for the task
- Missing required properties cause compiler errors
- Deprecated syntax used (e.g., `DefaultLayout` instead of `rendering` block) causes AppSourceCop violations

______________________________________________________________________

## Solution

### Approach

Consult the master table of all object types first to confirm the right choice, then use the per-type detail section for the exact syntax. Pay particular attention to deprecated properties on reports and sub-types on codeunits.

### Implementation Steps

1. **Identify the object type** from the table below.
1. **Check the extension type** — if another app needs to extend your object, make sure `Extensible = true` is set explicitly.
1. **Use the per-type snippet** as the starting structure for the new file.
1. **Avoid deprecated properties** — use the current equivalents listed per type.

### Key Points

- `Extensible = true` is the default for table, page, report, and enum — make it explicit in code for clarity
- Codeunit SubTypes `Install` and `Upgrade` are mutually exclusive in a single codeunit
- `TestRunner` codeunits run other `Test` codeunits via `OnBeforeTestRun` / `OnAfterTestRun`
- Always use the `rendering` block for reports; never use the deprecated direct layout properties
- Query `DataAccessIntent = ReadOnly` routes queries to a read replica (see `AL_PERFORMANCE_READ_SCALEOUT.md`)

______________________________________________________________________

## Examples

### Example 1: Object Type Master Table

**Context**: Quick reference of all AL object types, their extension type, VS Code snippet trigger, and whether they are extensible by default.

| Object Type   | Extension Type             | Snippet          | Extensible Default |
| ------------- | -------------------------- | ---------------- | ------------------ |
| table         | tableextension             | ttable           | true               |
| page          | pageextension              | tpage / tpageext | true               |
| codeunit      | (none)                     | tcodeunit        | n/a                |
| report        | reportextension            | treport          | true               |
| query         | (none)                     | tquery           | n/a                |
| xmlport       | (none)                     | txmlport         | n/a                |
| enum          | enumextension              | tenum / tenumext | true               |
| interface     | interfaceextension (BC25+) | —                | n/a                |
| permissionset | permissionsetextension     | —                | n/a                |

### Example 2: Codeunit — All SubTypes

**Context**: A codeunit's `SubType` controls which platform triggers are available and how it is executed.

```al
codeunit 50100 "My Codeunit"
{
    // SubType options:
    // Normal (default) — business logic
    // Test — test codeunit; methods decorated with [Test]
    // TestRunner — runs test codeunits; OnBeforeTestRun / OnAfterTestRun triggers
    // Install — OnInstallAppPerCompany / OnInstallAppPerDatabase triggers
    // Upgrade — OnUpgradePerCompany / OnUpgradePerDatabase triggers

    SubType = Normal;

    // TableNo enables the Codeunit.Run(Record) pattern:
    TableNo = "Sales Header";

    trigger OnRun()
    begin
        // Called by Codeunit.Run(Codeunit::"My Codeunit", Rec)
    end;
}
```

**Explanation**: `Normal` is the default when `SubType` is omitted. `Install` and `Upgrade` cannot coexist in a single codeunit. `TestRunner` is only needed when orchestrating multiple `Test` codeunits programmatically.

### Example 3: Report — Modern Rendering Syntax

**Context**: Reports declare layouts inside a `rendering` block. Direct layout properties (`DefaultLayout`, `RDLLayout`, `WordLayout`) are deprecated and must not be used in new code.

```al
report 50100 "My Report"
{
    UsageCategory = ReportsAndAnalysis;
    ApplicationArea = All;
    DefaultRenderingLayout = ExcelLayout;    // Replaces deprecated DefaultLayout

    rendering
    {
        layout(ExcelLayout)
        {
            Type = Excel;
            LayoutFile = 'MyReport.xlsx';
            Caption = 'Excel Layout';
        }
        layout(WordLayout)
        {
            Type = Word;
            LayoutFile = 'MyReport.docx';
        }
    }

    dataset { ... }
    requestpage { ... }
}
```

**Explanation**: Deprecated properties to never use: `DefaultLayout`, `RDLLayout`, `WordLayout` (as a direct property). All layout declarations belong inside the `rendering` block, and `DefaultRenderingLayout` names the default by its `layout()` identifier.

### Example 4: Query Object

**Context**: A query object aggregates or joins table data in SQL. Setting `DataAccessIntent = ReadOnly` routes the query to a read replica.

```al
query 50100 "My Query"
{
    QueryType = Normal;          // or API
    DataAccessIntent = ReadOnly; // Routes to read replica — analytics workloads only
    UsageCategory = ReportsAndAnalysis;

    elements
    {
        dataitem(SalesHeader; "Sales Header") { ... }
    }
}
```

**Explanation**: `QueryType = API` exposes the query as an OData endpoint. `DataAccessIntent = ReadOnly` is a performance optimization; do not set it if the query is part of a transaction that also writes.

### Example 5: Enum with Extensible Flag

**Context**: An enum used for a table field or dispatch pattern. `Extensible = true` allows other apps to add values via `enumextension`.

```al
enum 50100 "My Enum"
{
    Extensible = true;

    value(0; None) { Caption = 'None'; }
    value(1; Active) { Caption = 'Active'; }
    // AppSourceCop AS0087: captions must not contain commas
    // Ordinal IDs must be unique; IntelliSense suggests the next available ordinal
}
```

**Explanation**: Enum ordinal IDs are permanent — once published they cannot change. Choose a sensible starting ordinal and leave gaps for future values.

### Example 6: Interface (BC19+) and Interface Extension (BC25+)

**Context**: Interfaces declare a behavioral contract. Adding methods to a published interface is a breaking change (AS0066). From BC25+, `interfaceextension` allows adding new methods safely.

```al
interface "IMyInterface"
{
    procedure DoSomething(): Boolean;
    // Never add methods after publishing — AS0066 breaking change
    // Use interfaceextension (BC25+) to add new methods safely
}
```

**Explanation**: Once an interface is published to AppSource, its method list is frozen. External implementers would break if a new required method appeared. Use `interfaceextension` and a default implementation codeunit to add optional methods in later versions.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Use when: creating any new AL object — as a syntax and property reference
- Use when: reviewing an existing object for deprecated properties or missing required declarations
- Use when: deciding which object type solves a given problem (report vs query vs page, etc.)

### When NOT to Apply This Knowledge

- Don't use as: a tutorial — this is a reference, not a step-by-step walkthrough
- Don't use to: decide architectural extensibility patterns — see `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` for that

______________________________________________________________________

## Related Knowledge

- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — interface + enum usage in depth
- `AL_PERFORMANCE_READ_SCALEOUT.md` — DataAccessIntent on query and report objects
- `AL_REPORTS_DEVELOPMENT_GUIDE.md` — detailed report development patterns
- `AL_API_PAGE_BEST_PRACTICES.md` — API page type specifics

______________________________________________________________________

## References

- Microsoft Learn: "AL Object Types" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-al-object-types
- Microsoft Learn: "Report Object" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-report-object
- AppSourceCop AS0066: Adding interface methods is a breaking change
- AppSourceCop AS0087: Enum captions must not contain commas
