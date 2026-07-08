# AL System-Defined Variables

**Category**: Other
**Doc Type**: AL Language
**Tags**: AL, Business Central, Rec, xRec, CurrPage, CurrReport, system variables, OnValidate, RequestOptionsPage, CurrFieldNo
**Date Added**: 2026-06-15

______________________________________________________________________

## Overview

AL provides six variables automatically in specific object scopes. No declaration is needed — the runtime injects them. Misusing them, especially writing to `xRec`, can cause state corruption that is difficult to debug because it bypasses the normal field-assignment pipeline.

| Variable             | Available In           | Purpose                                                                  |
| -------------------- | ---------------------- | ------------------------------------------------------------------------ |
| `Rec`                | Tables, pages, reports | Current record including pending changes                                 |
| `xRec`               | Tables, pages          | Original record values before the current change                         |
| `CurrPage`           | Pages                  | Current page object — properties and actions                             |
| `CurrReport`         | Reports                | Current report object                                                    |
| `RequestOptionsPage` | Reports                | Report request options page                                              |
| `CurrFieldNo`        | Tables                 | Field number of the field currently being validated (compatibility only) |

______________________________________________________________________

## Rec

`Rec` represents the record currently being processed, including any pending changes not yet committed to the database. In table triggers (`OnValidate`, `OnModify`, `OnInsert`, `OnDelete`) it holds the record in its current — potentially modified — state.

```al
// In OnValidate trigger for Customer."Credit Limit (LCY)"
trigger OnValidate()
begin
    if Rec."Credit Limit (LCY)" > 1000000 then
        Error('Credit limit cannot exceed 1,000,000.');
end;
```

In report data items, `Rec` is the current row being processed in the `OnAfterGetRecord` trigger.

______________________________________________________________________

## xRec

`xRec` holds the record's field values **before** the current change. It is most useful in `OnValidate` to detect whether a field value was actually changed, rather than merely touched.

```al
trigger OnValidate()
begin
    // Only recalculate when the field genuinely changed
    if Rec."Payment Terms Code" <> xRec."Payment Terms Code" then
        RecalculateDueDate();
end;
```

`xRec` differs by trigger context:

- In `OnValidate`: values before this field's edit
- In `OnModify`: the record as it existed in the database before `MODIFY` was called
- In `OnInsert`: all fields are blank (no prior record)
- In `OnDelete`: matches `Rec` (no change is being applied)

> [!WARNING]
> Never write to `xRec`. It shares underlying state with `Rec` for performance reasons. Assigning a value to `xRec` fields can propagate unexpectedly back to `Rec`, producing hard-to-trace state corruption. Always treat `xRec` as read-only.

______________________________________________________________________

## CurrPage

`CurrPage` is available in page objects and page extensions. It exposes the runtime state of the current page — editability, the active action, and the `Update` method.

```al
// Conditionally make a field editable based on another field
trigger OnAfterGetRecord()
begin
    CurrPage."ShipToCode".Editable(Rec."Ship-to Code" <> '');
end;

// Save the current record then refresh all controls
CurrPage.Update(true);    // true  = save Rec before refreshing

// Refresh controls without saving
CurrPage.Update(false);   // false = refresh only, no implicit MODIFY
```

`CurrPage.Editable` reflects the runtime editability of the page as a whole. It is affected by the page's `Editable` property, calls to `SetEditableOnPage()`, and user interactions such as switching from view to edit mode.

`CurrPage.Update([SaveRecord])` accepts an optional Boolean parameter. Passing `true` calls an implicit `Rec.Modify(true)` before refreshing controls. Omitting the parameter behaves the same as passing `false`.

> [!CAUTION]
> Calling `CurrPage.Update()` inside a loop on a list page triggers a full page refresh on every iteration. This is expensive. Batch state changes and call `Update` once after the loop.

______________________________________________________________________

## CurrReport

`CurrReport` is available in report objects and report extensions. The most common use is `CurrReport.Preview` to suppress output or adjust behavior when the report is running in preview mode.

```al
trigger OnPreDataItem()
begin
    // Do not include comment lines when previewing
    if CurrReport.Preview then
        CurrItem.SetFilter(Type, '<>%1', CurrItem.Type::Comment);
end;
```

| Property / Method     | Purpose                                                    |
| --------------------- | ---------------------------------------------------------- |
| `CurrReport.Preview`  | `true` when the report runs in preview mode                |
| `CurrReport.Skip()`   | Skip the current data item record (no output for this row) |
| `CurrReport.Quit()`   | Stop all report processing immediately                     |
| `CurrReport.Language` | Language ID the report is currently rendering in           |

______________________________________________________________________

## RequestOptionsPage

`RequestOptionsPage` represents the report's request options page — the dialog that appears before the report runs and accepts user parameters. It is available in report objects.

```al
trigger OnPreReport()
var
    StartDate: Date;
begin
    StartDate := RequestOptionsPage.StartDate.AsDate();
    if StartDate = 0D then
        Error('Start Date is required.');
end;
```

Typically used to read and validate parameter values entered by the user before data processing begins. Controls on the request page are accessed by their field name using dot notation.

______________________________________________________________________

## CurrFieldNo

`CurrFieldNo` contains the field number of the field currently being validated. It is available in table triggers.

> [!WARNING]
> `CurrFieldNo` is a compatibility variable. In new code, place logic inside the specific field's own `OnValidate` trigger. If shared logic across multiple fields is genuinely needed, pass the field number explicitly as a parameter rather than reading `CurrFieldNo`.

```al
// Legacy pattern — avoid in new development
trigger OnValidate()
begin
    if CurrFieldNo = FieldNo("Ship-to Code") then
        ValidateShipToCode();
end;
```

When `CurrFieldNo = 0`, the trigger was invoked by code (for example, a `Rec.Validate("Ship-to Code")` call), not by direct user entry in a page field.

______________________________________________________________________

## Common Gotchas

| Gotcha                             | Explanation                                                                                                                                          |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| Writing to `xRec`                  | Never assign to `xRec` fields — shares state with `Rec`; changes propagate unexpectedly                                                              |
| `xRec` semantics differ by trigger | In `OnModify` it is the pre-`MODIFY` database record; in `OnValidate` it is the pre-edit field state                                                 |
| `CurrPage.Update()` inside loops   | One call per loop iteration = one full page refresh per row; batch outside the loop                                                                  |
| `CurrFieldNo = 0`                  | Trigger was called by code, not by a user typing in a field                                                                                          |
| `CurrReport` outside reports       | Referencing `CurrReport` in a codeunit called from a report does not give you the report object — `CurrReport` is scoped to the report object itself |

______________________________________________________________________

## Related Articles

- [AL Language Fundamentals](AL_LANGUAGE_FUNDAMENTALS.md)
- [AL Object Types Reference](AL_OBJECT_TYPES_REFERENCE.md)

______________________________________________________________________

## Changelog

| Date       | Version | Author            | Notes           |
| ---------- | ------- | ----------------- | --------------- |
| 2026-06-15 | 1.0     | Claude Sonnet 4.6 | Initial article |
