# AL Database Locking Patterns

**Category**: Pattern
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, LockTable, Database Locking, Deadlock, NumberSequence, Tri-state Locking, ReadIsolation, Transaction, Concurrency

______________________________________________________________________

## Overview

Database locking in BC AL has non-obvious behavior that causes deadlocks, long lock waits, and concurrency issues under multi-user load. Three mechanisms — LockTable placement, Tri-state Locking, and NumberSequence — address the most common locking problems.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Calling `LockTable()` at the wrong point in a procedure locks the table for the entire computation duration. Parallel sessions inserting records on the same parent cause mutual blocking. Sequential number generation via custom counter tables creates lock bottlenecks.

### When Does This Problem Occur?

- High-volume posting flows where multiple users post simultaneously
- Concurrent document entry against the same parent record
- Bulk insert operations that require sequential numbers from a shared counter table
- Reporting codeunits running alongside live posting operations

### Impact

Deadlocks; long waiting times; poor multi-user scalability. Under multi-user load, a single misplaced `LockTable()` call can serialize all concurrent sessions.

______________________________________________________________________

## Solution

### Approach

Apply three distinct patterns depending on the locking scenario: call `LockTable()` as late as possible (immediately before writes), use NumberSequence instead of counter tables for high-volume sequential numbers, and use `ReadIsolation` hints to prevent reporting sessions from blocking posting sessions.

### Implementation Steps

1. **LockTable placement**: do all reads and computation first, then call `LockTable()`, then re-read the record, then write
1. **Tri-state Locking**: enable via Feature Management — no code changes required, platform-level optimization
1. **NumberSequence**: replace custom counter tables with `NumberSequence` for non-blocking sequential number generation
1. **ReadIsolation**: set on record variables in read-only reporting codeunits to minimize lock interference

### Key Points

- **`LockTable()` applies SQL `WITH (UPDLOCK)`** to ALL subsequent reads on that table variable for the entire transaction
- **Always re-read the record AFTER calling LockTable**: values may have changed between the computation and the lock acquisition
- **NumberSequence allows gaps**: never use it for regulatory gap-free requirements (use standard No. Series)
- **ReadIsolation is a per-query hint**: it does not affect other sessions' write behavior
- **Common deadlock trap**: two sessions inserting child records for the same parent simultaneously — both attempt to lock the parent row

______________________________________________________________________

## Examples

### Example 1: LockTable — Call as Late as Possible

**Context**: Inventory update that computes new stock before writing.

```al
// BAD — locks the table for the entire 2-second computation
procedure UpdateInventory(ItemNo: Code[20])
var
    Item: Record Item;
begin
    Item.LockTable();                    // Lock acquired here
    ComputeNewStock(ItemNo);             // 2-second computation — table locked the whole time
    Item.Get(ItemNo);
    Item."Inventory" := NewStockLevel;
    Item.Modify(true);
end;                                     // Lock released at transaction commit

// GOOD — lock acquired immediately before the write
procedure UpdateInventory(ItemNo: Code[20])
var
    Item: Record Item;
    NewStock: Decimal;
begin
    NewStock := ComputeNewStock(ItemNo); // All computation done first, no lock held
    Item.LockTable();                    // Lock acquired here — minimize lock duration
    Item.Get(ItemNo);                    // Re-read after lock (value may have changed)
    Item."Inventory" := NewStock;
    Item.Modify(true);
end;
```

**Explanation**: In the BAD pattern, the table is locked for the entire computation duration — blocking all other sessions from reading the item. In the GOOD pattern, the lock is held only for the brief period between the Get() and the Modify().

### Example 2: Tri-state Locking

**Context**: Platform-level optimization requiring no code changes.

Tri-state Locking prevents reads-after-writes from unnecessarily escalating to write locks.

- Enable via: `Feature Management` page in BC → enable "Database table locking notifications"
- Impact: reduces lock escalation on tables that are both read and written in the same transaction
- Does not require code changes — platform-level optimization
- Check the BC release notes for your version to confirm availability

### Example 3: NumberSequence — Non-Blocking Sequential Numbers

**Context**: High-volume order insert where No. Series locking is a measured bottleneck.

```al
procedure GetNextOrderNo(): BigInteger
var
    SeqNo: BigInteger;
begin
    // Create sequence if it doesn't exist (idempotent)
    if not NumberSequence.Exists('MyApp_OrderSeq') then
        NumberSequence.Insert('MyApp_OrderSeq', 1, 1, false);  // start=1, step=1, cyclic=false

    SeqNo := NumberSequence.Next('MyApp_OrderSeq', 1);
    exit(SeqNo);
end;
```

**Explanation**: NumberSequence is backed by a SQL sequence object, which is non-blocking — multiple sessions can call `Next()` simultaneously without waiting for each other. Unlike a counter table, there is no row lock.

### Example 4: No. Series vs NumberSequence Comparison

**Context**: Choosing between the two sequential number mechanisms.

| Characteristic               | No. Series                     | NumberSequence   |
| ---------------------------- | ------------------------------ | ---------------- |
| Gap-free                     | YES                            | NO (allows gaps) |
| Locking                      | Row lock on No. Series counter | Non-blocking     |
| Audit/regulatory suitability | YES                            | Limited          |
| High-volume performance      | Limited by lock                | Excellent        |

### Example 5: ReadIsolation for Reporting Codeunits

**Context**: Reporting codeunit that reads G/L Entry without blocking posting sessions.

```al
// Per-record isolation level — avoid locking from reporting codeunits
procedure GetAllEntries()
var
    GLEntry: Record "G/L Entry";
begin
    GLEntry.ReadIsolation := IsolationLevel::ReadUncommitted;  // Dirty read — max concurrency
    // Alternative: IsolationLevel::ReadCommitted (default), RepeatableRead, Serializable
    if GLEntry.FindSet() then
        repeat
            // Read-only processing
        until GLEntry.Next() = 0;
end;
```

**Explanation**: `ReadUncommitted` allows the reporting session to read G/L Entry rows even if another session has them locked for write. The read may see uncommitted data, but for reporting summaries this is usually acceptable and eliminates lock contention entirely.

### Example 6: ReadIsolation Levels Reference

**Context**: Choosing the correct isolation level for a given scenario.

| Level             | Dirty Reads  | Blocking | Best For                                                        |
| ----------------- | ------------ | -------- | --------------------------------------------------------------- |
| `ReadUncommitted` | Possible     | Minimal  | Reporting on high-volume tables alongside live posting          |
| `ReadCommitted`   | No (default) | Some     | Standard operations — sees only committed data                  |
| `RepeatableRead`  | No           | More     | When the same row must read consistently within one transaction |
| `Serializable`    | No           | Maximum  | Full isolation — rarely needed in AL                            |

### Example 7: Common Deadlock Trap — Parallel Child Inserts

**Context**: Understanding why parallel line inserts cause deadlocks.

```al
// Two sessions simultaneously inserting Sales Lines for the SAME Sales Header
// Session A inserts Line 1 → locks Sales Header row (parent update for totals)
// Session B inserts Line 2 → also needs Sales Header lock
// Result: deadlock

// Solution: serialize via a lock codeunit or use OData $batch with sequenced requests
```

**Explanation**: When two sessions both need to update the parent Sales Header (to recalculate totals), they each hold a child row lock and wait for the other to release the parent lock. BC detects this cycle and kills one session with a deadlock error.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- LockTable late: any posting codeunit that computes values before writing them
- NumberSequence: high-volume batch insert where No. Series locking is a measured bottleneck
- ReadIsolation::ReadUncommitted: reporting codeunits that must not block posting sessions

### When NOT to Apply This Knowledge

- Do not use ReadUncommitted: for data that will be used in calculations that affect the transaction outcome — stale reads can cause incorrect totals
- Do not use NumberSequence: when regulatory or audit requirements mandate gap-free numbering — use standard No. Series
- Do not use ReadIsolation::Serializable: in BC AL — it produces maximum blocking and is almost never needed

______________________________________________________________________

## Related Knowledge

### Related Articles

- `AL_MODERN_DATA_TYPES_GUIDE.md` — NumberSequence vs No. Series data type comparison
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — how event subscriptions affect concurrent session behavior

### See Also

- `AL_READISOLATION_PATTERN.md` — full ReadIsolation migration patterns (if available)
- `SetLoadFields` combined with `ReadIsolation` eliminates both column fetches and lock interference in reporting loops

______________________________________________________________________

## References

### Documentation

- Microsoft Learn: "Database Locking in Business Central" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-locking-in-al
- Microsoft Learn: "NumberSequence Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/numbersequence/numbersequence-data-type
- Microsoft Learn: "ReadIsolation Property" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-readisolation-property

______________________________________________________________________

## Version History

| Date       | Version | Changes          | Author          |
| ---------- | ------- | ---------------- | --------------- |
| 2026-05-29 | 1.0     | Initial creation | Developer Agent |
