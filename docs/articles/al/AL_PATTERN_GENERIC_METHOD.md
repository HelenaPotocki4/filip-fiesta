# AL Generic Method Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, Generic Method, Codeunit, Extensibility, Events, OnBefore, OnAfter, IsHandled, Decoupling, Testability, Encapsulation, ISV
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The Generic Method pattern establishes a standard way to implement business logic by encapsulating each discrete operation in its own dedicated codeunit with a single public procedure. The pattern combines UI separation, integration event hooks, and an IsHandled override mechanism into a consistent three-layer structure that makes the method safe to call programmatically, open to subscription, and fully replaceable by dependent solutions — without source changes.

This is a behavioral pattern widely adopted in BC ISV development. It is the foundation for extensible, testable, and decoupled AL business logic.

______________________________________________________________________

## Problem Statement

### Fragmented Code Placement

Without a standard, business logic migrates to wherever is convenient: table triggers, page actions, utility codeunits, or report data items. Over time this produces architecture that cannot be extended, tested, or understood in isolation. There is no agreed answer to "where does this method live or what does it do?"

### Unmaintainable Library Codeunits

Centralising everything in a shared utility codeunit avoids the fragmentation problem but creates a different one: a codeunit that grows without bound, accumulates unrelated logic, and becomes a "boat anchor" — code that nobody dares change because the scope of impact is unknown.

### No Extension Point Without Source Access

A method buried in a table trigger or procedural codeunit offers no hook for ISV partners or dependent extensions. Changing behaviour requires source access, direct modification, or event-publisher retrofits added after the fact. The pattern addresses this from the start.

______________________________________________________________________

## When to Use

- **ISV products** where partners or customers may need to customise or override individual operations.
- Any method that **could be subscribed to or overridden** in a dependent solution without access to the original source.
- Business logic that must be **unit-testable** in isolation — the IsHandled mechanism lets test codeunits suppress interfering operations.
- Operations that other modules or extensions need to hook into for **audit, validation, or post-processing**.

______________________________________________________________________

## When NOT to Use

- **Data validation** code whose sole purpose is enforcing data integrity — field validators and OnValidate triggers follow a different pattern.
- **Helper or library functions** that have no business significance and will never need external hooks.
- **Simple line-by-line assignments** with no branching, no UI, and no meaningful side effects.
- Apply the pattern with common sense — not every codeunit benefits from three layers and two events.

______________________________________________________________________

## The Pattern

### Core Principle

**One method, one codeunit.** A single business operation is encapsulated in a dedicated codeunit. The codeunit exposes exactly one `internal procedure` — the public entry point. All internal steps are `local procedure`s. External consumers have one stable symbol to reference; the internals are invisible.

### Three Internal Layers

Every method codeunit is composed of the same three layers:

| Layer            | Procedures                               | Responsibility                                                                            |
| ---------------- | ---------------------------------------- | ----------------------------------------------------------------------------------------- |
| **UI Layer**     | `Confirm[Action]`, `Acknowledge[Action]` | User interaction; controlled by `HideDialog` and `GuiAllowed` to allow programmatic calls |
| **Event Layer**  | `OnBefore[Action]`, `OnAfter[Action]`    | Integration event hooks; `OnBefore` carries `IsHandled` to allow full override            |
| **Method Layer** | `Do[Action]`                             | Core business logic; exits immediately when `IsHandled = true`                            |

### Public Entry Point

The public procedure wires the three layers together in a fixed sequence:

```al
internal procedure BlockCustomer(var Cust: Record Customer; HideDialog: Boolean)
var
    IsHandled: Boolean;
begin
    if not ConfirmBlockCustomer(HideDialog) then
        exit;
    OnBeforeBlockCustomer(Cust, IsHandled);
    DoBlockCustomer(Cust, IsHandled);
    OnAfterBlockCustomer(Cust);
    AcknowledgeBlockCustomer(HideDialog)
end;
```

The sequence is always: **Confirm → OnBefore → Do → OnAfter → Acknowledge**.

### The IsHandled Mechanism

`IsHandled` is declared in the public procedure's `var` block and passed by reference to both `OnBefore[Action]` and `Do[Action]`. A subscriber that sets `IsHandled := true` in `OnBefore[Action]` causes `Do[Action]` to exit without executing — completely replacing the default logic without touching the source.

This is the decoupling mechanism that makes hot fixes in dependent extensions possible.

### Naming Convention

| Element               | Convention                     | Example                    |
| --------------------- | ------------------------------ | -------------------------- |
| Codeunit              | `[Prefix] [EntityAction] Meth` | `WLD BlockCustomer Meth`   |
| Public procedure      | `[EntityAction]`               | `BlockCustomer`            |
| Do-procedure          | `Do[EntityAction]`             | `DoBlockCustomer`          |
| Confirm procedure     | `Confirm[EntityAction]`        | `ConfirmBlockCustomer`     |
| Acknowledge procedure | `Acknowledge[EntityAction]`    | `AcknowledgeBlockCustomer` |
| Before event          | `OnBefore[EntityAction]`       | `OnBeforeBlockCustomer`    |
| After event           | `OnAfter[EntityAction]`        | `OnAfterBlockCustomer`     |

### TableExtension Exposure (Optional)

To expose a method through the record's own "class" — making it available as `Customer.BlockCustomer()` via IntelliSense — add overloads to a TableExtension:

```al
tableextension 53100 "Customer Ext BASE" extends Customer
{
    procedure BlockCustomer(HideDialog: Boolean)
    var
        WLDBlockCustomerMeth: Codeunit "WLD BlockCustomer Meth";
    begin
        WLDBlockCustomerMeth.BlockCustomer(Rec, HideDialog);
    end;

    procedure BlockCustomer()
    begin
        BlockCustomer(false);
    end;
}
```

The overload without parameters provides a zero-friction call site for the common case. Both overloads delegate to the method codeunit — no logic lives in the TableExtension.

______________________________________________________________________

## Example

### Full Method Codeunit

```al
codeunit 53100 "WLD BlockCustomer Meth"
{
    internal procedure BlockCustomer(var Cust: Record Customer; HideDialog: Boolean)
    var
        IsHandled: Boolean;
    begin
        if not ConfirmBlockCustomer(HideDialog) then
            exit;
        OnBeforeBlockCustomer(Cust, IsHandled);
        DoBlockCustomer(Cust, IsHandled);
        OnAfterBlockCustomer(Cust);
        AcknowledgeBlockCustomer(HideDialog)
    end;

    local procedure DoBlockCustomer(var Cust: Record Customer; IsHandled: Boolean)
    begin
        if IsHandled then
            exit;
        Cust.Blocked := Cust.Blocked::All;
        Cust.Modify(true);
    end;

    local procedure ConfirmBlockCustomer(HideDialog: Boolean): Boolean
    var
        ConfirmManagement: Codeunit "Confirm Management";
        ConfirmQst: Label 'Are you sure?';
        DefaultAnswer: Boolean;
    begin
        DefaultAnswer := true;
        if HideDialog then
            exit(DefaultAnswer);
        exit(ConfirmManagement.GetResponseOrDefault(ConfirmQst, DefaultAnswer));
    end;

    local procedure AcknowledgeBlockCustomer(HideDialog: Boolean)
    var
        AcknowledgeMsg: Label 'You successfully executed "BlockCustomer"';
    begin
        if not GuiAllowed or HideDialog then
            exit;
        Message(AcknowledgeMsg);
    end;

    [IntegrationEvent(false, false)]
    local procedure OnBeforeBlockCustomer(var Cust: Record Customer; var IsHandled: Boolean)
    begin
    end;

    [IntegrationEvent(false, false)]
    local procedure OnAfterBlockCustomer(var Cust: Record Customer)
    begin
    end;
}
```

### What each layer does in this example

**UI Layer** — `ConfirmBlockCustomer` checks `HideDialog` first; if true, it returns the `DefaultAnswer` without showing any dialog. `AcknowledgeBlockCustomer` guards on `GuiAllowed` in addition to `HideDialog`, ensuring the message never fires in background sessions. Both guards are the standard approach for methods that must be callable from automation or test code.

**Event Layer** — `OnBeforeBlockCustomer` passes `IsHandled` by reference. Any subscriber can set it to `true` to suppress the default `DoBlockCustomer` execution — replacing the block logic entirely without modifying the codeunit. `OnAfterBlockCustomer` fires after the method (or its replacement) completes, giving subscribers a stable post-processing hook.

**Method Layer** — `DoBlockCustomer` reads `IsHandled` and exits immediately if a subscriber has already handled the operation. Otherwise it sets `Cust.Blocked` and calls `Cust.Modify(true)` to persist the change.

### Subscriber Override Example

A dependent extension that needs to change the blocking behaviour for a specific customer category:

```al
codeunit 53200 "Custom BlockCustomer Sub"
{
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"WLD BlockCustomer Meth",
        'OnBeforeBlockCustomer', '', false, false)]
    local procedure OnBeforeBlockCustomer(var Cust: Record Customer; var IsHandled: Boolean)
    begin
        if Cust."Customer Posting Group" <> 'RESTRICTED' then
            exit;
        // Custom logic for restricted customers.
        Cust.Blocked := Cust.Blocked::Invoice;
        Cust.Modify(true);
        IsHandled := true;  // Prevents DoBlockCustomer from running.
    end;
}
```

No source change. No recompile of the original extension. The override is isolated to the dependent extension.

______________________________________________________________________

## Benefits

| Benefit           | Description                                                                                                                                     |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| **Extensibility** | `OnBefore` and `OnAfter` events provide the bare minimum hook surface for any method, applied consistently across all operations                |
| **Decoupling**    | Subscribers can set `IsHandled := true` to completely replace default logic — hot fixes without source changes in the base extension            |
| **Readability**   | Methods exposed through table procedures appear as self-documenting IntelliSense suggestions on the record type                                 |
| **Testability**   | Test codeunits can subscribe to `OnBefore[Action]` and set `IsHandled := true` to suppress interfering operations, enabling true unit isolation |
| **Encapsulation** | One codeunit per method prevents the accumulation of unrelated logic; there are no "boat anchors"                                               |

______________________________________________________________________

## VS Code Tooling

The **waldo CRS AL Language Extension** provides two snippets for scaffolding method codeunits:

| Snippet                         | Use                                                                   |
| ------------------------------- | --------------------------------------------------------------------- |
| `tcodeunitMethodWithoutUIwaldo` | Method with no user-facing confirmation or acknowledgement            |
| `tcodeunitMethodWithUIwaldo`    | Full method with `Confirm`, `Acknowledge`, events, and `Do` procedure |

Use the snippet, then rename every occurrence of the placeholder entity and action names.

______________________________________________________________________

## Related Articles

- `AL_EVENT_SYSTEM_GUIDE.md` — AL integration events: publisher declaration, subscriber binding, and event parameter patterns
- `AL_PROCEDURES_METHODS_GUIDE.md` — AL procedure types, access modifiers, and parameter passing
- `AL_PATTERN_EVENT_BRIDGE.md` — related structural pattern: stable event surface bridging multiple codeunit implementations
- `AL_PATTERN_FACADE.md` — related structural pattern: public façade codeunit hiding an internal implementation codeunit
- `AL_PATTERN_TEMPLATE_METHOD.md` — related behavioral pattern: skeleton algorithm with steps delegated to overrideable procedures
