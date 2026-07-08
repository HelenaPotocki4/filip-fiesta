# AL ToolTip Property — Best Practices (BC Runtime 13.0+)

## Key Rule

**Define ToolTip on TABLE fields, not on page controls.**

Since runtime 13.0, a ToolTip on a table field automatically propagates to all page controls that reference that field. This means you define it once and it works everywhere.

**Reference**: [ToolTip Property](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-tooltip-property)

## Where ToolTip Applies

| Applies To      | Valid?           | Notes                                                                     |
| --------------- | ---------------- | ------------------------------------------------------------------------- |
| **Table field** | ✅ Yes (PRIMARY) | Propagates to all page controls referencing this field                    |
| Page Field      | ✅ Yes (avoid)   | Redundant if table field already has ToolTip — use code action to migrate |
| Page Action     | ✅ Yes           | Actions don't reference table fields, so ToolTip is defined here          |
| Page Part       | ✅ Yes           | For FactBoxes and embedded parts                                          |
| Report Column   | ✅ Yes           | Runtime 1.0+                                                              |
| Query Column    | ✅ Yes           | Runtime 14.0+                                                             |

## Pattern

```al
// ✅ CORRECT — ToolTip on TABLE field (propagates to all pages)
table 50100 "My Table"
{
    fields
    {
        field(1; "Customer No."; Code[20])
        {
            Caption = 'Customer No.';
            DataClassification = CustomerContent;
            ToolTip = 'Specifies the customer number associated with this record.';
        }
    }
}

// ✅ CORRECT — ToolTip on page ACTION (no table field to reference)
page 50100 "My Page"
{
    actions
    {
        action(ViewDetails)
        {
            Caption = 'View Details';
            ToolTip = 'Open the detailed view for the selected record.';
            // ...
        }
    }
}

// ❌ WRONG — ToolTip on page FIELD (redundant, already on table)
page 50100 "My Page"
{
    layout
    {
        field("Customer No."; Rec."Customer No.")
        {
            ToolTip = 'Specifies the customer number...'; // REMOVE — comes from table
        }
    }
}
```

## ToolTip Parameters

```al
ToolTip = 'Specifies the reward level.', Locked = true, Comment = 'Do not translate.', MaxLength = 100;
```

| Parameter   | Type    | Purpose                                                          |
| ----------- | ------- | ---------------------------------------------------------------- |
| `Locked`    | Boolean | If `true`, ToolTip should not be translated                      |
| `Comment`   | Text    | Context for translators                                          |
| `MaxLength` | Integer | Max chars (default unlimited, recommended ≤200, hard limit 1024) |

## Guidelines

1. **Start with "Specifies"** — Microsoft convention for tooltip text
1. **Keep under 200 characters** — Best practice (1024 max, truncated with `...`)
1. **One definition** — Table field is the single source; remove duplicates from pages
1. **Actions always need ToolTip** — They can't inherit from tables
1. **Use code action** — Runtime 13.0 has a code action to migrate ToolTips from pages to tables

## BC Notification Scope (Related)

BC `Notification` data type only supports `NotificationScope::LocalScope`:

- **LocalScope**: Appears on the current page the user is working on (same user, same session)
- **GlobalScope**: "Not yet supported" by BC platform (would appear on any page, but still same user)
- **Neither is cross-user** — cannot notify a different user in a different session
- For cross-user alerts: use Role Center Cues, error log queries, or email

**Reference**: [Notifications in AL](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-notifications-developing)

## Discovered

- **Date**: 2026-02-27
- **Context**: Cash Register Error Handling Dashboard spec review
- **Applies to**: Any BC AL project using runtime 13.0+
