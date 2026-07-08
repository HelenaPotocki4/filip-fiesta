# AL Event Bridge Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, Interface, Events, IntegrationEvent, Extensibility, Decoupling, Event Bridge, Publisher, Subscriber, IScale, Triggers
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The Event Bridge pattern preserves a consistent set of integration events across multiple implementations of an AL interface. Instead of each implementation codeunit declaring its own publisher events, a single dedicated "triggers" codeunit holds all publisher procedures. Every implementation raises events through that shared codeunit, so subscribers always bind to one stable location regardless of which implementation is active.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

AL interfaces allow other extensions to swap out business logic implementations. But when each implementation codeunit owns its own publisher events, subscribers face an impossible choice: they must subscribe to every known implementation individually and cannot subscribe to future implementations at all.

### When Does This Problem Occur?

Any time an interface has more than one implementation and at least one external extension needs to react to events raised during execution. Common scenarios:

- A weighing device interface (`IScale`) with multiple hardware drivers — a telemetry extension must capture every weight reading regardless of which driver is active.
- A payment gateway interface with implementations for different providers — a fraud-detection extension must intercept every authorization attempt.
- A document-printing interface where an audit extension must log every print job.

### Impact

Without the pattern:

- Subscribers must enumerate every current implementation codeunit.
- New implementations silently break existing subscribers — no compiler error, no runtime warning.
- Event names diverge across implementations, making discovery and documentation unreliable.
- Decoupling breaks down: callers and subscribers must know concrete types, defeating the purpose of the interface.

______________________________________________________________________

## When to Use

- The interface has two or more implementations, and at least one external extension subscribes to events raised during execution.
- Consistent event names are required regardless of which implementation is currently active.
- Future implementations must be compatible with existing subscribers without subscriber changes.
- The events have semantic meaning for **all** implementations — not just one concrete type.

______________________________________________________________________

## When NOT to Use

- The event is specific to one implementation and has no meaningful interpretation in others (e.g., an error code that only exists in one hardware driver). Publish that event directly on the implementation codeunit.
- The interface has only one implementation and there is no expectation of extension. The indirection adds overhead with no benefit.
- The pattern would force an artificial event onto implementations where the concept does not apply.

______________________________________________________________________

## The Pattern

### Structure

```text
IScale (interface)
    │
    ├── "Scale Bar" (implements IScale)  ──┐
    ├── "Scale USB" (implements IScale)  ──┼──► raises via ──► "IScale Triggers" (publisher codeunit)
    └── "Scale BLE" (implements IScale)  ──┘                        │
                                                                     └──► [EventSubscriber in dependent extension]
```

### Key Components

| Component                                | Role                                                                  |
| ---------------------------------------- | --------------------------------------------------------------------- |
| **Interface** (`IScale`)                 | Defines the contract — method signatures only, no events              |
| **Trigger codeunit** (`IScale Triggers`) | Holds all `[IntegrationEvent]` publisher procedures for the interface |
| **Implementation codeunits**             | Implement the interface; call the trigger codeunit to raise events    |
| **Subscribers**                          | Bind to the trigger codeunit — not to any implementation codeunit     |

### Naming Convention

Name the trigger codeunit after the interface with a `Triggers` suffix:

| Interface          | Trigger codeunit            |
| ------------------ | --------------------------- |
| `IScale`           | `IScale Triggers`           |
| `IPaymentGateway`  | `IPaymentGateway Triggers`  |
| `IDocumentPrinter` | `IDocumentPrinter Triggers` |

This makes the relationship self-documenting and simplifies discovery.

### Integration Event Declaration Rules

Publisher procedures in the trigger codeunit follow standard AL rules:

- Decorated with `[IntegrationEvent(false, false)]`
- Empty body — no implementation code
- Parameters passed `var` if the subscriber must be able to modify them
- Raise-only: the codeunit contains no business logic

______________________________________________________________________

## Example

### Step 1 — Define the interface

```al
interface IScale
{
    procedure GetWeight(): Decimal;
    procedure Tare();
}
```

### Step 2 — Create the trigger codeunit

```al
codeunit 50406 "IScale Triggers"
{
    [IntegrationEvent(false, false)]
    procedure OnAfterGetWeight(var Result: Decimal)
    begin
    end;

    [IntegrationEvent(false, false)]
    procedure OnAfterTare()
    begin
    end;
}
```

The codeunit contains **only** publisher procedures. No variables, no business logic.

### Step 3 — Implement the interface, raise via trigger codeunit

```al
codeunit 50405 "Scale Bar" implements IScale
{
    var
        IScaleTriggers: Codeunit "IScale Triggers";

    procedure GetWeight() Result: Decimal
    begin
        // Hardware-specific read logic
        Result := ReadBarSensor();
        IScaleTriggers.OnAfterGetWeight(Result);
    end;

    procedure Tare()
    begin
        ResetBarSensor();
        IScaleTriggers.OnAfterTare();
    end;

    local procedure ReadBarSensor(): Decimal
    begin
        // ...
    end;

    local procedure ResetBarSensor()
    begin
        // ...
    end;
}
```

A second implementation follows the same pattern — it also calls `IScaleTriggers.OnAfterGetWeight(Result)` after its own hardware read. The subscriber never needs to change.

### Step 4 — Subscribe in a dependent extension

```al
codeunit 60100 "Scale Telemetry"
{
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"IScale Triggers", 'OnAfterGetWeight', '', false, false)]
    local procedure LogWeight(var Result: Decimal)
    begin
        // Fires for every IScale implementation — current and future
        Session.LogMessage('SCALE-001', StrSubstNo('Weight read: %1', Result), Verbosity::Normal,
            DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, '', '');
    end;
}
```

The subscriber is bound to `"IScale Triggers"`, not to `"Scale Bar"` or any other concrete codeunit. Adding a third implementation (`"Scale USB"`, `"Scale BLE"`) requires no change to this subscriber.

______________________________________________________________________

## Benefits

| Benefit                        | Description                                                                          |
| ------------------------------ | ------------------------------------------------------------------------------------ |
| **Stable subscription target** | Subscribers always bind to the trigger codeunit — implementation swaps are invisible |
| **Future-proof**               | New implementations automatically raise existing events without subscriber changes   |
| **Discoverability**            | Naming convention (`interface + Triggers`) makes the trigger codeunit easy to locate |
| **Consistent semantics**       | All implementations share the same event names and parameter signatures              |
| **Decoupling**                 | Dependent extensions do not need to reference concrete implementation codeunits      |

______________________________________________________________________

## Related Articles

- `AL_EVENT_SYSTEM_GUIDE.md` — AL event system fundamentals: IntegrationEvent vs BusinessEvent, publisher/subscriber syntax, SkipOnMissingLicense
- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — interface and enum pairing in AL, the strategy pattern, `implements`, `is`, `as`
- `AL_PATTERN_FACADE.md` — related structural pattern: stable public API hiding a complex subsystem
- `AL_PATTERN_GENERIC_METHOD.md` — related behavioral pattern: one method, one codeunit with OnBefore/OnAfter events
