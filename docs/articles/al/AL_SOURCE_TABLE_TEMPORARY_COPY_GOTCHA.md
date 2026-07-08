# AL SourceTableTemporary + COPY Function Gotcha

**Doc Type**: AL Language

## The Problem

When a page has `SourceTableTemporary = true`, the `Rec` variable is an **in-memory temporary record**.

The BC runtime throws:

```text
Error: The COPY function can only be used with the shareTable argument set to true if both records are temporary.
```

whenever `Rec.Copy(someRecord)` is called and `someRecord` is NOT also temporary.

## Root Cause

`SourceTableTemporary = true` makes the page's `Rec` a temporary record. If you then call:

```al
local procedure CalculateTotal()
var
    TempDenom: Record "My Table-RetBET" temporary;
begin
    TempDenom.Copy(Rec, true);  // ← if Rec is temporary but TempDenom is not declared temporary → error
    // or
    Rec.Copy(SomeNonTempRecord); // ← Rec is temporary, source is not → error
```

BC enforces: both sides of `.Copy()` must be temporary (or `shareTable = true` between two temporaries).

## Hidden Danger: SourceTableTemporary With No DB Persistence

**Even bigger problem**: If a page has `SourceTableTemporary = true` but contains NO code to:

1. Insert records into `Rec` at page open
1. Transfer temp records back to the real DB table on confirm

Then the page operates on an **always-empty** in-memory dataset — records entered by the user are **silently discarded** when the page closes.

This is a common case where the page "works" (no error) but never saves anything.

## Fix Patterns

### Pattern A: Remove SourceTableTemporary (Preferred when table is a real DB table)

```al
// BEFORE — page declaration with temp source
page 90085 "Retail Opening Shift-RetBET"
{
    SourceTable = "Retail Shift Denom-RetBET";
    SourceTableTemporary = true;  // ← REMOVE THIS
```

```al
// AFTER
page 90085 "Retail Opening Shift-RetBET"
{
    SourceTable = "Retail Shift Denom-RetBET";
    // No SourceTableTemporary — Rec is a real DB record, Modify() persists immediately
```

Also update any `CalculateTotal` / aggregation code to use `Rec` directly instead of Copy:

```al
// Instead of Copy + loop on TempRec, use CalcSums or a direct filter loop on Rec:
local procedure CalculateTotal()
var
    ShiftDenom: Record "Retail Shift Denom-RetBET";
begin
    ShiftDenom.Copy(Rec, true);        // Copy shares filters (shareTable=true, both real → OK)
    ShiftDenom.CalcSums(Amount);
    TotalAmount := ShiftDenom.Amount;
end;
// Or simpler: just use SetRange + loop directly
```

### Pattern B: Keep SourceTableTemporary — Populate Explicitly

Use this when you genuinely want an in-memory editing surface:

```al
// On page open, populate Rec from DB:
trigger OnOpenPage()
begin
    InsertTempRecordsFromDB();
end;

// On confirm (OnQueryClosePage with LookupOK), save back:
trigger OnQueryClosePage(CloseAction: Action): Boolean
begin
    if CloseAction = Action::LookupOK then
        SaveTempRecordsToDB();
end;

local procedure SaveTempRecordsToDB()
var
    RealDenom: Record "Retail Shift Denom-RetBET";
begin
    if Rec.FindSet() then
        repeat
            RealDenom.TransferFields(Rec);
            if not RealDenom.Get(Rec.RecordId) then
                RealDenom.Insert(false)
            else
                RealDenom.Modify(false);
        until Rec.Next() = 0;
end;
```

## Decision Rule

| Scenario                                                                | Use                                                                  |
| ----------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Table is a real DB table, data should persist immediately on user input | **Remove `SourceTableTemporary`**                                    |
| You need an edit buffer before committing (e.g., multi-step wizard)     | **Keep `SourceTableTemporary`, add explicit populate + save**        |
| You need runtime filtering/aggregation without DB changes               | **Pass a `temporary` record variable into the page via `SetRecord`** |

## Key Rules

- **Never have `SourceTableTemporary = true` without code** that both populates on open AND persists on confirm.
- **`Rec.Copy(source, false)`** requires both records to be temporary. Use `shareTable = true` only if you want them to share the same dataset.
- **`CalcSums`** works on real (non-temporary) records; works on temporary records only if the fields are SumIndexFields on the temp record's key.
- Prefer the simpler "real table" approach when the table already exists in the DB — no need for the complexity of `SourceTableTemporary`.

## Related TMs / References

- TM_44: Dialog/Page.RunModal inside write transaction (separate pattern)
- TM_34: AL Init() vs Clear() for AutoIncrement
- BC Docs: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-temporary-tables
