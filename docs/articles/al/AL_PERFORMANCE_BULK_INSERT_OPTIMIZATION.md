# AL Performance: SQL Bulk Insert Optimization

**Category**: Pattern
**Doc Type**: AL Language
**Date Added**: 2026-07-02
**Status**: Active
**Tags**: AL Language, Business Central, Performance, Bulk Insert, SQL, Insert Buffering, Posting Optimization, COMMIT, FINDLAST

______________________________________________________________________

## Overview

Business Central automatically buffers `Insert()` calls and sends them to SQL Server in a single batch when the transaction commits. This mechanism — called **bulk insert** or **buffered insert** — provides two key benefits:

- **Performance**: fewer SQL round-trips reduce network and database overhead
- **Scalability**: the actual write is deferred to the latest possible moment, shortening the window during which table locks are held — especially significant for tables with SIFT (Sum Index Field Technology) indexes

Code that breaks this buffering pattern pays per-insert overhead instead of per-commit overhead.

## Problem Statement

### What Problem Does This Solve?

Insert loops that read from the same table they are inserting into force a buffer flush on every iteration. Each flush sends a separate SQL batch to the server and re-acquires locks. The result is a loop that makes N SQL round-trips instead of one.

### When Does This Problem Occur?

The most common case: calling `FindLast()` (or any `Find`/`Calc` method) inside an insert loop on the same table to determine the next entry number. Each `FindLast()` flushes the buffer before it can read.

**When the buffer is flushed early** (each sends a separate SQL batch before `Commit()`):

1. `Commit()` is called — the normal and expected flush point; design loops so this is the only flush
1. `Modify()` or `Delete()` is called on the same table being inserted into
1. Any `Find`, `FindFirst()`, `FindLast()`, `CalcFields()`, or `CalcSums()` on the same table

Rule of thumb: **any database operation on the insert-target table (read or write) flushes the buffer**.

**When buffering is bypassed entirely** (every `Insert()` becomes an immediate SQL round-trip):

1. The return value of `Insert()` is used — `if GLEntry.Insert() then` requires the engine to know the result synchronously; it cannot defer the write
1. The table has BLOB fields — structural limitation; BLOBs cannot be batched
1. The table has `AutoIncrement = true` on any field — the database must generate and return the auto-incremented key immediately; batching is impossible

### Impact

For large posting loops (G/L entries, Item Ledger entries, VAT entries) the difference between one SQL batch and N batches is measurable in seconds. SIFT-indexed tables suffer the most — their index maintenance amplifies the cost of each premature flush and extends the lock hold time per iteration.

## Solution

### Approach

Move all reads on the insert-target table to before the loop. Use a local integer counter to track the next key value — increment it manually per iteration. This eliminates all reads inside the loop and lets every `Insert()` accumulate in the buffer until `Commit()` sends them all in a single batch.

### Implementation Steps

**Anti-pattern — `FindLast()` inside the loop (buffer flushed on every iteration):**

```al
// BAD: FindLast inside the loop flushes the buffer on every iteration
if JnlLine.Find('-') then begin
    GLEntry.LockTable();
    repeat
        if GLEntry.FindLast() then  // flushes the insert buffer before reading
            NextEntryNo := GLEntry."Entry No." + 1
        else
            NextEntryNo := 1;
        GLEntry."Entry No." := NextEntryNo;
        GLEntry.Insert();
    until JnlLine.Find('>') = 0;
end;
Commit();
```

Each loop iteration: `FindLast()` flushes the buffer → SQL round-trip → `Insert()` starts a new buffer. N iterations = N SQL batches.

**Correct pattern — `FindLast()` hoisted above the loop:**

```al
// GOOD: FindLast called once before the loop; no reads inside the loop
var
    NextEntryNo: Integer;
begin
    if JnlLine.Find('-') then begin
        GLEntry.LockTable();
        if GLEntry.FindLast() then
            NextEntryNo := GLEntry."Entry No." + 1
        else
            NextEntryNo := 1;
        repeat
            GLEntry."Entry No." := NextEntryNo;
            NextEntryNo += 1;
            GLEntry.Insert();
        until JnlLine.Find('>') = 0;
    end;
    Commit();
    // All inserts are sent to SQL Server here in one batch
end;
```

`FindLast()` is called once before the loop. A local `NextEntryNo` integer is incremented manually each iteration. No database reads occur inside the loop — all inserts accumulate in the buffer and arrive at SQL Server in a single batch at `Commit()`.

### Key Points

- **Avoid BLOB fields and AutoIncrement on hot-path tables** — these properties structurally prevent buffering on that table permanently
- **Do not capture the `Insert()` return value** — replace `if Table.Insert() then` with `Table.Insert()` when per-insert error handling is not needed
- **SIFT-indexed tables benefit most** — G/L Entry, Item Ledger Entry, VAT Entry, and similar posting tables see the largest improvement because each flush triggers SIFT maintenance
- **Combine with `SetLoadFields`** for the pre-loop read: loading only `"Entry No."` for the `FindLast()` reduces the column fetch cost of that one pre-loop call
- **`BufferedInsertEnabled = FALSE`** in `CustomSettings.config` disables buffering globally; diagnostic use only — never leave it off in production

## Use Cases

Use bulk insert buffering for:

- Posting loops writing G/L entries, Item Ledger entries, VAT entries, Customer/Vendor Ledger entries
- Data migration loops inserting large numbers of records in one transaction
- Any loop inserting 100+ rows where per-insert error handling is not required

Buffering is structurally unavailable (and the pattern does not apply) for:

- Tables with BLOB fields or `AutoIncrement = true`
- Code paths that genuinely need per-insert error handling (`if Table.Insert() then`)

## Related Knowledge

- `AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md` — covers `Commit()` semantics broadly; bulk insert was a supporting subsection there, now trimmed to a summary pointing here
- `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` — SQL JOIN overhead from table extensions; pairs with bulk insert tuning for posting performance
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — event subscriber cost on `ModifyAll`/`DeleteAll`; complementary posting-path optimization
- `AL_BCPT_PERFORMANCE_TOOLKIT_GUIDE.md` — use BCPT Single Run mode to measure SQL statement counts before and after applying this pattern

## References

- Microsoft Learn: "Bulk Inserts" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-bulk-inserts
- Microsoft Learn: "Data Access" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-data-access
- Microsoft Learn: "Table Keys and Performance" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-table-keys-and-performance
- Microsoft Learn: "AL Database Methods and Performance on SQL Server" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-al-database-methods-and-performance-on-server
- Microsoft Learn: "Query Objects and Performance" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-query-objects-and-performance
