# TM #27: ToolTip Belongs on Table Fields, Not Page Controls (Feb 27, 2026)

## 🚨 Problem

Added ToolTip to page field controls instead of table field definitions. Since BC runtime 13.0, ToolTip on table fields propagates to all page controls automatically — defining on pages creates duplicates.

## 🔍 Root Cause

- Didn't know about runtime 13.0 change
- Old AL examples (pre-13.0) show ToolTip on page fields
- Assumed ToolTip was a page-level property only

## ✅ Solution

Define ToolTip on **table fields** (single source of truth). Page **actions** still get their own ToolTip (they don't reference table fields).

## ✅ DO's

1. **ToolTip on table fields** — propagates to all page controls referencing that field
1. **ToolTip on page actions** — actions don't inherit from tables
1. **Start with "Specifies"** — Microsoft convention
1. **Keep under 200 chars** — 1024 max, truncated with `...`
1. **Use code action** — Runtime 13.0 has a code action to migrate ToolTips from pages to tables

## ❌ DON'Ts

1. **DON'T add ToolTip on page field AND table field** — creates duplicate
1. **DON'T define ToolTip only on page** — won't apply to other pages using same table
1. **DON'T exceed 200 chars** — best practice (hard limit 1024)

## 📋 Pattern

```al
// ✅ TABLE field — define ToolTip HERE
field(1; "Customer No."; Code[20])
{
    Caption = 'Customer No.';
    DataClassification = CustomerContent;
    ToolTip = 'Specifies the customer number associated with this record.';
}

// ✅ PAGE action — define ToolTip HERE (no table to inherit from)
action(ViewDetails)
{
    Caption = 'View Details';
    ToolTip = 'Open the detailed view for the selected record.';
}

// ❌ PAGE field — DON'T add ToolTip here (comes from table)
field("Customer No."; Rec."Customer No.")
{
    // ToolTip inherited from table — don't duplicate
}
```

## 💰 Impact

Maintenance burden (duplicate ToolTips), inconsistency when updating one but not the other.

## 🔗 References

- [ToolTip Property](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-tooltip-property)
- Agnostic: `AL_TOOLTIP_PATTERN.md`
- Memory: `al_patterns/tooltip_and_notifications`
