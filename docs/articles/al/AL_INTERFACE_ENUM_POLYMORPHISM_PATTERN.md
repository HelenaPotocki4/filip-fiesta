# AL Interface and Enum Polymorphism Pattern

**Category**: AL Language
**Doc Type**: Guide
**Tags**: AL Interface, Polymorphism, Enum, Business Central, implements, is operator, as operator, List of Interface, Dictionary of Interface, Strategy Pattern, interface extends, AL0616, AS0066
**Date Added**: 2026-06-15

______________________________________________________________________

## Overview

AL interfaces define a syntactical contract — a set of procedure signatures that any implementing object must provide. They contain no code themselves and cannot be called directly. Their purpose is to decouple callers from concrete implementations, enable polymorphic dispatch at runtime, and allow business logic to be substituted without modifying callers.

The canonical pattern in Business Central pairs an interface with an extensible enum: each enum value declares which codeunit implements the interface. This is the strategy pattern in AL — the active enum value determines which implementation runs.

Interfaces were introduced in Business Central 2020 release wave 1. Type-testing (`is`), casting (`as`), interface inheritance (`extends`), and collection support (`List of [Interface ...]`) were added in later releases.

> **VS Code tip**: Right-click any interface name and select **Go to Implementations** (Ctrl+F12) to jump to every codeunit that implements it. Also works on implementing codeunits, enums, and interface-typed variables. Available from BC 2023 release wave 1.

______________________________________________________________________

## Declaring an Interface

The `interface` keyword opens the declaration. The body contains only procedure signatures — no properties, triggers, events, or variables.

```al
interface "IAddressProvider"
{
    procedure GetAddress(): Text
}
```

Compiler rules enforced inside an interface body:

| Rule   | Description                                                          |
| ------ | -------------------------------------------------------------------- |
| AL0584 | Properties are not allowed inside an interface                       |
| AL0585 | Triggers are not allowed inside an interface                         |
| AL0612 | Variables and local declarations are not allowed inside an interface |

VS Code snippet shortcut: `tinterface`

______________________________________________________________________

## Implementing an Interface on a Codeunit

The `implements` keyword follows the codeunit name. The compiler verifies that every procedure declared in the interface is present in the codeunit body.

```al
codeunit 50200 CompanyAddressProvider implements IAddressProvider
{
    procedure GetAddress(): Text
    var
        ExampleAddressLbl: Label 'Company address \ Denmark 2800';
    begin
        exit(ExampleAddressLbl);
    end;
}
```

To implement more than one interface, list them separated by commas:

```al
codeunit 50205 FullAddressProvider implements IAddressProvider, IAddressValidator
{
    // Must implement every procedure from both interfaces
}
```

______________________________________________________________________

## Interface Variables and Polymorphic Dispatch

A variable declared as an interface type can hold any object that implements that interface. The actual implementation called at runtime depends on which codeunit was assigned to the variable.

```al
var
    AddressProvider: Interface IAddressProvider;
begin
    AddressproviderFactory(AddressProvider);
    Message(AddressProvider.GetAddress());
end;
```

The caller (`Message` line) is identical regardless of whether `CompanyAddressProvider` or `PrivateAddressProvider` was assigned. This is runtime polymorphic dispatch — the concrete type is resolved at execution, not at compile time.

______________________________________________________________________

## Enum and Interface Binding

This is the canonical AL polymorphism pattern. An extensible enum declares which interface it binds to, and each enum value specifies the implementing codeunit.

```al
enum 50200 SendTo implements IAddressProvider
{
    Extensible = true;

    value(0; Company)
    {
        Implementation = IAddressProvider = CompanyAddressProvider;
    }

    value(1; Private)
    {
        Implementation = IAddressProvider = PrivateAddressProvider;
    }
}
```

Syntax for the implementation assignment: `Implementation = <InterfaceName> = <CodeunitName>;`

An enum variable is directly assignable to an interface variable of the bound type:

```al
local procedure AddressproviderFactory(var iAddressProvider: Interface IAddressProvider)
begin
    iAddressProvider := sendTo;  // sendTo is a variable of type enum SendTo
end;
```

The assignment resolves the enum value to its declared implementing codeunit. No `case` statement, no conditional branching, no explicit codeunit ID lookup.

______________________________________________________________________

## Full End-to-End Example

The following example shows all objects together in one namespace: the interface, two implementing codeunits, the binding enum, and a page that exercises them.

```al
namespace MyCompany.AddressManagement;

interface "IAddressProvider"
{
    procedure GetAddress(): Text
}

codeunit 50200 CompanyAddressProvider implements IAddressProvider
{
    procedure GetAddress(): Text
    var
        ExampleAddressLbl: Label 'Company address \ Denmark 2800';
    begin
        exit(ExampleAddressLbl);
    end;
}

codeunit 50201 PrivateAddressProvider implements IAddressProvider
{
    procedure GetAddress(): Text
    var
        ExampleAddressLbl: Label 'My Home address \ Denmark 2800';
    begin
        exit(ExampleAddressLbl);
    end;
}

enum 50200 SendTo implements IAddressProvider
{
    Extensible = true;

    value(0; Company)
    {
        Implementation = IAddressProvider = CompanyAddressProvider;
    }

    value(1; Private)
    {
        Implementation = IAddressProvider = PrivateAddressProvider;
    }
}

page 50200 MyAddressPage
{
    PageType = Card;
    ApplicationArea = All;
    UsageCategory = Administration;

    layout
    {
        area(Content)
        {
            group(MyGroup)
            {
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(GetAddress)
            {
                ApplicationArea = All;

                trigger OnAction()
                var
                    AddressProvider: Interface IAddressProvider;
                begin
                    AddressproviderFactory(AddressProvider);
                    Message(AddressProvider.GetAddress());
                end;
            }

            action(SendToHome)
            {
                ApplicationArea = All;

                trigger OnAction()
                begin
                    sendTo := sendTo::Private;
                end;
            }

            action(SendToWork)
            {
                ApplicationArea = All;

                trigger OnAction()
                begin
                    sendTo := sendTo::Company;
                end;
            }
        }
    }

    local procedure AddressproviderFactory(var iAddressProvider: Interface IAddressProvider)
    begin
        iAddressProvider := sendTo;
    end;

    var
        sendTo: enum SendTo;
}
```

______________________________________________________________________

## Extending Interfaces

Introduced in BC 2024 release wave 2. An interface can extend one or more other interfaces using the `extends` keyword. The extending interface inherits all procedure declarations from its parents and adds new ones.

```al
interface IFoo
{
    procedure Foo();
}

interface IBar
{
    procedure Bar();
}

interface IFooBar extends IFoo, IBar
{
    procedure FooBar();
}

codeunit 10 TheImplementor implements IFooBar
{
    // Must implement Foo(), Bar(), and FooBar()
}
```

`TheImplementor` satisfies `IFoo`, `IBar`, and `IFooBar` — it can be assigned to a variable of any of those three interface types.

Circular references are not allowed and are caught by compiler rule AL0852.

______________________________________________________________________

## Type Testing and Casting

Introduced in BC 2024 release wave 2. Two operators allow runtime inspection of interface variables.

### is operator

Tests whether a value implements a given interface. Returns `Boolean`. Safe — never throws.

```al
procedure TestInterface(intf: Interface IFoo)
begin
    if intf is IBar then
        Message('This implementation also supports IBar');
end;
```

### as operator

Casts a value to another interface. Throws a runtime error if the source does not implement the target interface.

```al
procedure CastInterface(intf: Interface IFoo): Interface IBar
begin
    exit(intf as IBar);
end;
```

Always guard `as` with an `is` check before calling it. Blind casting without a prior `is` test is a runtime error waiting to happen.

### Variant support

Introduced in BC 2024 release wave 2. Both `is` and `as` also work on `Variant` values:

```al
procedure TestVariant(v: Variant)
begin
    if v is IBar then
        Message('Supports IBar');
end;

procedure CastVariant(v: Variant): Interface IBar
begin
    exit(v as IBar);  // throws if v doesn't implement IBar
end;
```

______________________________________________________________________

## List and Dictionary of Interfaces

Introduced in BC 2025 release wave 1 (runtime 15.0+). Interface types can be used as the element type in `List of [...]` and `Dictionary of [..., ...]` collections.

### List of Interface

```al
codeunit 50103 ShapeListDemo
{
    trigger OnRun()
    var
        ShapeList: List of [Interface IShape];
        Shape: Interface IShape;
        CircleShape: Codeunit Circle;
        SquareShape: Codeunit Square;
    begin
        ShapeList.Add(CircleShape);
        ShapeList.Add(SquareShape);
        foreach Shape in ShapeList do
            Message('The area of the shape is: %1', Shape.GetArea());
    end;
}
```

This allows building heterogeneous collections of polymorphic objects — all elements share the interface contract, but each may be a different underlying codeunit.

### Dictionary of Interface

A `Dictionary` can use an interface as its value type, keyed by any compatible type. Always assign a concrete codeunit to the interface variable before adding it — a default-initialized interface variable has no implementation bound and will throw at runtime if any method is called on it.

```al
codeunit 50120 AddressProviderRegistry
{
    procedure GetProviderMap(): Dictionary of [Integer, Interface IAddressProvider]
    var
        ProviderMap: Dictionary of [Integer, Interface IAddressProvider];
        CompanyProvider: Codeunit CompanyAddressProvider;
        PrivateProvider: Codeunit PrivateAddressProvider;
    begin
        ProviderMap.Add(0, CompanyProvider);
        ProviderMap.Add(1, PrivateProvider);
        exit(ProviderMap);
    end;
}
```

The System Application uses this pattern in the Telemetry Logger (`List of [Interface ...]`) — see the BCApps repository for production examples.

______________________________________________________________________

## Restrictions and Limitations

| Restriction                                                                    | Rule                                   |
| ------------------------------------------------------------------------------ | -------------------------------------- |
| Interfaces can only contain procedure declarations                             | AL0584, AL0585, AL0612                 |
| Cannot add methods to a published interface                                    | AS0066 (breaking change for AppSource) |
| Circular interface references not allowed                                      | AL0852                                 |
| Duplicate procedure implementations across multiple interfaces on one codeunit | AL0587, AL0675                         |
| Interface procedure names must not collide with built-in AL procedures         | AL0616                                 |

To add new methods to a published interface without modifying it, declare a new interface that inherits from the original using the `extends` keyword (BC 2024 wave 2+). Existing implementors of the original interface are unaffected and are not required to implement the new procedures — they simply cannot be assigned to a variable of the extending interface type. Only consumers that need the new methods adopt the extending interface.

______________________________________________________________________

## Design Guidelines

- Name interfaces with an `I` prefix — for example `IAddressProvider`, `IShippingCalculator`
- Keep each interface focused on a small number of closely related procedures (single responsibility) — smaller, specialized interfaces make `is`/`as` casting more predictable
- Avoid modifying a published interface (AS0066); create a new interface with `extends` that inherits the original instead
- Document the expected behavior contract for each declared procedure — the interface has no code, so the intent must live in comments or accompanying documentation
- Prefer concrete types when possible; rely on runtime `is`/`as` casting only when genuinely needed — when casting is necessary, always guard `as` with an `is` check immediately before it to avoid runtime errors
- Document interface inheritance hierarchies — when using `extends`, describe the type relationships so future maintainers understand which interface a variable satisfies
- Set `Extensible = true` on the binding enum so partners can add new implementations via enum extension

______________________________________________________________________

## When to Use and When Not to Use

### Use interfaces when

- Business logic must vary based on a runtime condition and the condition is modelled as an enum value
- Extensions provided by partners or customers need to supply alternative implementations
- Callers must be decoupled from the concrete codeunit types they call
- Building plugin-style architectures where the active strategy is selected by enum

### Do not use interfaces when

- There is only one implementation and no extensibility is planned — the added abstraction provides no benefit and increases cognitive overhead
- The goal is notification or observation rather than substitution — use the AL event system instead (see `AL_EVENT_SYSTEM_GUIDE.md`)
- The implementation will never vary across installations or runtime conditions

______________________________________________________________________

## Related Articles

- [AL Object Types Reference](AL_OBJECT_TYPES_REFERENCE.md) — object keyword reference including `interface` and `enum`
- [AL Event System Guide](AL_EVENT_SYSTEM_GUIDE.md) — when notification patterns suit better than substitution patterns
- [AL Extension Objects Guide](AL_EXTENSION_OBJECTS_GUIDE.md) — `enumextension` for adding values to extensible enums

______________________________________________________________________

## References

- Microsoft Learn: "Interfaces in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interfaces-in-al
- Microsoft Learn: "Using the `is` and `as` operators" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interfaces-is-as-operators
- Microsoft Learn: "Interface Extension Object" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interface-extension-object

______________________________________________________________________

## Changelog

| Date       | Version | Author            | Notes                                                                                                                                                                                  |
| ---------- | ------- | ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-06-15 | 1.0     | Claude Sonnet 4.6 | Initial article — full coverage from declaration through List of Interface                                                                                                             |
| 2026-06-16 | 1.1     | Claude Sonnet 4.6 | Add VS Code Go to Implementations tip; Variant is/as examples; Dictionary of Interface example; AL0616 rule; fix interfaceextension claim → extends pattern; expand Design Guidelines  |
| 2026-06-16 | 1.2     | Claude Sonnet 4.6 | Reviewer pass: add version tag to Variant section; fix Dictionary example (uninitialized interface bug); add extends non-implementor consequence; merge contradictory is/as guidelines |
