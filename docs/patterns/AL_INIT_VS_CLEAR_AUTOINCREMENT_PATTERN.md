# AL Pattern: Init() vs Clear() for AutoIncrement Primary Keys

## The Problem

AL's `Init()` method resets all fields EXCEPT primary key fields. When a table's PK uses `AutoIncrement = true`, `Init()` keeps the PK value from the previous `Insert()` call, causing duplicate key errors in loops.

## How AutoIncrement Works

- If `"Entry No." = 0` at Insert time → BC auto-generates next available value
- If `"Entry No." <> 0` at Insert time → BC uses the specified value (may collide)

## The Bug Pattern

```al
// ❌ BUG — Init() preserves PK, second Insert reuses Entry No.
var
    MyRecord: Record "My Table";  // PK: "Entry No." with AutoIncrement
begin
    if SourceRec.FindSet() then
        repeat
            MyRecord.Init();                // Entry No. NOT reset (stays from last Insert)
            MyRecord."Some Field" := Value;
            MyRecord.Insert(true);          // 1st: Entry No.=5 (auto), 2nd: Entry No.=5 (DUPLICATE!)
        until SourceRec.Next() = 0;
end;
```

## The Fix

```al
// ✅ CORRECT — Clear() resets ALL fields including PK
var
    MyRecord: Record "My Table";
begin
    if SourceRec.FindSet() then
        repeat
            Clear(MyRecord);                // Entry No. = 0 → AutoIncrement will generate
            MyRecord."Some Field" := Value;
            MyRecord.Insert(true);          // Each Insert gets unique Entry No.
        until SourceRec.Next() = 0;
end;
```

## Decision Matrix

| Scenario                       | Method            | Reason                     |
| ------------------------------ | ----------------- | -------------------------- |
| Single insert, PK set manually | `Init()`          | PK already assigned        |
| Loop with AutoIncrement PK     | `Clear()`         | Must reset PK to 0         |
| Loop with manually-assigned PK | `Init()` + set PK | PK changes each iteration  |
| Reset record between uses      | `Clear()`         | Safest — resets everything |

## Key Difference

| Method    | Resets PK?       | Resets other fields?  |
| --------- | ---------------- | --------------------- |
| `Init()`  | ❌ No            | ✅ Yes (to InitValue) |
| `Clear()` | ✅ Yes (to 0/'') | ✅ Yes (to default)   |

## Applies To

- Any AL table with `AutoIncrement = true` on the primary key
- Any loop that inserts multiple records into such a table
- Common in ledger entries, tracking tables, log tables
