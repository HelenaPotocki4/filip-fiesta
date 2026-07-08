# TM #55: AL Document Table Must Use No. Series Field as Primary Key (Not Entry No.)

**Date**: May 2026\
**Impact**: Entire Z-Report Header table must be refactored — wrong PK used since initial design. All callers, line table FK, and pages affected.

______________________________________________________________________

## Problem

The `Retail Z-Report Header-RetBET` table was designed with:

- Field 1: `Entry No.` (Integer, AutoIncrement) — set as **primary key**
- Field 2: `Report No.` (Code[20]) — from number series, secondary key only

This compiles and runs, but violates BC document table conventions and causes:

- Poor SQL performance (clustered index on an internal integer, but users filter/sort by `Report No.`)
- Non-standard `.Get()` calls — callers must use the hidden integer, not the visible document number
- Confusion: a "runtime bug fix" was previously committed to change `.Get("Report No.")` → `.Get("Entry No.")` — which was actually the correct symptom of a wrong design
- Any `TableRelation` pointing to `"Entry No."` is fragile and non-standard

______________________________________________________________________

## Root Cause

Developers from non-BC backgrounds (SQL, .NET) default to AutoIncrement integer PKs. This is correct for **ledger entry tables** (`G/L Entry`, `Cust. Ledger Entry`, `Item Ledger Entry`) but **wrong for document header tables**.

| Table type      | Correct PK                            | Example                           |
| --------------- | ------------------------------------- | --------------------------------- |
| Document header | `No.` / `Code[20]` from number series | `Sales Header`, `Purchase Header` |
| Posted document | `No.` / `Code[20]` from number series | `Sales Invoice Header`            |
| Ledger entry    | `Entry No.` (Integer, AutoIncrement)  | `G/L Entry`, `Cust. Ledger Entry` |

Z-Report is a **document** (user-facing, printed, referenced by users) → must use **document pattern**.

______________________________________________________________________

## Fix

1. **Header table**: Remove `Entry No.` field. Make `Report No.` (Code[20]) the sole primary key. Add `OnInsert` trigger with `NoSeries.GetNextNo(...)` to assign the number automatically.
1. **Line table**: Rename FK field `Z-Report Entry No.` (Integer) → `Z-Report No.` (Code[20]). Update `TableRelation` to point to the new PK. Update composite PK to `("Z-Report No.", "Line No.")`.
1. **All callers**: Replace `.Get(<entryNo>)` → `.Get(<reportNo>)` and `SetRange("Z-Report Entry No.", ...)` → `SetRange("Z-Report No.", ...)`.

______________________________________________________________________

## Correct Header Pattern

```al
table 90045 "Retail Z-Report Header-RetBET"
{
    DataClassification = CustomerContent;

    fields
    {
        field(1; "Report No."; Code[20])
        {
            DataClassification = CustomerContent;
            Caption = 'Report No.';
            TableRelation = "No. Series";
        }
        // ... other fields ...
    }

    keys
    {
        key(PK; "Report No.") { Clustered = true; }
        key(Key1; "Retail Location Code", "Cash Register No.", "Closing Date") { }
    }

    trigger OnInsert()
    var
        NoSeries: Codeunit "No. Series";
    begin
        if "Report No." = '' then
            "Report No." := NoSeries.GetNextNo(RetailSetup."Z-Report Nos.", Today(), true);
    end;
}
```

## Correct Line Pattern

```al
field(1; "Z-Report No."; Code[20])
{
    DataClassification = CustomerContent;
    Caption = 'Z-Report No.';
    TableRelation = "Retail Z-Report Header-RetBET"."Report No.";
}
```

______________________________________________________________________

## Detection Checklist

When reviewing any new table in AL, ask:

- [ ] Is this a **document** (user-facing, has a number series)? → PK must be the `No.`/`Code` field
- [ ] Is this a **ledger entry** (historical, never directly opened by document number)? → `Entry No.` (AutoIncrement) is correct
- [ ] Does the table have BOTH `Entry No.` AND a `No. Series` field? → This is the **anti-pattern** — refactor immediately

______________________________________________________________________

## Related

- **`AL_DOCUMENT_TABLE_PK_PATTERN.md`**: Agnostic instruction with full decision matrix
- `Be-Terna Retail/src/CashRegister/Tables/RetailZReportHeaderRetBET.Table.al` — table being refactored
- `Be-Terna Retail/src/CashRegister/Tables/RetailZReportLineRetBET.Table.al` — line table being refactored
- Microsoft standard: `Sales Header` (PK = `No.`), `G/L Entry` (PK = `Entry No.`)
