# AL Extension Objects Guide

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, Extension Objects, TableExtension, PageExtension, ReportExtension, EnumExtension, extensible, customization, table fields, page layout
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Extension objects add fields, triggers, layout, actions, and values to existing BC objects without modifying the originals. The base object must have `Extensible = true` (the default for most standard objects).

______________________________________________________________________

## TableExtension

Adds fields, keys, field groups, and triggers to an existing table.

```al
tableextension 50100 "Customer Ext" extends Customer
{
    fields
    {
        field(50100; "Preferred Delivery Method"; Enum "Delivery Method")
        {
            DataClassification = CustomerContent;
            Caption = 'Preferred Delivery Method';
        }
        field(50101; "Loyalty Points"; Integer)
        {
            DataClassification = CustomerContent;
            Caption = 'Loyalty Points';
            MinValue = 0;
        }
    }

    keys
    {
        key(LoyaltyIdx; "Loyalty Points") { }
    }

    trigger OnBeforeDelete()
    begin
        // Runs before the base table's OnDelete trigger
    end;

    procedure GetLoyaltyTier(): Text
    begin
        if Rec."Loyalty Points" >= 1000 then
            exit('Gold')
        else if Rec."Loyalty Points" >= 500 then
            exit('Silver')
        else
            exit('Bronze');
    end;
}
```

### TableExtension Rules

- Field IDs must be in your app's licensed range (defined in `app.json`).
- Maximum field name length: 30 characters.
- Cannot add a field with `NotBlank = true` to a table that already has data (no default value to fill existing rows).
- Cannot remove fields from a table extension once deployed — BC cannot remove data.
- Cannot modify existing field properties (type, length) — only add new fields.
- Trigger extensions run **after** the base table's trigger unless the trigger fires `before` events.
- Use `DataClassification` on every new field — required for GDPR compliance and AppSource.

______________________________________________________________________

## PageExtension

Adds fields, groups, actions, and views to an existing page.

```al
pageextension 50100 "Customer Card Ext" extends "Customer Card"
{
    layout
    {
        // Add field after an existing field
        addafter(Name)
        {
            field("Preferred Delivery Method"; Rec."Preferred Delivery Method")
            {
                ApplicationArea = All;
                ToolTip = 'Specifies the customer''s preferred delivery method.';
            }
        }

        // Add a group after an existing group
        addafter(General)
        {
            group(Loyalty)
            {
                Caption = 'Loyalty';
                field("Loyalty Points"; Rec."Loyalty Points")
                {
                    ApplicationArea = All;
                    ToolTip = 'Specifies the number of loyalty points earned.';
                }
            }
        }

        // Modify an existing control (change caption, tooltip, etc.)
        modify("Phone No.")
        {
            ToolTip = 'Specifies the customer''s phone number (required).';
        }
    }

    actions
    {
        addlast(processing)
        {
            action(AwardPoints)
            {
                ApplicationArea = All;
                Caption = 'Award Points';
                Image = Medal;
                ToolTip = 'Manually award loyalty points to the customer.';

                trigger OnAction()
                begin
                    Rec."Loyalty Points" += 100;
                    Rec.Modify(true);
                end;
            }
        }
    }

    trigger OnAfterGetRecord()
    begin
        // Runs after the base page's OnAfterGetRecord
    end;
}
```

### Layout Placement Keywords

| Keyword                    | Meaning                                                  |
| -------------------------- | -------------------------------------------------------- |
| `addafter(anchor)`         | Insert after the named control                           |
| `addbefore(anchor)`        | Insert before the named control                          |
| `addfirst(group)`          | Insert first inside the named group                      |
| `addlast(group)`           | Insert last inside the named group (or area for actions) |
| `modify(name)`             | Change properties of an existing control                 |
| `movebefore(what; anchor)` | Move an existing control before another                  |
| `moveafter(what; anchor)`  | Move an existing control after another                   |

### Action Areas

| Area         | Meaning                       |
| ------------ | ----------------------------- |
| `processing` | Main processing actions group |
| `reporting`  | Report actions                |
| `navigation` | Navigation actions            |
| `creation`   | New document actions          |
| `category_`  | Custom action group           |

______________________________________________________________________

## ReportExtension

Adds data items, columns, layouts, and request page controls to an existing report.

```al
reportextension 50100 "Customer Report Ext" extends "Customer - List"
{
    dataset
    {
        add(Customer)
        {
            column(LoyaltyPoints; "Loyalty Points") { }
        }
    }

    rendering
    {
        layout(ExcelLayout)
        {
            Type = Excel;
            LayoutFile = 'CustomerListExt.xlsx';
        }
    }

    requestpage
    {
        layout
        {
            addafter(CustFilter)
            {
                field(MinLoyalty; MinLoyaltyFilter)
                {
                    ApplicationArea = All;
                    Caption = 'Min. Loyalty Points';
                }
            }
        }
    }

    var
        MinLoyaltyFilter: Integer;
}
```

______________________________________________________________________

## EnumExtension

Adds new values to an `Extensible` enum.

```al
enumextension 50100 "Delivery Method Ext" extends "Delivery Method"
{
    value(50100; Drone)
    {
        Caption = 'Drone Delivery';
    }
    value(50101; Locker)
    {
        Caption = 'Smart Locker';
    }
}
```

### EnumExtension Rules

- The target enum must have `Extensible = true`.
- Value IDs must be in your app's licensed range.
- Cannot remove or reorder existing values.
- Extended enum values are available everywhere the base enum is used.

______________________________________________________________________

## Naming Conventions

| Object         | Max name length | Convention                                         |
| -------------- | --------------- | -------------------------------------------------- |
| TableExtension | 30 chars        | `"<Table Name> Ext"` or `"<Table Name> <Feature>"` |
| PageExtension  | 30 chars        | `"<Page Name> Ext"` or feature-specific            |
| Field name     | 30 chars        | Descriptive; include app prefix for AppSource      |
| Action name    | 30 chars        | PascalCase; no spaces                              |

For AppSource apps, prefix all field, action, and object names with your publisher prefix (e.g., `ABC`) to avoid conflicts: `"ABC Preferred Delivery"`.

______________________________________________________________________

## Extensible Property

The base object must have `Extensible = true`. Check with:

```al
table 50100 MyTable
{
    Extensible = false;   // this table CANNOT be extended by other apps
}
```

Most standard BC tables and pages are extensible by default. Custom tables default to `Extensible = true`. Set `Extensible = false` on internal tables that should not be extended by other apps.

______________________________________________________________________

## Key Rules

| Rule                          | Detail                                                                                           |
| ----------------------------- | ------------------------------------------------------------------------------------------------ |
| Field IDs in range            | Must be within your app's `app.json` ID range                                                    |
| `DataClassification` required | Every new field must have it (GDPR + AppSource requirement)                                      |
| Cannot remove deployed fields | Once deployed, fields cannot be deleted from a table extension                                   |
| Cannot add `NotBlank` fields  | No existing row has a value for the new field — use `InitValue` instead                          |
| AppSource prefix              | All objects/fields must be prefixed with publisher prefix in AppSource apps                      |
| `modify` on base controls     | Can only change properties (Caption, ToolTip, Visible, Editable) — cannot change the bound field |
| `Extensible = true` required  | Target object must allow extensions                                                              |
