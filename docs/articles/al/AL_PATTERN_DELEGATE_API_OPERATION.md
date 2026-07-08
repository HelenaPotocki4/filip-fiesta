# AL Delegate API Operation Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, API, API Page, Delegate, OnInsertRecord, OnModifyRecord, OnDeleteRecord, Delayed Insert, Codeunit, Decoupling, Insert, Modify, Delete
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The Delegate API Operation pattern moves all insert, modify, and delete logic off the API page and into a dedicated codeunit. The API page triggers return `false` to cancel the default page behavior, giving the codeunit complete ownership of every record operation. The codeunit receives the record by reference, executes its own logic, and updates the record with the final result before returning — so the API page can pass the outcome back to the caller.

______________________________________________________________________

## Problem Statement

### Delayed Insert Behavior

AL API pages follow a delayed insert model: the record is not written to the database until all field validations have completed. This is the opposite of UI card pages, where the record is inserted first and then updated field by field. The delayed model prevents partial writes but creates three categories of problems.

### OnValidate Logic That Assumes Record Existence

Code inside `OnValidate` triggers and event subscribers frequently calls `Rec.Find`, `Rec.Get`, or reads related records that depend on the current record already having a database row. Under the delayed insert model, those calls fail or return incorrect results because the record has not yet been inserted when validation fires.

### Complex Temporary Buffer Handling

When the API page must manage temporary buffer tables — for staging data before a validated commit — the buffering, flushing, and error cleanup logic tends to accumulate inside the page triggers. Pages are not designed for this kind of stateful orchestration. Keeping all of it in a codeunit isolates the complexity in a testable unit.

### Default Value Application Conflicts

Applying default values or configuration templates before the actual database insert is a common requirement. The delayed insert model makes the timing ambiguous: defaults applied too early can be overwritten by subsequent field validations; applied too late, they miss the validation phase entirely. A delegated codeunit controls its own insert sequence and can apply defaults at exactly the right moment.

______________________________________________________________________

## When to Use

- Any API page that needs **custom insert, modify, or delete logic** beyond simple field assignment
- When `OnValidate` or event subscriber logic **depends on the record existing** in the database — the delegated codeunit inserts first and then applies the dependent logic
- When **applying default values or configuration templates** before record creation, and the template must not overwrite client-provided field values
- When API operations require **complex multi-step logic**: buffer table management, related record creation, or compound transaction sequences
- When you want the operation logic to be **independently testable** without running through the page framework

______________________________________________________________________

## The Pattern

### Structure

```text
API Page (field binding + trigger dispatch)
       │
       │  passes Rec by reference
       ▼
┌──────────────────────────────────────┐
│  Operations Codeunit                 │
│  e.g. "Item API Operations"          │
│  InsertItem / ModifyItem / DeleteItem│
└──────────────────────────────────────┘
```

### Key Components

| Component                    | Role                                                                                                               |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| **Operations codeunit**      | Owns all insert, modify, and delete logic; receives `var Rec` and updates it with the final state before returning |
| **`OnInsertRecord` trigger** | Calls `InsertItem(Rec)` on the codeunit, then returns `false` to cancel the default page insert                    |
| **`OnModifyRecord` trigger** | Calls `ModifyItem(Rec)` on the codeunit, then returns `false` to cancel the default page modify                    |
| **`OnDeleteRecord` trigger** | Calls `DeleteItem(Rec)` on the codeunit, then returns `false` to cancel the default page delete                    |

### Rules

1. All three triggers must return `false`. Returning `true` (or using `exit(true)`) falls back to the default page behavior and bypasses the codeunit.
1. The record parameter on each codeunit procedure must be `var` — the codeunit updates the record with the result (e.g., system-assigned `No.` after insert) so the API page can return it to the caller.
1. No business logic belongs on the API page. The page handles field binding; the codeunit handles data operations.
1. Each codeunit procedure is independently callable — unit tests instantiate the codeunit directly and pass a populated record without involving the page.

______________________________________________________________________

## Example

### Operations Codeunit

```al
codeunit 50000 "Item API Operations"
{
    internal procedure InsertItem(var Item: Record Item)
    begin
        Item.Insert(true);
    end;

    internal procedure ModifyItem(var Item: Record Item)
    begin
        Item.Modify(true);
    end;

    internal procedure DeleteItem(var Item: Record Item)
    begin
        Item.Delete(true);
    end;
}
```

The three procedures are the only public surface. Internal helpers, buffer management, and template application are added here as the feature grows — none of that complexity ever touches the page.

### API Page Triggers

```al
var
    ItemAPIOperations: Codeunit "Item API Operations";

trigger OnInsertRecord(BelowxRec: Boolean): Boolean
begin
    ItemAPIOperations.InsertItem(Rec);
    exit(false);
end;

trigger OnModifyRecord(): Boolean
begin
    ItemAPIOperations.ModifyItem(Rec);
    exit(false);
end;

trigger OnDeleteRecord(): Boolean
begin
    ItemAPIOperations.DeleteItem(Rec);
    exit(false);
end;
```

`exit(false)` is the critical line in each trigger. It tells the page framework to skip its own record operation — the codeunit has already handled it.

### Updating Rec After Insert

When the codeunit performs the insert, the database may assign values to system fields (`SystemId`, auto-number `No.`) that the caller does not set. Because the parameter is `var Item: Record Item`, any field the codeunit sets on `Item` is visible to the page trigger after the call returns. The API page then returns this updated record to the HTTP client.

```al
internal procedure InsertItem(var Item: Record Item)
begin
    // Apply numbering, defaults, or template here before insert.
    if Item."No." = '' then
        Item."No." := GetNextItemNo();

    Item.Insert(true);

    // Item now has the final state; the page returns it to the caller.
end;
```

### Adding Delayed Insert Workaround

When a downstream step requires the record to already exist in the database, insert first, then execute the step:

```al
internal procedure InsertItem(var Item: Record Item)
var
    ItemReference: Record "Item Reference";
begin
    Item.Insert(true);

    // This step reads the now-inserted Item row — no delayed-insert problem.
    ItemReference.SetRange("Item No.", Item."No.");
    if not ItemReference.IsEmpty() then
        CreateDefaultReference(Item);
end;
```

______________________________________________________________________

## Benefits

| Benefit                               | Description                                                                                                                              |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| **Full control over operation steps** | The codeunit executes insert, modify, and delete in any sequence it needs — defaults before insert, post-insert steps, conditional logic |
| **Delayed insert workaround**         | Inserting inside the codeunit ends the delayed-insert phase; all subsequent code in the same procedure runs with a real database row     |
| **Decoupled business logic**          | API page concerns (field binding, OData routing) are separated from data operation concerns (validation, defaults, related records)      |
| **Independent testability**           | Unit tests call `InsertItem` / `ModifyItem` / `DeleteItem` directly with a populated record — no page session, no HTTP layer             |
| **Incremental complexity**            | Start with three one-line procedures; add logic as requirements grow; the API page never changes                                         |

______________________________________________________________________

## Combining With API Register Fieldset

This pattern pairs directly with the **API Register Fieldset** pattern. When combined, the codeunit procedures receive a second parameter — `TempFieldSet: Record Field` — that carries the set of fields the client explicitly included in the request body. The codeunit uses the fieldset for mandatory field validation, operation-specific protection, and template integration.

```al
internal procedure InsertItem(var Item: Record Item; var TempFieldSet: Record "Field")
begin
    // Use TempFieldSet to determine which fields were sent.
    // Apply template only to fields NOT in TempFieldSet.
    Item.Insert(true);
end;
```

See `AL_PATTERN_API_REGISTER_FIELDSET.md` for the full fieldset implementation, including how `TempFieldSet` is populated in `OnValidate` triggers and how `ConfigTemplateManagement.ApplyTemplate` uses it to avoid overwriting client-provided values.

______________________________________________________________________

## Related Articles

- `AL_API_PAGE_BEST_PRACTICES.md` — API page structure, OData conventions, and common pitfalls
- `AL_PATTERN_API_REGISTER_FIELDSET.md` — companion pattern: tracks which fields the client explicitly sent; passes `TempFieldSet` to the operations codeunit
- `AL_PATTERN_FACADE.md` — related structural pattern: hiding subsystem implementation behind a stable public codeunit API
- `AL_EXTENSION_OBJECTS_GUIDE.md` — AL extension object types and access modifiers
