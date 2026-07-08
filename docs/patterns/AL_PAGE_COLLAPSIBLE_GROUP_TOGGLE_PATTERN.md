# AL Page Collapsible Group Toggle Pattern

## Problem

On scanner-driven POS pages, groups with editable fields cause the cursor to jump to
those fields when the user presses Enter. This disrupts barcode scanning workflow where
Enter should advance to the next scan input, not a text field in a secondary group.

## Solution

Use a toggle pattern: a Label field with `OnDrillDown` that shows/hides an inner data group.
Fields are only visible (and focusable) when the user explicitly clicks the toggle.

## Pattern

```al
group(MySection)
{
    Caption = 'My Section';

    field(EditMySectionLabel; EditMySectionLabel)
    {
        ShowCaption = false;
        ApplicationArea = All;
        ToolTip = 'Click to toggle editing of section fields.';

        trigger OnDrillDown()
        begin
            EditMySection := not EditMySection;
        end;
    }

    group(MySectionData)
    {
        ShowCaption = false;
        Visible = EditMySection;
        Editable = EditMySection;

        field("Field 1"; Rec."Field 1")
        {
            ApplicationArea = All;
            ToolTip = 'Specifies...';
        }
        field("Field 2"; Rec."Field 2")
        {
            ApplicationArea = All;
            ToolTip = 'Specifies...';
        }
    }
}
```

### Variables

```al
var
    EditMySectionLabel: Label 'Edit My Section';
    EditMySection: Boolean;
```

## Key Properties

| Property                   | Where        | Purpose                               |
| -------------------------- | ------------ | ------------------------------------- |
| `ShowCaption = false`      | Toggle field | Label IS the caption — no extra label |
| `Visible = EditMySection`  | Inner group  | Hidden until user clicks toggle       |
| `Editable = EditMySection` | Inner group  | Fields not editable when collapsed    |

## When to Use

- ✅ Scanner-driven POS pages (Retail Invoice, Credit Memo, etc.)
- ✅ Secondary data groups that aren't needed on every transaction
- ✅ Any page where Enter-key navigation must stay on primary input fields
- ❌ Primary data (item lines, amounts) — always visible
- ❌ Setup/admin pages — no scanner concern

## Real Examples in BE-terna Retail

All on `Retail Cr. Memo` page (90033):

| Group         | Toggle Label            | Toggle Boolean     |
| ------------- | ----------------------- | ------------------ |
| B2B           | `EditB2BLabel`          | `EditB2B`          |
| Loyalty       | `EditLoyaltyLabel`      | `EditLoyalty`      |
| Return Policy | `EditReturnPolicyLabel` | `EditReturnPolicy` |

## Naming Convention

- Label variable: `Edit{GroupName}Label` — type `Label`, value `'Edit {Group Name}'`
- Boolean variable: `Edit{GroupName}` — controls visibility/editability
- Inner group: `{GroupName}Data` — contains the actual fields

## Architectural Rule

> **All non-primary data groups on scanner-driven POS pages MUST use this toggle pattern.**
> Leaving groups always-visible with editable fields breaks scanner workflow.
