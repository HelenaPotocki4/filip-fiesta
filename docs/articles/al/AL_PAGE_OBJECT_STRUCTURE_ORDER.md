# AL Page Object — Required Structure Order

**Doc Type**: AL Language

## The Rule

In AL `page` objects, sections and triggers MUST appear in this exact order:

```al
page 90001 "My Page"
{
    // 1. Page properties (Caption, PageType, SourceTable, etc.)
    Caption = 'My Page';
    PageType = Card;
    SourceTable = "My Table-BET";

    // 2. layout block
    layout
    {
        area(content)
        {
            ...
        }
    }

    // 3. actions block
    actions
    {
        area(Processing)
        {
            ...
        }
    }

    // 4. Page triggers (AFTER actions)
    trigger OnOpenPage()
    begin
        ...
    end;

    trigger OnAfterGetCurrRecord()
    begin
        ...
    end;

    // 5. var section (AFTER triggers)
    var
        MyBoolean: Boolean;

    // 6. local procedures (AFTER var)
    local procedure MyHelper()
    begin
        ...
    end;
}
```

## ❌ WRONG — Triggers Before Actions

```al
    }  // end of layout

    trigger OnOpenPage()  // ❌ SYNTAX ERROR — before actions block
    begin
        ...
    end;

    var
        ShowField: Boolean;  // ❌ SYNTAX ERROR — before actions block

    actions
    {
        ...
    }
}
```

**Error produced**: `error AL0104: Syntax error, '}' expected` and `error AL0198: Expected one of the application object keywords`

## Common Mistake

When adding a trigger or `var` to an existing page that previously had no triggers/var, it's easy to place them between `layout` and `actions`. This compiles in some languages but is **invalid AL syntax**.

## OnAfterGetRecord vs OnAfterGetCurrRecord

| Trigger                | Use on     | When fires                               |
| ---------------------- | ---------- | ---------------------------------------- |
| `OnAfterGetRecord`     | Any page   | After each DB read                       |
| `OnAfterGetCurrRecord` | Card pages | When current record changes (navigation) |

For Card pages showing a single record: prefer `OnAfterGetCurrRecord` for UI refresh logic (notifications, editable flags). Both can coexist if needed.

## List Pages: Use OnOpenPage for One-Time Setup

For `PageType = List` pages, `OnAfterGetCurrRecord` fires per row (expensive for setup logic). Use `OnOpenPage` for one-time initialization like reading Retail Setup:

```al
trigger OnOpenPage()
var
    RetailSetup: Record "Retail Setup-BET";
begin
    RetailSetup.SetLoadFields("Invoice Numbering");
    if RetailSetup.Get() then
        ShowOrdinalNo := RetailSetup."Invoice Numbering" = RetailSetup."Invoice Numbering"::CashRegister;
end;
```
