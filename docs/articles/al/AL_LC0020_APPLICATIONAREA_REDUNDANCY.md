# AL LinterCop LC0020 — Redundant ApplicationArea

**Doc Type**: AL Language

## Rule Summary

**LC0020**: `ApplicationArea matches the page-level ApplicationArea and can be removed.`

This fires when `ApplicationArea = All;` (or any other value) is declared on a **field or action control** inside a page that already declares the **same value at the page level**.

______________________________________________________________________

## Why It Fires

```al
// ❌ WRONG — page declares ApplicationArea = All, so field-level is redundant
page 90089 "My Page"
{
    ApplicationArea = All;   // ← page-level declaration

    layout
    {
        area(Content)
        {
            field(MyField; MyVar)
            {
                ApplicationArea = All;   // ← LC0020 fires here (redundant)
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(MyAction)
            {
                ApplicationArea = All;   // ← LC0020 fires here (redundant)
            }
        }
    }
}
```

```al
// ✅ CORRECT — remove ApplicationArea from fields/actions, keep only at page level
page 90089 "My Page"
{
    ApplicationArea = All;   // ← keep this

    layout
    {
        area(Content)
        {
            field(MyField; MyVar)
            {
                // No ApplicationArea here — inherits from page
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(MyAction)
            {
                // No ApplicationArea here — inherits from page
            }
        }
    }
}
```

______________________________________________________________________

## Inheritance Rule

| Object               | Inherits from                   |
| -------------------- | ------------------------------- |
| Field control        | Parent page `ApplicationArea`   |
| Action control       | Parent page `ApplicationArea`   |
| Page extension field | Extended page `ApplicationArea` |

______________________________________________________________________

## When to Keep Field/Action-Level ApplicationArea

Only keep it when the field or action has a **different** ApplicationArea than the page, e.g.:

```al
page 90000 "My Page"
{
    ApplicationArea = Basic;   // page default

    layout
    {
        area(Content)
        {
            field(AdvancedFld; MyVar)
            {
                ApplicationArea = Advanced;   // ✅ different — keep it
            }
        }
    }
}
```

______________________________________________________________________

## How to Find All Violations in a Project

Run a search for `ApplicationArea = All;` inside `.al` files, then check whether the parent page also declares `ApplicationArea = All;`.

Using LinterCop (ALCops VS Code extension or DLL with `/analyzer:` flag): violations surface as LC0020 errors with exact line numbers.

______________________________________________________________________

## Fix Pattern (Bulk)

In VS Code, use **Find in Files** to locate all field/action-level `ApplicationArea = All;` declarations, then manually verify the parent page has the same value and remove the redundant lines.

PowerShell search helper:

```powershell
# Find all AL files with more than one "ApplicationArea = All;" (page + at least one field)
Get-ChildItem "Be-Terna Retail\src" -Filter "*.al" -Recurse |
  Where-Object { (Get-Content $_.FullName | Select-String "ApplicationArea = All").Count -gt 1 }
```

______________________________________________________________________

## References

- [LinterCop LC0020](https://github.com/ALCops/BusinessCentral.LinterCop/wiki/LC0020)
- [AL ApplicationArea Property](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-applicationarea-property)
