# AL API Register Fieldset Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, API, API Page, Field Registration, OnValidate, TempField, POST, PATCH, Insert, Modify, Template, Delegated Operations
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The API Register Fieldset pattern solves a fundamental limitation of AL API pages: when a client sends a POST or PATCH request, only the fields explicitly included in the JSON body are validated. Fields omitted from the request retain their default values (for inserts) or current values (for updates), with no built-in mechanism to distinguish "client set this to zero" from "client did not send this field at all."

The pattern registers each field arriving in the API request into a temporary `Field` table during `OnValidate` triggers. Downstream insert, modify, and delete logic can then query this registry to make context-aware decisions — mandatory field validation, operation-specific protection, and template integration.

______________________________________________________________________

## Problem Statement

### Mandatory Field Validation Impossibility

Standard AL validation cannot distinguish between a field that a client explicitly set to a default value (e.g., `Quantity = 0`) and a field the client omitted entirely. Integer, Decimal, and Boolean fields all start at their zero value whether the client sent them or not. This makes it impossible to enforce mandatory fields through normal means on API pages.

### Operation-Context Blindness

`OnValidate` triggers fire regardless of whether the page is executing an insert (POST) or a modify (PATCH). A trigger that should prevent modification of a field after creation cannot determine which operation is in progress. Without additional context, protecting a field from being changed during updates — while allowing it during creation — cannot be implemented inside the trigger itself.

### Template Integration Conflicts

When an API page delegates its insert operation to a codeunit that applies a configuration template, the template supplies default values for unset fields. Without a registry of which fields the client actually sent, the delegated codeunit cannot distinguish client-provided values from template defaults, risking unintended overwrites in both directions.

______________________________________________________________________

## When to Use

- Implementing **mandatory field validation** on API pages where distinguishing "field not sent" from "field sent as default value" is required
- Building **operation-aware business logic** — insert (POST) vs. modify (PATCH) decisions that cannot be resolved inside `OnValidate` alone
- Combining an API page with **template-based delegated operations** (`Config. Template Management`) where client values must take precedence over template defaults
- **Preventing unintended field modifications** — e.g., blocking an inventory field from being set in a POST request while allowing other fields

______________________________________________________________________

## The Pattern

The pattern has four components working together:

| Component                            | Role                                                                                                    |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------- |
| **`TempFieldSet` variable**          | A temporary `Record Field` instance that acts as the registry; lives on the API page                    |
| **Field controls with `OnValidate`** | Each field control calls `RegisterFieldSet(Rec.FieldNo(...))` to record its own field number on arrival |
| **`RegisterFieldSet` procedure**     | Guards against duplicates and inserts the field into the temporary table                                |
| **Insert/Modify/Delete triggers**    | Query `TempFieldSet` to determine which fields were present, then delegate to a codeunit                |

### `TempFieldSet` Variable

Declared at the page level as a temporary record:

```al
var
    TempFieldSet: Record Field temporary;
```

The `Field` system table stores field metadata. When used as a temporary record, it becomes a lightweight, in-memory set of `(TableNo, FieldNo)` pairs — exactly what is needed to track which fields arrived in the request.

### Field Registration in `OnValidate`

Every field control that participates in the registry calls `RegisterFieldSet` from its own `OnValidate` trigger:

```al
field(displayName; Rec.Description)
{
    trigger OnValidate()
    begin
        RegisterFieldSet(Rec.FieldNo(Description));
    end;
}
```

This is the only change required per field beyond the standard control declaration.

### `RegisterFieldSet` Procedure

```al
local procedure RegisterFieldSet(FieldNumber: Integer)
begin
    if TempFieldSet.Get(Database::Item, FieldNumber) then
        exit;

    TempFieldSet.Init();
    TempFieldSet.TableNo := Database::Item;
    TempFieldSet."No." := FieldNumber;
    TempFieldSet.Insert();
end;
```

The `Get` guard prevents duplicate entries for the same field. `TableNo` anchors the field registration to the correct table, enabling the `Get` calls in downstream triggers to be unambiguous.

### Insert, Modify, and Delete Triggers

The page triggers return `false` to cancel the default page operation and delegate fully to a codeunit:

```al
trigger OnInsertRecord(BelowxRec: Boolean): Boolean
begin
    if TempFieldSet.Get(Database::Item, Rec.FieldNo(Inventory)) then
        Error(InventoryCannotBeChangedInAPostRequestErr);

    ItemAPIOperations.InsertItem(Rec, TempFieldSet);
    exit(false);
end;

trigger OnModifyRecord(): Boolean
begin
    ItemAPIOperations.ModifyItem(Rec, TempFieldSet);
    exit(false);
end;

trigger OnDeleteRecord(): Boolean
begin
    ItemAPIOperations.DeleteItem(Rec);
    exit(false);
end;
```

Returning `false` from `OnInsertRecord` and `OnModifyRecord` tells the page framework to skip its own insert/modify. The delegated codeunit becomes the sole owner of the record operation. Returning `false` from `OnDeleteRecord` similarly suppresses the default delete.

______________________________________________________________________

## Example

### Full API Page Outline

```al
page 50000 "Item API"
{
    APIVersion = 'v2.0';
    EntitySetName = 'items';
    EntityName = 'item';
    SourceTable = Item;
    PageType = API;
    ODataKeyFields = SystemId;

    layout
    {
        area(Content)
        {
            repeater(Group)
            {
                field(id; Rec.SystemId) { }

                field(displayName; Rec.Description)
                {
                    trigger OnValidate()
                    begin
                        RegisterFieldSet(Rec.FieldNo(Description));
                    end;
                }

                field(unitPrice; Rec."Unit Price")
                {
                    trigger OnValidate()
                    begin
                        RegisterFieldSet(Rec.FieldNo("Unit Price"));
                    end;
                }

                field(inventory; Rec.Inventory)
                {
                    trigger OnValidate()
                    begin
                        RegisterFieldSet(Rec.FieldNo(Inventory));
                    end;
                }
            }
        }
    }

    var
        ItemAPIOperations: Codeunit "Item API Operations";
        TempFieldSet: Record Field temporary;
        InventoryCannotBeChangedInAPostRequestErr: Label 'Inventory cannot be set through a POST request.';

    trigger OnInsertRecord(BelowxRec: Boolean): Boolean
    begin
        if TempFieldSet.Get(Database::Item, Rec.FieldNo(Inventory)) then
            Error(InventoryCannotBeChangedInAPostRequestErr);

        ItemAPIOperations.InsertItem(Rec, TempFieldSet);
        exit(false);
    end;

    trigger OnModifyRecord(): Boolean
    begin
        ItemAPIOperations.ModifyItem(Rec, TempFieldSet);
        exit(false);
    end;

    trigger OnDeleteRecord(): Boolean
    begin
        ItemAPIOperations.DeleteItem(Rec);
        exit(false);
    end;

    local procedure RegisterFieldSet(FieldNumber: Integer)
    begin
        if TempFieldSet.Get(Database::Item, FieldNumber) then
            exit;

        TempFieldSet.Init();
        TempFieldSet.TableNo := Database::Item;
        TempFieldSet."No." := FieldNumber;
        TempFieldSet.Insert();
    end;
}
```

### Delegated Operations Codeunit with Template Support

The `InsertItem` procedure receives the populated `TempFieldSet` and passes it to `ConfigTemplateManagement.ApplyTemplate`. The template management codeunit uses the fieldset to apply template values only to fields that were **not** sent by the client:

```al
codeunit 50000 "Item API Operations"
{
    internal procedure InsertItem(var Item: Record Item; var TempFieldSet: Record "Field")
    var
        ConfigTemplateHeader: Record "Config. Template Header";
        ConfigTemplateManagement: Codeunit "Config. Template Management";
        RecRef: RecordRef;
    begin
        if not FindConfigTemplateHeader(Item, ConfigTemplateHeader) then begin
            Item.Insert(true);
            exit;
        end;

        RecRef.GetTable(Item);

        if ConfigTemplateManagement.ApplyTemplate(RecRef, TempFieldSet, RecRef, ConfigTemplateHeader) then
            RecRef.SetTable(Item);

        Item.Insert(true);
    end;

    internal procedure ModifyItem(var Item: Record Item; var TempFieldSet: Record "Field")
    begin
        // TempFieldSet contains only the fields explicitly sent in the PATCH body.
        // Inspect it here to apply field-specific modify logic (e.g., skip fields
        // the caller did not send, or validate operation-specific constraints).
        Item.Modify(true);
    end;

    internal procedure DeleteItem(var Item: Record Item)
    begin
        Item.Delete(true);
    end;

    local procedure FindConfigTemplateHeader(Item: Record Item; var ConfigTemplateHeader: Record "Config. Template Header"): Boolean
    begin
        // Locate the appropriate template for the item type.
        exit(ConfigTemplateHeader.FindFirst());
    end;
}
```

### Runtime Behavior

| Scenario                     | Result                                                                               |
| ---------------------------- | ------------------------------------------------------------------------------------ |
| POST with `displayName` only | `TempFieldSet` contains only `Description`; template fills all other fields          |
| POST with `inventory` field  | `OnInsertRecord` finds `Inventory` in `TempFieldSet`, raises an error immediately    |
| PATCH with `unitPrice` only  | `TempFieldSet` contains only `Unit Price`; `ModifyItem` can apply field-scoped logic |
| PATCH with no body           | `TempFieldSet` is empty; all fields retain current record values                     |

______________________________________________________________________

## Benefits

| Benefit                                 | Description                                                                                                                              |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| **Mandatory field enforcement**         | Any field present in `TempFieldSet` was explicitly sent; absence means the client omitted it, enabling true mandatory checks             |
| **Operation awareness**                 | Insert and modify triggers can inspect the fieldset independently, enabling operation-specific protection and logic                      |
| **Template safety**                     | `ConfigTemplateManagement.ApplyTemplate` respects the fieldset, preventing template defaults from overwriting client-provided values     |
| **Full control over record operations** | Returning `false` from page triggers centralises all record logic in a single codeunit — testable and reusable independently of the page |
| **Minimal footprint**                   | One temporary variable, one local procedure, one `OnValidate` line per field — no infrastructure beyond standard AL constructs           |

______________________________________________________________________

## Related Articles

- `AL_API_PAGE_BEST_PRACTICES.md` — API page structure, OData conventions, and common pitfalls
- `AL_PATTERN_DELEGATE_API_OPERATION.md` — pairs with this pattern: full delegated insert/modify/delete codeunit design
- `AL_PATTERN_FACADE.md` — related structural pattern: hiding implementation behind a stable public API
- `AL_EXTENSION_OBJECTS_GUIDE.md` — AL extension object types and access modifiers
