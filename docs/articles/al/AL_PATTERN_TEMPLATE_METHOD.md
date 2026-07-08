# AL Template Method Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, Template Method, Interface, Algorithm, Posting, Export, Readability, Extensibility, Pattern, Codeunit, Polymorphism
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The Template Method pattern defines the skeleton of an algorithm once in a template codeunit and delegates the variable steps to an interface. Each implementation codeunit fills in the steps for its specific case. The algorithm structure never changes; only the details vary.

In AL, the pattern replaces growing `case` or `if-else` branches — where every new export type, posting variant, or report format adds another arm — with a stable procedure that operates through an interface contract. Adding a new variant requires only a new implementation codeunit; the template codeunit is never modified.

______________________________________________________________________

## Problem Statement

### Growing Case Branches

A single codeunit handles multiple variants of the same operation by switching on a type field:

```al
codeunit 50010 ExportSalesLines
{
    procedure ExportData(SalesHeader: Record "Sales Header"; SalesLine: Record "Sales Line")
    begin
        if not SalesHeader.CheckData() then
            exit;
        repeat
            case SalesHeader.ExportType of
                Enum::ExportType::A:
                    GenerateLineTypeA(SalesLine);
                Enum::ExportType::B:
                    GenerateLineTypeB(SalesLine);
            end;
        until SalesLine.Next() = 0;

        case SalesHeader.ExportType of
            Enum::ExportType::A:
                WriteToFile();
            Enum::ExportType::B:
                SendToWebService();
        end;
    end;
}
```

Every new export type adds one branch to every `case` block. Readability degrades linearly. The algorithm — validate, iterate lines, finish — is repeated implicitly across branches rather than stated once.

### Inconsistent Implementations

When multiple developers solve the same type of problem (posting, printing, exporting) independently, each writes a slightly different control flow. Validation happens in different orders, loops use different exit conditions, cleanup is sometimes skipped. The result is a codebase with N versions of the same algorithm that must be maintained separately.

______________________________________________________________________

## When to Use

- Multiple operations share an **identical logical workflow** — the same sequence of steps — but each step is implemented differently per variant (post order A vs. post order B, export to file vs. export to web service).
- Adding a **new variant** should not require modifying the core algorithm — only a new implementation codeunit and enum value.
- The variants have **sufficient commonality** — they all need validation, line iteration, and a finish step, for example.
- You want to **enforce consistency** across a team: everyone implementing a new variant writes the same contract, in the same order.

______________________________________________________________________

## When NOT to Use

- **Substantially different problem domains** — if variant A exports header-and-line data while variant B exports header-only data, the interface cannot represent both accurately. The forced shared contract becomes a lie. Create separate templates or skip the pattern.
- **Single-variant operations** — if there is only one implementation and no realistic expectation of more, the indirection adds complexity with no benefit.
- **Simple helpers with no workflow** — short utility procedures with no validation-iterate-finish structure do not need a template skeleton.

______________________________________________________________________

## The Pattern

The pattern has three components.

### 1. Interface — the contract

The interface declares every step of the algorithm as a procedure. Implementations must provide all of them.

```al
interface IDataExport
{
    procedure CheckData(): Boolean
    procedure GetLinesToExport(): Boolean
    procedure ExportLine()
    procedure NextLine(): Boolean
    procedure Finish()
}
```

Each procedure maps to one step of the algorithm. The interface is the authoritative definition of what "an export" consists of.

### 2. Template Codeunit — the algorithm skeleton

The template codeunit contains the algorithm once. It accepts an `Interface` parameter and calls the steps in the fixed order.

```al
codeunit 50000 ExportTemplate
{
    procedure ExportData(Export: Interface IDataExport)
    begin
        if not Export.CheckData() then
            exit;
        if Export.GetLinesToExport() then
            repeat
                Export.ExportLine();
            until not Export.NextLine();
        Export.Finish();
    end;
}
```

The template codeunit has no knowledge of any concrete implementation. It will never need to change when a new variant is added.

### 3. Implementation Codeunit — the specific steps

Each variant is a separate codeunit that implements the interface. It provides setup procedures for its specific context and fills in every interface method.

```al
codeunit 50001 SalesHeaderExport implements IDataExport
{
    procedure SetSalesHeader(DocType: Enum "Sales Document Type"; No: Code[10])
    begin
        SalesHeader.Get(DocType, No);
    end;

    procedure CheckData(): Boolean
    begin
        SalesHeader.TestField(Status, Enum::"Sales Document Status"::Released);
        exit(true); // TestField throws on failure — reaching here means validation passed
    end;

    procedure GetLinesToExport(): Boolean
    begin
        SalesLines.SetRange("Document Type", SalesHeader."Document Type");
        SalesLines.SetRange("Document No.", SalesHeader."No.");
        exit(SalesLines.FindSet());
    end;

    procedure ExportLine()
    begin
        // Generate export data for the current line.
    end;

    procedure NextLine(): Boolean
    begin
        exit(SalesLines.Next() <> 0);
    end;

    procedure Finish()
    begin
        // Send or save the assembled data.
    end;

    var
        SalesHeader: Record "Sales Header";
        SalesLines: Record "Sales Line";
}
```

______________________________________________________________________

## Example

### Caller Codeunit

The caller sets up the specific implementation, assigns it to the interface variable, and hands it to the template.

```al
codeunit 50002 ExportOrders
{
    procedure ExportOrder(DocType: Enum "Sales Document Type"; No: Code[10])
    var
        Export: Codeunit ExportTemplate;
        ExportImpl: Codeunit SalesHeaderExport;
        ExportInt: Interface IDataExport;
    begin
        ExportImpl.SetSalesHeader(DocType, No);
        ExportInt := ExportImpl;
        Export.ExportData(ExportInt);
    end;
}
```

The template codeunit receives only the interface. It runs the algorithm — validate, iterate lines, finish — without knowing whether the data goes to a file, a web service, or anywhere else.

### Adding a Second Variant

To add a purchase order export: create `PurchaseHeaderExport implements IDataExport`, implement the five procedures, and call `Export.ExportData(ExportInt)` from its caller. The template codeunit and the interface are unchanged.

______________________________________________________________________

## Benefits

| Benefit                     | Description                                                                                                                                              |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Readability**             | The algorithm is stated once in plain AL — validate, get lines, export each line, finish. No branching obscures the structure.                           |
| **Open/Closed**             | The template codeunit is open for extension (new implementations) and closed for modification (no case branches to add).                                 |
| **Consistency**             | All team members implementing a new variant write to the same interface contract in the same order — structural divergence is prevented by the compiler. |
| **Focused implementations** | Each implementation codeunit answers one question: "what are the specific steps for this variant?" The orchestration is handled elsewhere.               |
| **Testability**             | Each implementation can be tested in isolation by passing a mock or stub through the interface.                                                          |

______________________________________________________________________

## Related Articles

- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — using interfaces and enums together to dispatch implementations without case branches
- `AL_PROCEDURES_METHODS_GUIDE.md` — AL procedure types, access modifiers, and parameter passing conventions
- `AL_PATTERN_GENERIC_METHOD.md` — related behavioral pattern: single-method codeunit with event hooks and IsHandled override mechanism
- `AL_PATTERN_FACADE.md` — related structural pattern: public façade codeunit hiding an internal implementation
- `AL_PATTERN_EVENT_BRIDGE.md` — related structural pattern: stable event surface bridging multiple codeunit implementations
