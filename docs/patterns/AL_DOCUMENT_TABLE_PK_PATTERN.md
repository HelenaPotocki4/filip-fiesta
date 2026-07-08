# AL Document Table Primary Key Pattern

## Rule

**Document tables MUST use the No. Series field (`Code[20]`) as the primary key.**\
**Ledger entry tables MUST use `Entry No.` (Integer, AutoIncrement) as the primary key.**\
**NEVER mix both in the same table.**

______________________________________________________________________

## Decision Matrix

| Table type           | PK type                        | AutoIncrement | No. Series | Example                                                |
| -------------------- | ------------------------------ | ------------- | ---------- | ------------------------------------------------------ |
| Document header      | `Code[20]` (e.g. `No.`)        | ❌            | ✅         | `Sales Header`, `Purchase Header`                      |
| Posted document      | `Code[20]` (e.g. `No.`)        | ❌            | ✅         | `Sales Invoice Header`                                 |
| Z-Report / EOD       | `Code[20]` (e.g. `Report No.`) | ❌            | ✅         | **Use this pattern**                                   |
| Ledger entry         | Integer (`Entry No.`)          | ✅            | ❌         | `G/L Entry`, `Cust. Ledger Entry`, `Item Ledger Entry` |
| Shift/Session buffer | Integer (`Entry No.`)          | ✅            | ❌         | Acceptable for internal buffers                        |

**If you see both `Entry No.` (AutoIncrement) AND a `No. Series` number field in the same table → Anti-pattern. Refactor.**

______________________________________________________________________

## Why This Matters

1. **SQL Performance**: The clustered index is the PK. If users always filter by `Report No.` but the clustered index is on `Entry No.`, every query does an index scan.
1. **Standard `.Get()` calls**: Code should read `ZReportHeader.Get("Report No.")` — natural and obvious. With the anti-pattern, callers must track and use a hidden integer.
1. **TableRelation integrity**: Other tables that reference a document number should point to `"Report No."`, not `"Entry No."`.
1. **Discoverability**: BC users search and reference documents by their document number, never by an internal integer.

______________________________________________________________________

## Correct Document Header Pattern

```al
table 90045 "My Document Header-RetBET"
{
    DataClassification = CustomerContent;

    fields
    {
        field(1; "No."; Code[20])
        {
            DataClassification = CustomerContent;
            Caption = 'No.';
        }
        field(2; "No. Series"; Code[20])
        {
            DataClassification = CustomerContent;
            Caption = 'No. Series';
            TableRelation = "No. Series";
        }
        // ... business fields ...
    }

    keys
    {
        key(PK; "No.") { Clustered = true; }
    }

    trigger OnInsert()
    var
        NoSeries: Codeunit "No. Series";
    begin
        if "No." = '' then begin
            MySetup.Get();
            "No." := NoSeries.GetNextNo(MySetup."Document Nos.", Today(), true);
            "No. Series" := MySetup."Document Nos.";
        end;
    end;
}
```

## Correct Ledger Entry Pattern

```al
table 90046 "My Ledger Entry-RetBET"
{
    DataClassification = CustomerContent;

    fields
    {
        field(1; "Entry No."; Integer)
        {
            DataClassification = CustomerContent;
            Caption = 'Entry No.';
            AutoIncrement = true;
        }
        field(2; "Document No."; Code[20])    // FK reference to document — NOT the PK
        {
            DataClassification = CustomerContent;
            Caption = 'Document No.';
            TableRelation = "My Document Header-RetBET"."No.";
        }
        // ... ledger fields ...
    }

    keys
    {
        key(PK; "Entry No.") { Clustered = true; }
        key(Key1; "Document No.") { }         // secondary index for lookup
    }
    // No OnInsert needed — AutoIncrement handles PK
}
```

______________________________________________________________________

## Document Line Table Pattern

Lines reference the header by the document number (Code[20]), not by Entry No.:

```al
table 90047 "My Document Line-RetBET"
{
    fields
    {
        field(1; "Document No."; Code[20])
        {
            DataClassification = CustomerContent;
            Caption = 'Document No.';
            TableRelation = "My Document Header-RetBET"."No.";
        }
        field(2; "Line No."; Integer)
        {
            DataClassification = CustomerContent;
            Caption = 'Line No.';
        }
        // ... line fields ...
    }

    keys
    {
        key(PK; "Document No.", "Line No.") { Clustered = true; }
    }
}
```

______________________________________________________________________

## Anti-Pattern to Avoid

```al
// ❌ WRONG — Entry No. as PK on a document table
table 90045 "My Document Header-RetBET"
{
    fields
    {
        field(1; "Entry No."; Integer) { AutoIncrement = true; }  // ← WRONG for documents
        field(2; "Report No."; Code[20]) { }                       // ← should be PK
    }
    keys
    {
        key(PK; "Entry No.") { Clustered = true; }  // ← WRONG clustered index
        key(Key1; "Report No.") { }                  // ← should be the PK
    }
}
```

**This looks harmless but causes:**

- Poor query performance for all user-facing lookups
- Non-intuitive `.Get()` calls using a hidden integer
- Confusion between document tables and ledger entry tables

______________________________________________________________________

## Quick Identification Test

When reviewing any table, ask 3 questions:

1. **Do users reference this by a document number (Code)?** → PK = Code[20]
1. **Is this purely a historical audit trail/ledger?** → PK = Entry No. (Integer, AutoIncrement)
1. **Does the table have BOTH an AutoIncrement Integer AND a No. Series code?** → **Anti-pattern — fix it**

______________________________________________________________________

## BC Standard References

| Standard table              | PK          | Type     |
| --------------------------- | ----------- | -------- |
| `Sales Header`              | `No.`       | Code[20] |
| `Purchase Header`           | `No.`       | Code[20] |
| `Sales Invoice Header`      | `No.`       | Code[20] |
| `Bank Account Ledger Entry` | `Entry No.` | Integer  |
| `G/L Entry`                 | `Entry No.` | Integer  |
| `Item Ledger Entry`         | `Entry No.` | Integer  |
| `Cust. Ledger Entry`        | `Entry No.` | Integer  |

______________________________________________________________________

## Related

- **TM #55**: `docs/teachable-moments/TM_55_AL_DOCUMENT_TABLE_PK_NOSERIES_PATTERN_CONCISE.md`
- `AL_OBJECT_ID_RANGE_MANAGEMENT.md` — Object ID conventions
- `AL_INIT_VS_CLEAR_AUTOINCREMENT_PATTERN.md` — AutoIncrement behavior
