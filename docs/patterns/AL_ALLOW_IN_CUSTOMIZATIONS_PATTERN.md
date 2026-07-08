# AL AllowInCustomizations Property Pattern

**Source**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-allowincustomizations-property\
**Runtime**: 16.0+

## What It Does

Controls whether a table field can be added to pages via personalization/customization, and whether it can be made editable.

## Applies To

✅ `Table` (sets default for all fields in the table/extension)\
✅ `Table field` (overrides table-level setting per field)\
❌ NOT on page field controls

## Values

| Value            | Personalizable                            | Editable |
| ---------------- | ----------------------------------------- | -------- |
| `ToBeClassified` | ✅ Yes (default)                          | ❌ No    |
| `AsReadOnly`     | ✅ Yes                                    | ❌ No    |
| `AsReadWrite`    | ✅ Yes                                    | ✅ Yes   |
| `Never`          | ❌ No                                     | ❌ No    |
| `Always`         | ⚠️ Deprecated — behaves like `AsReadOnly` | ❌ No    |

## Analyzer Warning

When a table field has `Visible = false` on every page it appears on (or no page at all), the AL analyzer warns:

> *Field 'FieldName' is not exposed on any page and should explicitly define AllowInCustomizations.*

Fix: set `AllowInCustomizations` on the **table field**, not the page control.

## Correct Pattern

```al
// ✅ TABLE field — correct location
field(2; "Payment Method Code"; Code[10])
{
    Caption = 'Payment Method Code';
    AllowInCustomizations = AsReadWrite;  // users can add and edit via personalization
}

// ✅ Page control — just Visible = false, nothing else needed
field("Payment Method Code"; Rec."Payment Method Code")
{
    Visible = false;
}
```

## Decision Guide

| Scenario                                             | Value                                     |
| ---------------------------------------------------- | ----------------------------------------- |
| Setup/reference field users may want to see and edit | `AsReadWrite`                             |
| Computed or system field — read-only by nature       | `AsReadOnly`                              |
| Sensitive / internal field (keys, internal codes)    | `Never`                                   |
| Not yet decided                                      | `ToBeClassified` (but fix before release) |

## Common Mistakes

❌ `AllowInCustomizations = Always;` on a **page** field control — wrong object type, deprecated value\
❌ `AllowInCustomizations = Always;` on a table field — deprecated, use `AsReadWrite` instead\
✅ `AllowInCustomizations = AsReadWrite;` on the **table field** definition

## Table-Level Default

Set at table level to apply to all fields, then override per field:

```al
tableextension 50100 MyExtension extends Customer
{
    AllowInCustomizations = AsReadWrite;  // default for all fields below

    fields
    {
        field(1; MyField; Integer) { }  // inherits AsReadWrite
        field(2; MySensitiveField; Integer)
        {
            AllowInCustomizations = Never;  // override for this field
        }
    }
}
```
