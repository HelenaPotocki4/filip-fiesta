# AL Performance: Table Extension SQL Cost and Companion Table

**Category**: Best Practice
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Table Extensions, SQL Joins, Performance, BC23, Companion Table, SetLoadFields

______________________________________________________________________

## Overview

Table extensions in BC have a direct SQL cost: each extension historically added a JOIN per extension. BC 2023 wave 2 changed this to a single companion table, but the trade-off still exists. Understanding this cost guides extension field placement decisions and `SetLoadFields` usage to minimize JOIN overhead.

## Problem Statement

### What Problem Does This Solve?

Developers add fields via `tableextension` without knowing the SQL cost. On high-frequency tables such as G/L Entry and Item Ledger Entry, accessing extension fields in a query forces an additional JOIN to the companion table.

### When Does This Problem Occur?

Any query or record read on an extended table where extension fields are included in the SELECT list — either explicitly or because `SetLoadFields` was not used.

### Impact

Slower query execution and increased database load. The companion table JOIN cost is modest per query (approximately 5–10 ms), but it accumulates at 10,000 or more queries per session on high-volume tables. Multiple extensions targeting the same high-frequency table compound this cost under the pre-BC 2023 wave 2 architecture.

## Solution

### Approach

Use `SetLoadFields` with only base table fields to eliminate the companion table JOIN entirely on read paths. For non-trivial extension data on high-frequency tables, prefer a related table linked by SystemId over a direct `tableextension` field.

### Implementation Steps

**How table extensions work in SQL**

Pre-BC 2023 wave 2:

- Each `tableextension` creates its own SQL table
- A base table with 5 extensions = 5 additional JOINs on every query
- Cost scales with extension count

BC 2023 wave 2+ (current):

- ALL extensions on a table collapse into a SINGLE companion table
- At most ONE additional JOIN regardless of how many extensions exist
- Major improvement — but the JOIN is still there whenever extension fields are accessed

### Key Points

- BC 2023 wave 2+ collapses all extensions to ONE companion table — verify your BC version before assuming the old multi-JOIN model
- `SetLoadFields` with only base-table fields eliminates the companion JOIN entirely
- Adding an extension field to `SetLoadFields` forces the companion JOIN back in
- The companion table JOIN cost is modest (~5–10 ms per query) but compounds at 10,000+ queries per session
- `SetBaseLoadFields` loads only the primary key fields — use for existence checks where no field access is needed
- Evaluate whether extension data on high-volume tables truly belongs there or is better stored in a related table

## Examples

**SetLoadFields eliminating the companion table JOIN**

```al
// Without SetLoadFields — fetches ALL columns including companion table JOIN
var
    GLEntry: Record "G/L Entry";
begin
    if GLEntry.FindSet() then
        repeat
            ProcessAmount(GLEntry.Amount);  // Only needs Amount — base table field
        until GLEntry.Next() = 0;
end;

// With SetLoadFields — if Amount is a base-table field, companion JOIN is skipped entirely
var
    GLEntry: Record "G/L Entry";
begin
    GLEntry.SetLoadFields(GLEntry.Amount, GLEntry."Posting Date");  // Base table fields only
    if GLEntry.FindSet() then
        repeat
            ProcessAmount(GLEntry.Amount);
        until GLEntry.Next() = 0;
end;
```

Rule: If ALL fields in `SetLoadFields` are base table fields (not extension fields), the companion table JOIN is eliminated.

**Anti-Pattern 1 — Extension field in SetLoadFields forces companion JOIN**

```al
// This forces the companion table JOIN because "My Extension Field" is in a tableextension
GLEntry.SetLoadFields(GLEntry.Amount, GLEntry."My Extension Field");
// Cannot avoid the JOIN — the extension field requires it
```

**Anti-Pattern 2 — Adding extension fields to G/L Entry or Item Ledger for convenience**

Every query that touches these fields will always pay the companion JOIN cost. Evaluate whether the data truly belongs on these high-frequency tables.

**Design alternative: related table instead of tableextension fields**

```al
// Related table linked by G/L Entry SystemId
table 50100 "GL Entry Extension"
{
    fields
    {
        field(1; "GL Entry SystemId"; Guid) { }      // FK to G/L Entry
        field(10; "My Field"; Text[100]) { }
    }
    keys
    {
        key(PK; "GL Entry SystemId") { Clustered = true; }
    }
}

// Surface it with a FlowField on the base table (via tableextension)
tableextension 50100 "GL Entry Ext" extends "G/L Entry"
{
    fields
    {
        field(50100; "My Field"; Text[100])
        {
            FieldClass = FlowField;
            CalcFormula = Lookup("GL Entry Extension"."My Field"
                where("GL Entry SystemId" = field(SystemId)));
        }
    }
}
```

This keeps base table queries join-free unless the FlowField is explicitly calculated via `CalcFields`. The data is stored separately and only fetched when explicitly requested.

## Use Cases

- Use `SetLoadFields` with base-table fields only: any loop over a large table where a subset of fields is sufficient for the operation
- Use the related table pattern: when extending G/L Entry, Item Ledger Entry, or other high-frequency tables with non-trivial data that is only needed in specific scenarios
- Do not add extension fields to high-volume tables purely for reporting convenience — use a query with `DataAccessIntent = ReadOnly` instead

## Related Knowledge

- `AL_PERFORMANCE_READ_SCALEOUT.md` — read replicas for analytics queries to further reduce primary DB load
- `AL_PERFORMANCE_PAGE_PATTERNS.md` — SetLoadFields usage in page triggers and list optimization
- `AL_QUERY_OBJECT_GUIDE.md` — queries as an alternative to record loops over large tables
- `AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md` — complete SetLoadFields and SetBaseLoadFields reference

## References

- Microsoft Learn: "Performance in AL — SetLoadFields" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/performance/performance-developer
- Microsoft Learn: "Table Extension Architecture" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-table-ext-object
- BC 2023 Wave 2 Release Notes: Companion table consolidation
