# AL CardPart Multi-Column Layout Patterns

**Doc Type**: AL Language

**Language**: AL (Business Central)\
**Applies to**: PageType = CardPart, Part pages in Role Centers

______________________________________________________________________

## Core Rule

`GridLayout = Rows` is **NOT supported in BC web client**.
BC silently ignores it — field positions become unpredictable.

**The correct native approach: multiple `group` controls at the same level.**

______________________________________________________________________

## Layout Decision Matrix

| Goal                              | Approach                                  | Supported                         |
| --------------------------------- | ----------------------------------------- | --------------------------------- |
| Fields side by side (2 columns)   | Two `group` blocks at same level          | ✅ Web                            |
| Fields in rows within a group     | `grid(GridLayout = Columns)` inside group | ✅ Web                            |
| Fields stacked in a single column | One `group` (default)                     | ✅ Web                            |
| Fields in rows (horizontal)       | `GridLayout = Rows`                       | ❌ Web only (Dynamics NAV legacy) |
| Read-only matrix/table            | `fixed` control                           | ✅ Web                            |
| Activity tiles with color         | `cuegroup`                                | ✅ Web                            |

______________________________________________________________________

## Pattern 1: Two-Column Status Card

```al
area(Content)
{
    group(LeftGroup)
    {
        Caption = 'Left';
        ShowCaption = false;
        field(Field1; Var1) { Caption = 'Label 1'; Editable = false; }
        field(Field2; Var2) { ShowCaption = false; Editable = false; }
    }
    group(RightGroup)
    {
        Caption = 'Right';
        ShowCaption = false;
        field(Field3; Var3) { Caption = 'Label 3'; Editable = false; }
        field(Field4; Var4) { Caption = 'Status'; StyleExpr = StatusStyle; Editable = false; }
    }
}
```

Result: Two-column card, 2 rows per column. `StyleExpr` works in both groups.

______________________________________________________________________

## Pattern 2: Intra-Column Control with GridLayout=Columns

```al
group(RightGroup)
{
    ShowCaption = false;
    grid(RightGrid)
    {
        GridLayout = Columns;   // ✅ OK — Columns is supported
        field(Field3; Var3) { ... }
        field(Field4; Var4) { ... }
    }
}
```

______________________________________________________________________

## Pattern 3: RoleCenter Limitation

`PageType = RoleCenter` cannot have ANY triggers (AL0378):

- No `OnOpenPage`, `OnAfterGetCurrRecord`, or `trigger OnAction()`
- Dynamic action visibility on Role Centers is **impossible** natively
- Solution: Use a `CardPart` sub-page (which CAN have triggers) for dynamic UI

______________________________________________________________________

## Anti-Patterns

```al
// ❌ WRONG — GridLayout=Rows silently ignored in web client
grid(StatusGrid)
{
    GridLayout = Rows;   // Does NOTHING in web client
    field(...) {}
    field(...) {}
}

// ❌ WRONG — All fields in one group = single column, all fields stacked
group(AllInOne)
{
    field(Store; ...) {}
    field(StoreName; ...) {}
    field(Register; ...) {}
    field(Status; ...) {}    // All stack vertically, hard to read
}
```

______________________________________________________________________

## References

- [GridLayout Property](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/properties/devenv-gridlayout-property)
- [Arrange Fields in Rows and Columns](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-arrange-fields-in-rows-and-columns-using-gridlayout-control)
- [Designing Role Centers](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-designing-role-centers)
- **TM #51** in `docs/teachable-moments/TM_51_BC_CARDPART_MULTICOLUMN_LAYOUT_CONCISE.md`
