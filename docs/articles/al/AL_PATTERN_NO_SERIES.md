# AL No. Series Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, No. Series, Numbering, Sequential, OnInsert, GetNextNo, NoSeriesManagement, Document Numbering, Master Data, Identifier, NoSeriesMgt, PeekNextNo
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The No. Series system is the standard mechanism in Microsoft Dynamics 365 Business Central for generating sequential or alphanumeric identifiers for master records, documents, and transactions. Every customer, sales order, purchase invoice, and similar entity typically receives its number through this engine.

The pattern governs how AL developers plug into that engine: which table fields to declare, which codeunit to call (modern vs. legacy), and how to handle manual entry overrides.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Business Central entities require unique, user-configurable identifiers that:

- Follow controlled numbering sequences (e.g., CUST-0001 through CUST-9999)
- Support date-driven period resets (e.g., fiscal year numbering)
- Allow — or explicitly prohibit — manual number entry
- Track allocation history for audit and compliance purposes
- Warn before a series is exhausted

Without a standardized approach, each table implements its own numbering logic, producing inconsistent behavior, duplicate numbers, and no central configuration point.

### When Does This Problem Occur?

Any time a new table is introduced for:

- Master data entities (customers, vendors, items, fixed assets)
- Document headers (sales orders, purchase invoices, transfer orders)
- Any record requiring a unique, user-visible identifier that may need to be configured without a developer

### Impact Without the Pattern

- Duplicated numbering logic scattered across tables — no single configuration point
- No support for user-defined number formats or ranges
- Missing audit trail of which numbers were allocated and when
- Inability to comply with jurisdictions that prohibit gaps in document numbering sequences

______________________________________________________________________

## When to Use

- Master data entities that require unique identifiers visible to end users (customers, vendors, items)
- Document headers that need sequential numbering (sales orders, purchase invoices, shipments)
- Scenarios where manual number assignment must be explicitly permitted or prohibited
- Situations requiring audit trails of number allocation history
- Entities that may need region-specific gap management for compliance

______________________________________________________________________

## When NOT to Use

- **Permanent entry numbering** — ledger entry `Entry No.` fields use auto-increment integers managed by the platform, not No. Series
- **Mutable working line data** — journal lines and document lines use line numbers that are local and not globally unique; No. Series adds no value there
- **Internal technical keys** — surrogate keys managed solely by the application layer do not need user-configurable number formats
- **Scenarios without reuse control** — if numbers are never displayed to users and gap compliance is irrelevant, No. Series adds overhead with no return

______________________________________________________________________

## The Pattern

### Required Table Fields

Every table using No. Series must declare exactly two fields:

| Field        | Type       | Notes                                                                                         |
| ------------ | ---------- | --------------------------------------------------------------------------------------------- |
| `No.`        | `Code[20]` | Typically the primary key; receives the generated number                                      |
| `No. Series` | `Code[20]` | Non-editable; stores which series assigned this number; `TableRelation` to `No. Series` table |

```al
field(1; "No."; Code[20])
{
    Caption = 'No.';
}
field(10; "No. Series"; Code[20])
{
    Caption = 'No. Series';
    Editable = false;
    TableRelation = "No. Series";
}
```

### Core Platform Tables

| Table ID | Name                    | Role                                                           |
| -------- | ----------------------- | -------------------------------------------------------------- |
| 308      | No. Series              | Series header — name, default next number                      |
| 309      | No. Series Line         | Date-range lines within a series — start/end number, increment |
| 310      | No. Series Relationship | Links related series so users can choose between them          |

### Setup Table Convention

Each functional area has a setup table (e.g., `Sales & Receivables Setup`, `Purchases & Payables Setup`) that holds one `Code[20]` field per entity type, pointing to the configured No. Series. The `OnInsert` trigger reads the setup table to find the correct series.

### Modern API (BC v24+)

Use `Codeunit "No. Series"` (the new simplified API) for all new development:

```al
trigger OnInsert()
var
    NoSeries: Codeunit "No. Series";
begin
    if "No." = '' then begin
        MySetup.Get();
        MySetup.TestField("Document Nos.");
        "No. Series" := MySetup."Document Nos.";
        "No." := NoSeries.GetNextNo("No. Series");
    end;
end;
```

Key points:

- `GetNextNo` consumes the next number (increments the series counter)
- Assign the series code to the `"No. Series"` field so the record records which series issued its number
- `TestField` raises an error with a user-friendly message if the setup field is blank

### Legacy API (Pre-v24)

Use `Codeunit NoSeriesManagement` (Object ID 396) only when targeting BC versions before v24:

```al
trigger OnInsert()
var
    NoSeriesMgt: Codeunit NoSeriesManagement;
begin
    if "No." = '' then begin
        SalesSetup.Get();
        SalesSetup.TestField("Customer Nos.");
        NoSeriesMgt.InitSeries(
            SalesSetup."Customer Nos.",
            xRec."No. Series",
            0D,
            "No.",
            "No. Series");
    end;
end;
```

`InitSeries` takes five parameters: new series code, previous series code (from `xRec`), effective date (pass `0D` for today), output number variable, and output series variable.

### Manual Override Handling (OnValidate)

When the user types a number directly into the `No.` field, the `OnValidate` trigger must:

1. Detect that the number changed (compare to `xRec."No."`)
1. Verify the configured series allows manual entry
1. Clear `"No. Series"` — a manually entered number is not series-managed

```al
trigger OnValidate()
var
    NoSeries: Codeunit "No. Series";
begin
    if "No." <> xRec."No." then begin
        MySetup.Get();
        NoSeries.TestManual(MySetup."Document Nos.");
        "No. Series" := '';
    end;
end;
```

If the series does not permit manual entry, `TestManual` raises an error before the assignment occurs.

### Peeking Without Consuming (Journal Pattern)

Journal lines must display the next document number before the user posts — but must not consume it until posting. Use `PeekNextNo` (modern) or `TryGetNextNo` (legacy):

**Modern:**

```al
if GenJnlBatch."No. Series" <> '' then
    "Document No." := NoSeries.PeekNextNo(GenJnlBatch."No. Series", "Posting Date");
```

**Legacy:**

```al
if GenJnlBatch."No. Series" <> '' then
    "Document No." := NoSeriesMgt.TryGetNextNo(
        GenJnlBatch."No. Series",
        "Posting Date");
```

`PeekNextNo` / `TryGetNextNo` read the next number without advancing the counter. The actual `GetNextNo` call happens during posting.

### Modern vs. Legacy API Comparison

| Aspect                 | Legacy (`NoSeriesManagement`)        | Modern (`Codeunit "No. Series"`) |
| ---------------------- | ------------------------------------ | -------------------------------- |
| Assign next number     | `InitSeries` (5 parameters)          | `GetNextNo` (1–2 parameters)     |
| Peek without consuming | `TryGetNextNo`                       | `PeekNextNo`                     |
| Test manual entry      | `TestManual` (via series management) | `TestManual`                     |
| Select related series  | `SelectSeries`                       | `AreRelated`                     |
| BC version support     | All versions                         | v24+                             |

### Version Compatibility

For extensions targeting both BC v23 and v24+, use conditional compilation:

```al
#if BC24OrLater
    "No." := NoSeries.GetNextNo("No. Series");
#else
    NoSeriesMgt.InitSeries(
        MySetup."Document Nos.",
        xRec."No. Series",
        0D,
        "No.",
        "No. Series");
#endif
```

Use a `preprocessorSymbols` entry in `app.json` to define the version gate symbol.

______________________________________________________________________

## Example

### Complete Table with No. Series (Modern API)

```al
table 50200 "Service Request"
{
    Caption = 'Service Request';
    DataClassification = CustomerContent;

    fields
    {
        field(1; "No."; Code[20])
        {
            Caption = 'No.';

            trigger OnValidate()
            var
                NoSeries: Codeunit "No. Series";
            begin
                if "No." <> xRec."No." then begin
                    ServiceMgtSetup.Get();
                    NoSeries.TestManual(ServiceMgtSetup."Service Request Nos.");
                    "No. Series" := '';
                end;
            end;
        }
        field(2; "No. Series"; Code[20])
        {
            Caption = 'No. Series';
            Editable = false;
            TableRelation = "No. Series";
        }
        field(3; Description; Text[100])
        {
            Caption = 'Description';
        }
    }

    keys
    {
        key(PK; "No.") { Clustered = true; }
    }

    var
        ServiceMgtSetup: Record "Service Mgt. Setup";

    trigger OnInsert()
    var
        NoSeries: Codeunit "No. Series";
    begin
        if "No." = '' then begin
            ServiceMgtSetup.Get();
            ServiceMgtSetup.TestField("Service Request Nos.");
            "No. Series" := ServiceMgtSetup."Service Request Nos.";
            "No." := NoSeries.GetNextNo("No. Series");
        end;
    end;
}
```

### Setup Table Field

```al
field(50; "Service Request Nos."; Code[20])
{
    Caption = 'Service Request Nos.';
    TableRelation = "No. Series";
}
```

### Page Field Visibility

On the card page, the `No.` field should be hidden when it is assigned automatically but visible for manual entry when the series allows it:

```al
field("No."; Rec."No.")
{
    ApplicationArea = All;
    Importance = Standard;
    Visible = DocNoVisible;
    ToolTip = 'Specifies the number of the service request.';
}
```

Set `DocNoVisible` in `OnOpenPage` by checking whether the series allows manual entry — a common pattern in standard BC pages.

______________________________________________________________________

## Benefits

| Benefit                       | Description                                                                                    |
| ----------------------------- | ---------------------------------------------------------------------------------------------- |
| **Centralized configuration** | Administrators configure number formats in one place (No. Series page) — no code change needed |
| **User-defined formats**      | Supports prefix, suffix, and length customization per series                                   |
| **Allocation history**        | The `No. Series Line` table tracks last number used and date — full audit trail                |
| **Compliance**                | Gap-tracking modes support jurisdictions that prohibit gaps in sequential document numbering   |
| **Related series**            | `No. Series Relationship` lets users choose between related series at runtime                  |
| **Exhaustion warnings**       | The engine warns before a series runs out of numbers                                           |

______________________________________________________________________

## Reference Objects

| Object                    | ID              | Role                                |
| ------------------------- | --------------- | ----------------------------------- |
| `No. Series`              | Table 308       | Series header                       |
| `No. Series Line`         | Table 309       | Date-range lines with number ranges |
| `No. Series Relationship` | Table 310       | Related series linkage              |
| `NoSeriesManagement`      | Codeunit 396    | Legacy API (pre-v24)                |
| `No. Series`              | Codeunit (v24+) | Modern simplified API               |
| No. Series                | Page 456        | Series configuration UI             |
| No. Series Lines          | Page 457        | Lines configuration UI              |
| No. Series Relationships  | Page 458        | Relationships UI                    |
| No. Series List           | Page 571        | Series list                         |

______________________________________________________________________

## Related Articles

- `AL_OBJECT_ID_RANGE_MANAGEMENT.md` — object ID range management and numbering concepts for AL extensions
- `AL_PATTERN_EVENT_BRIDGE.md` — event bridge pattern; the No. Series `OnInsert` trigger is a common location for integration event publishers
- `AL_PATTERN_TEMPLATE_METHOD.md` — template method pattern; often used to wrap No. Series initialization in a shared base procedure
