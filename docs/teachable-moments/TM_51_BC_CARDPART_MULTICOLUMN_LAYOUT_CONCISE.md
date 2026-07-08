# TM #51: BC CardPart Multi-Column Layout — Multiple Groups, Not GridLayout=Rows

**Date**: Apr 20, 2026\
**Impact**: 30 min debugging display issues + layout redesign

______________________________________________________________________

## Problem

`Page 90089 "Retail Status Part-RetBET"` had fields cutting off / displaying incorrectly.
Root cause: nested `grid` controls with `GridLayout = Rows` used inside a CardPart.

## Root Cause

**`GridLayout = Rows` is NOT supported in BC web client.**

From Microsoft docs:

> "Arranging fields in rows only works in the Dynamics NAV Client connected to Business Central.
> In the Web client, fields can only be arranged in columns."

BC silently ignores `GridLayout = Rows` and falls back to its own unpredictable default layout.

## Solution

**Multiple `group` controls at the same level in a CardPart `area(Content)` render as side-by-side columns in BC web client.**

```al
// ❌ WRONG — GridLayout=Rows not supported in web client
grid(StatusGrid)
{
    GridLayout = Rows;  // Silently ignored in web!
    field(...) {}
    field(...) {}
}

// ✅ CORRECT — Two groups at same level = two columns
group(LeftGroup)
{
    ShowCaption = false;
    field(Field1; ...) {}
    field(Field2; ...) {}
}
group(RightGroup)
{
    ShowCaption = false;
    field(Field3; ...) {}
    field(Field4; ...) {}  // StyleExpr supported inside group
}
```

## What IS Supported in BC Web Client

| Control                         | Web Client Support | Notes                                         |
| ------------------------------- | ------------------ | --------------------------------------------- |
| `grid` → `GridLayout = Columns` | ✅                 | Side-by-side fields within a group            |
| `grid` → `GridLayout = Rows`    | ❌                 | Silently ignored; use multiple groups instead |
| Multiple groups at same level   | ✅                 | Each group = one column                       |
| `fixed` (matrix)                | ✅                 | Read-only table/matrix layout                 |
| `cuegroup`                      | ✅                 | Tile-style with color coding                  |

## Final Pattern for Read-Only Status Card (2 columns, 2 rows each)

```al
area(Content)
{
    group(LeftGroup)
    {
        Caption = 'Left Column Title';
        ShowCaption = false;
        field(TopLeft; SomeText) { ... }
        field(BottomLeft; SomeText) { ShowCaption = false; ... }
    }
    group(RightGroup)
    {
        Caption = 'Right Column Title';
        ShowCaption = false;
        field(TopRight; SomeText) { ... }
        field(BottomRight; StatusText) { StyleExpr = StatusStyle; ... }
    }
}
```

User can further add `grid(GridLayout = Columns)` INSIDE each group to control
intra-column field positioning, as long as no `GridLayout = Rows` is used.

## References

- [GridLayout Property](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-gridlayout-property)
- [Arrange Fields in Rows and Columns](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-arrange-fields-in-rows-and-columns-using-gridlayout-control)
- [Designing Role Centers](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-designing-role-centers)
