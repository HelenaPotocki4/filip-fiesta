# AL Interface + Enum Polymorphism Pattern

**Category**: Pattern
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Interface, Enum, Polymorphism, Architecture, Modern AL

______________________________________________________________________

## Overview

The interface + extensible enum pattern is the primary modern AL architectural mechanism for polymorphism. It eliminates if/case dispatch chains, enables third-party extensions to add behaviors without modifying existing code, and makes logic swappable for testing.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Dispatch chains (`case ShippingMethod of ShippingMethod::Standard: ...; ShippingMethod::Express: ...;`) are closed to extension. A third-party app cannot add a new shipping method without modifying the dispatch codeunit.

### When Does This Problem Occur?

Any time behavior varies by a field value (type, method, strategy) and the system must be extensible by external apps.

### Impact

- Extension authors cannot add new variants without touching core codeunits
- Every new behavior type requires modifying the original dispatch codeunit
- Unit testing requires real enum values — no injection point for mocks

______________________________________________________________________

## Solution

### Approach

Three components work together: an interface declares the contract, an extensible enum declares which codeunit implements that contract per value, and each implementation codeunit satisfies the interface. The dispatch site assigns the enum to an interface variable — the platform resolves the implementation automatically with no case/if block.

### Implementation Steps

1. **Declare the interface** — defines the behavioral contract all implementations must satisfy.
1. **Declare an extensible enum with `Implementation`** — maps each enum value to a codeunit.
1. **Implement a codeunit per enum value** — each codeunit carries the `implements` keyword.
1. **Dispatch without case/if** — assign the enum variable to an interface variable and call through the interface.

### Key Points

- `Extensible = true` is required on the enum (it is the default for enums, but make it explicit)
- Every enum value must declare an `Implementation` for each interface the enum implements
- Do NOT add methods to a published interface — AppSourceCop rule AS0066 flags this as a breaking change
- From BC 2024 wave 2 (BC25+): use `interfaceextension` objects to add new methods without breaking existing implementers
- The enum type and the interface type must be referenced using the same name string consistently

______________________________________________________________________

## Examples

### Example 1: Anti-Pattern — Closed Case Dispatch

**Context**: A dispatch codeunit uses a case statement on a shipping method field. Any third-party extension must modify this codeunit to add a new shipping method.

```al
// BAD — closed to extension; third-party apps cannot add a new method
case Rec."Shipping Method" of
    "Shipping Method"::Standard:
        Cost := Rec.Quantity * 1.5;
    "Shipping Method"::Express:
        Cost := Rec.Quantity * 4.0;
end;
```

**Explanation**: Adding a new shipping method requires editing the core codeunit. In an AppSource context this is not possible for extension authors.

### Example 2: Step 1 — Declare the Interface

**Context**: Define the behavioral contract that all shipping method implementations must satisfy.

```al
interface "IShippingMethod"
{
    procedure GetDescription(): Text;
    procedure CalculateCost(Qty: Decimal): Decimal;
}
```

**Explanation**: The interface names the methods. Every codeunit that claims to implement `"IShippingMethod"` must provide both procedures.

### Example 3: Step 2 — Declare an Extensible Enum with Implementation

**Context**: Each enum value maps to a specific codeunit that implements the interface.

```al
enum 50100 "Shipping Method" implements "IShippingMethod"
{
    Extensible = true;

    value(0; Standard)
    {
        Caption = 'Standard';
        Implementation = "IShippingMethod" = "Standard Shipping CU";
    }
    value(1; Express)
    {
        Caption = 'Express';
        Implementation = "IShippingMethod" = "Express Shipping CU";
    }
}
```

**Explanation**: `Extensible = true` allows other apps to add enum values via `enumextension`. Each new value must also declare an `Implementation`, giving third-party authors full control over their own behavior.

### Example 4: Step 3 — Implement a Codeunit per Enum Value

**Context**: Each shipping method codeunit carries `implements` and provides the two procedures.

```al
codeunit 50101 "Standard Shipping CU" implements "IShippingMethod"
{
    procedure GetDescription(): Text
    begin
        exit('Standard (5–7 days)');
    end;

    procedure CalculateCost(Qty: Decimal): Decimal
    begin
        exit(Qty * 1.5);
    end;
}
```

**Explanation**: The compiler enforces that both `GetDescription` and `CalculateCost` are present with the correct signatures. Any mismatch is a compile-time error, not a runtime surprise.

### Example 5: Step 4 — Dispatch Without case/if

**Context**: The calling code assigns the enum value to an interface variable. The platform resolves the correct codeunit automatically.

```al
var
    ShippingMethod: Enum "Shipping Method";
    Handler: Interface "IShippingMethod";
    Cost: Decimal;
begin
    ShippingMethod := Rec."Shipping Method";
    Handler := ShippingMethod;                        // Assigns interface impl automatically
    Cost := Handler.CalculateCost(Rec.Quantity);
end;
```

**Explanation**: No `case` statement is needed. Adding a new shipping method requires only a new `enumextension` value and its corresponding codeunit — the dispatch site is never touched.

### Example 6: Testability with a Mock Enum Value

**Context**: A test codeunit adds a mock enum value that returns controlled values without calling real shipping logic.

```al
// In test code — enumextension adds a test-only value
enumextension 50199 "Shipping Method Test Ext" extends "Shipping Method"
{
    value(99; TestMock)
    {
        Caption = 'Test Mock';
        Implementation = "IShippingMethod" = "Mock Shipping CU";
    }
}

codeunit 50199 "Mock Shipping CU" implements "IShippingMethod"
{
    procedure GetDescription(): Text
    begin
        exit('Mock');
    end;

    procedure CalculateCost(Qty: Decimal): Decimal
    begin
        exit(0);    // Controlled return value for testing
    end;
}
```

**Explanation**: Tests inject the mock value without modifying any production code. The dispatch site calls through the interface and receives the mock's controlled output.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Use when: varying behavior by type, method, or strategy that must be extensible by third parties
- Use when: replacing any `case FieldValue of ... end;` dispatch block in a published module
- Use when: logic needs to be swappable in automated tests without database-stored configuration

### When NOT to Apply This Knowledge

- Don't use when: behavior will never vary (single fixed implementation with no extension scenario)
- Don't use when: the enum is not extensible (legacy Option field — cannot implement interfaces)
- Don't use when: the object is internal and has no extension audience

______________________________________________________________________

## Related Knowledge

- `AL_OBJECT_TYPES_REFERENCE.md` — codeunit, enum, and interface object type syntax
- `AL_DIRECT_CALLS_VS_EVENTSUBSCRIBERS_PATTERN.md` — same-app extensibility decisions
- `AL_MODERN_DATA_TYPES_GUIDE.md` — enum vs Option field preference

______________________________________________________________________

## References

- Microsoft Learn: "Interfaces in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interfaces-in-al
- AppSourceCop AS0066: Adding interface methods is a breaking change
- ALGuidelines.dev: Enum + Interface pattern
