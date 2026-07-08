# AL Façade Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, Facade, Subsystem, Access Modifier, Public, Internal, Decoupling, Encapsulation, Architecture, Codeunit
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The Façade pattern provides a unified, stable public API to a single subsystem or a collection of potentially complex internal objects. In AL it is implemented as two paired codeunits: a public-facing façade that exposes only what external consumers need, and an internal implementation codeunit that holds all the real logic. The implementation can be freely rewritten — no external consumer ever sees or depends on it.

This is a structural pattern from the Gang of Four, adapted to AL's `Access` modifier system.

______________________________________________________________________

## Problem Statement

### Complexity Management

As subsystems evolve they accumulate internal state, helper procedures, and intermediate types that have no business being part of a public contract. Exposing all of that to external callers makes the API impossible to document, difficult to understand, and expensive to change. A façade hides that complexity behind a clean, minimal interface that external consumers can reason about without knowing anything about the internals.

### Maintainability Constraints

Public APIs in AL cannot change without deprecation cycles. If the implementation codeunit is `Access = Public`, any refactor — parameter rename, logic reorganisation, extracted helper — becomes a potentially breaking change for every extension that took a dependency. Isolating the implementation behind `Access = Internal` means the internal surface can be refactored freely; the only contract that matters is the façade's public procedures.

______________________________________________________________________

## When to Use

- Building a **subsystem module** analogous to a BC System Application module (e.g., cryptography, encoding, image processing, Azure Blob Services).
- The internal implementation is **likely to change**: performance improvements, third-party library swaps, or algorithm upgrades are expected over time.
- You need a **clean, documented public API** that hides internal complexity from ISV extensions or other modules.
- The codeunit will be consumed by other extensions, and you want to prevent consumers from taking direct dependencies on implementation details.

______________________________________________________________________

## When NOT to Use

- **Simple, single-purpose codeunits** with no subsystem complexity — the two-codeunit overhead adds no benefit.
- **Highly extensible subsystems** where the implementation details need to be exposed for overriding: hiding them behind a façade makes extensibility harder, requiring additional design work (e.g., event hooks or interface extraction).
- Internal utilities consumed only within the same extension — `Access = Internal` on a single codeunit is sufficient without a separate façade.

______________________________________________________________________

## The Pattern

### Structure

```text
External Consumer
       │
       ▼
┌──────────────────────────────────┐
│  Façade Codeunit                 │  Access = Public
│  e.g. "Image"                    │  — entry point only
│  delegates every call ──────────►│
└──────────────────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────┐
                    │  Implementation Codeunit          │  Access = Internal
                    │  e.g. "Image Impl."               │  — all real logic
                    └──────────────────────────────────┘
```

### Key Components

| Component                   | Role                                                                                               |
| --------------------------- | -------------------------------------------------------------------------------------------------- |
| **Façade codeunit**         | `Access = Public`; exposes the public contract; contains only delegation logic — no business logic |
| **Implementation codeunit** | `Access = Internal`; contains all real logic; never referenced directly by external consumers      |

### Rules

1. The façade codeunit must declare `Access = Public` and contain **only** procedure stubs that delegate to the implementation codeunit. No business logic lives here.
1. The implementation codeunit must declare `Access = Internal`. External extensions cannot reference it.
1. The façade holds an instance variable of the implementation codeunit — delegation is done through that variable, not through `Codeunit.Run` or a static reference.
1. Public procedures on the façade mirror the implementation's public-facing procedures one-to-one.

### Naming Convention

The façade takes the clean, user-facing name. The implementation appends ` Impl.`:

| Façade                    | Implementation                  |
| ------------------------- | ------------------------------- |
| `Image`                   | `Image Impl.`                   |
| `Cryptography Management` | `Cryptography Management Impl.` |
| `Base64 Convert`          | `Base64 Convert Impl.`          |
| `Azure Blob Services`     | `Azure Blob Services Impl.`     |

______________________________________________________________________

## Example

### Façade Codeunit

```al
codeunit 3971 Image
{
    Access = Public;

    var
        ImageImpl: Codeunit "Image Impl.";

    procedure FromStream(InStream: InStream)
    begin
        ImageImpl.FromStream(InStream);
    end;

    procedure GetWidth(): Integer
    begin
        exit(ImageImpl.GetWidth());
    end;

    procedure GetHeight(): Integer
    begin
        exit(ImageImpl.GetHeight());
    end;

    procedure ToStream(OutStream: OutStream)
    begin
        ImageImpl.ToStream(OutStream);
    end;
}
```

The façade contains no logic — every procedure is a one-line delegation. If a consumer calls `Image.GetWidth()`, they depend only on this contract, never on how the width is stored or computed.

### Implementation Codeunit

```al
codeunit 3970 "Image Impl."
{
    Access = Internal;

    var
        TempBlob: Codeunit "Temp Blob";
        Width: Integer;
        Height: Integer;

    procedure FromStream(InStream: InStream)
    var
        OutStream: OutStream;
    begin
        TempBlob.CreateOutStream(OutStream);
        CopyStream(OutStream, InStream);
        ParseDimensions();
    end;

    procedure GetWidth(): Integer
    begin
        exit(Width);
    end;

    procedure GetHeight(): Integer
    begin
        exit(Height);
    end;

    procedure ToStream(OutStream: OutStream)
    var
        InStream: InStream;
    begin
        TempBlob.CreateInStream(InStream);
        CopyStream(OutStream, InStream);
    end;

    local procedure ParseDimensions()
    begin
        // Internal detail — reads Width and Height from the stored blob.
        // Callers never know this step exists.
    end;
}
```

The implementation codeunit can be completely rewritten — replace `TempBlob` with a different storage strategy, change `ParseDimensions`, add caching — without touching the façade or affecting any consumer.

### Consumer Usage

```al
codeunit 50200 "Image Processor"
{
    procedure ResizeFromIncomingStream(InStream: InStream)
    var
        Image: Codeunit Image;
    begin
        Image.FromStream(InStream);
        // Consumer works with Width/Height through the façade.
        // "Image Impl." is invisible; the compiler blocks direct references.
        Message('Dimensions: %1 x %2', Image.GetWidth(), Image.GetHeight());
    end;
}
```

Attempting to reference `Codeunit "Image Impl."` from outside the module is a compile error because `Access = Internal` restricts visibility to the defining extension.

______________________________________________________________________

## Benefits

| Benefit             | Description                                                                                                         |
| ------------------- | ------------------------------------------------------------------------------------------------------------------- |
| **Decoupling**      | External consumers cannot take dependencies on internal implementation details — the compiler enforces this         |
| **Encapsulation**   | Implementation complexity is hidden behind the façade; consumers need only read the façade's documentation          |
| **Maintainability** | The implementation codeunit can be completely rewritten without deprecation cycles or breaking changes              |
| **Readability**     | Developers understand the subsystem by reading the façade — short, delegation-only procedures are self-documenting  |
| **Testability**     | Tests target the public contract through façade methods; implementation internals can change without breaking tests |

______________________________________________________________________

## Related Articles

- `AL_EXTENSION_OBJECTS_GUIDE.md` — access modifiers (`Public`, `Internal`, `Local`) in AL objects
- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — interface and enum pairing: when to use an interface instead of a façade pair
- `AL_PATTERN_EVENT_BRIDGE.md` — related structural pattern: stable event surface across multiple implementations
- `AL_PATTERN_GENERIC_METHOD.md` — related behavioral pattern: one method, one codeunit with UI, event, and Do layers
- `AL_PATTERN_COMMAND_QUEUE.md` — related pattern: in-memory command queue for sequential batch operations
