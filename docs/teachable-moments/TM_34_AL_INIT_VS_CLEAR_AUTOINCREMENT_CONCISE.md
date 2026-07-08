# TM #34: AL Init() Does Not Reset Primary Key — Use Clear() for AutoIncrement Loops

**Date**: March 21, 2026
**Impact**: Production bug — duplicate key error in `Retail Return Tracking` table
**Cost**: ~15 min diagnosis + fix

## Problem

`CreateReturnTrackingEntries` loop used `Init()` before each `Insert(true)` on a table with `AutoIncrement = true` on the PK field `"Entry No."`. After the first Insert assigned Entry No.=5, subsequent `Init()` calls kept the value → duplicate key error.

## Root Cause

**AL `Init()` resets all fields EXCEPT primary key fields.** This is by design — the PK must be set before Insert. But when the PK is AutoIncrement, this behavior is a trap:

```al
// ❌ BUG — Init() keeps PK from previous Insert
repeat
    ReturnTracking.Init();           // Entry No. stays 5 (from last Insert)
    ReturnTracking."Field" := Value;
    ReturnTracking.Insert(true);     // 1st: OK (Entry No.=5), 2nd: DUPLICATE!
until RetailLine.Next() = 0;
```

AutoIncrement only auto-generates when `Entry No. = 0`. Since `Init()` doesn't reset PK, the second Insert uses the same Entry No.

## Solution

**Use `Clear()` instead of `Init()` when inserting multiple records with AutoIncrement PK:**

```al
// ✅ CORRECT — Clear() resets ALL fields including PK to 0
repeat
    Clear(ReturnTracking);           // Entry No. = 0 → AutoIncrement generates next
    ReturnTracking."Field" := Value;
    ReturnTracking.Insert(true);     // Each Insert gets a unique Entry No.
until RetailLine.Next() = 0;
```

## Decision Rule

| Scenario                                              | Use                              |
| ----------------------------------------------------- | -------------------------------- |
| Single insert (PK set manually)                       | `Init()` — standard              |
| Loop inserting multiple records with AutoIncrement PK | `Clear()` — resets PK to 0       |
| Loop inserting with manual PK assignment              | `Init()` + set PK each iteration |

## DO / DON'T

- ✅ **DO** use `Clear(Record)` in loops with AutoIncrement PK
- ✅ **DO** verify AutoIncrement fields are 0 before Insert
- ❌ **DON'T** assume `Init()` resets primary key fields
- ❌ **DON'T** rely on AutoIncrement when PK retains a non-zero value

## References

- **File**: `Be-Terna Retail/src/Returns/Codeunits/RetReturnPolicyRetBET.Codeunit.al` line 180
- **Table**: `Retail Return Tracking-RetBET` (90026), field 1 `"Entry No."` AutoIncrement
- **Agnostic**: `.github/Agnostic Instructions/AL_INIT_VS_CLEAR_AUTOINCREMENT_PATTERN.md`
