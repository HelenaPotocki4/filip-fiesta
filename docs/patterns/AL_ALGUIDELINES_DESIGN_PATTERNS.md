# AL ALGuidelines Design Patterns Reference

**Category**: Pattern
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Design Patterns, ALGuidelines, Command Queue, Event Bridge, Facade, Template Method, No. Series, API Fieldset, Generic Method

______________________________________________________________________

## Overview

ALGuidelines.dev documents 9 canonical design patterns for AL development. This article is a concise reference for all 9 — purpose, when to use, and a minimal code example for those that benefit from one.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

AL developers solve recurring architectural problems (queuing, dispatching, number generation, external API wrapping) from scratch each time, with inconsistent results. Each developer invents a slightly different solution, making the codebase harder to maintain and review.

### When Does This Problem Occur?

Any extension with complex business logic, external integrations, or multi-component architecture. Common scenarios include building a new posting engine, wrapping an external API, or designing a multi-tenant SaaS feature.

### Impact

- Duplicated code across features solving the same structural problem
- Inconsistent error handling at integration boundaries
- Hard-to-extend designs that require modification of core codeunits for new variants
- Missing retry and audit trail capabilities in long-running operations
- Tight coupling between orchestration logic and implementation details

______________________________________________________________________

## Solution

### Approach

Apply the appropriate ALGuidelines pattern from the 9 canonical patterns. Three patterns (Delegate API Operation, Generic Method, Template Method) require the Interface + Enum polymorphism pattern. Two patterns (Command Queue, No. Series) have BC-specific infrastructure to leverage directly.

### Key Points

- Patterns 3, 7, 9 require the Interface + Enum polymorphism pattern (`AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md`)
- Pattern 2 (Command Queue) and Pattern 8 (No. Series) have BC-specific infrastructure to leverage
- Pattern 4 (Error Handling) must use `DataClassification::SystemMetadata` in `Session.LogMessage`
- Pattern 6 (Facade) reduces coupling between calling code and implementation details
- These patterns are not mutually exclusive — complex features often combine 2–3 patterns

______________________________________________________________________

## Examples

### Pattern 1: API Register Fieldset

**Purpose**: Register and expose fields through APIs using a central mechanism. Prevents ad-hoc field exposure and makes the API surface controllable without code deployment.

```al
// Central fieldset registration — consistent API field management
// Each feature registers its fields; API page reads the registry
codeunit 50100 "API Fieldset Registry"
{
    procedure RegisterFields(var FieldList: List of [Integer])
    begin
        FieldList.Add(Database::"Sales Header");
        // ... add field IDs consistently
    end;
}
```

**Use when**: building a multi-tenant SaaS app where the API surface must be controllable without deploying new code; when multiple features contribute fields to a shared API endpoint.

______________________________________________________________________

### Pattern 2: Command Queue

**Purpose**: Decouple request submission from execution. Producer inserts a command record; consumer processes it asynchronously via Job Queue. Provides built-in audit trail and retry capability.

```al
// Command queue table
table 50100 "Command Queue"
{
    fields
    {
        field(1; Id; Integer) { AutoIncrement = true; }
        field(2; "Command Type"; Enum "Command Type") { }
        field(3; Payload; Blob) { }
        field(4; Status; Enum "Command Status") { }
        field(5; "Created At"; DateTime) { }
    }
}

// Producer — submit command to queue
procedure QueueCommand(CommandType: Enum "Command Type"; Payload: Text)
var
    Cmd: Record "Command Queue";
    OutStr: OutStream;
begin
    Cmd.Init();
    Cmd."Command Type" := CommandType;
    Cmd."Created At" := CurrentDateTime();
    Cmd.Status := Cmd.Status::Pending;
    Cmd.Payload.CreateOutStream(OutStr);
    OutStr.WriteText(Payload);
    Cmd.Insert(true);
end;
```

**Consumer**: A Job Queue codeunit reads `Pending` commands, processes each one, and sets `Status` to `Processed` or `Failed`. Failed commands can be retried by resetting `Status` to `Pending`.

**Use when**: long-running operations initiated by user action; retry-safe processing with audit trail requirements; fire-and-forget external API calls that must not block the UI.

______________________________________________________________________

### Pattern 3: Delegate API Operation

**Purpose**: Central dispatcher routes API operations to specialized handler codeunits based on operation type. Uses Interface + Enum polymorphism to eliminate case/if dispatch chains.

```al
codeunit 50200 "API Operation Dispatcher"
{
    procedure Dispatch(OperationType: Enum "API Operation"; Payload: Text): Text
    var
        Handler: Interface "IApiOperationHandler";
    begin
        Handler := OperationType;      // Interface + Enum polymorphism — no case statement needed
        exit(Handler.Execute(Payload));
    end;
}
```

**Use when**: complex APIs where different record types or operation types need different handling logic; replacing a long `case OperationType of` dispatch block; making API handlers independently testable.

______________________________________________________________________

### Pattern 4: Error Handling Pattern

**Purpose**: Consistent catch-log-communicate pattern at every process boundary. Ensures all failures are logged to telemetry before being surfaced to the user.

```al
// Always: (1) catch at outermost boundary, (2) log to telemetry, (3) surface actionable error
procedure ProcessOrder(var SalesHeader: Record "Sales Header")
var
    Dims: Dictionary of [Text, Text];
begin
    if not TryProcessOrder(SalesHeader) then begin
        Dims.Add('OrderNo', SalesHeader."No.");
        Dims.Add('ErrorText', GetLastErrorText());
        Session.LogMessage('MyApp-ERR10', 'Order processing failed',
            Verbosity::Error, DataClassification::SystemMetadata,
            TelemetryScope::ExtensionPublisher, Dims);
        Error(GetLastErrorText());    // Or use ErrorInfo for actionable errors
    end;
end;

[TryFunction]
local procedure TryProcessOrder(var SalesHeader: Record "Sales Header")
begin
    // ... actual processing logic that may throw
end;
```

**Use when**: any procedure that touches external systems, posts documents, or performs multi-step operations. Always log before surfacing — the log is the only way to diagnose failures after the fact.

______________________________________________________________________

### Pattern 5: Event Bridge

**Purpose**: Connect BC system components via events rather than direct calls. A bridge codeunit subscribes to a source event and routes to the target module — decoupling legacy components from new extension code.

```al
// Bridge codeunit — subscribes to legacy module event, calls new module
[EventSubscriber(ObjectType::Codeunit, Codeunit::"Legacy Posting", 'OnAfterPost', '', true, true)]
local procedure LegacyPost_Bridge(var EntryNo: Integer)
var
    NewModule: Codeunit "New Integration Module";
begin
    NewModule.HandlePostedEntry(EntryNo);   // Bridge translates and routes
end;
```

**Use when**: decoupling legacy BC modules from new extension code without modifying the legacy module; connecting two modules that must not have a compile-time dependency on each other; migrating from a monolithic codeunit to a modular architecture.

______________________________________________________________________

### Pattern 6: Facade

**Purpose**: Simplified interface to a complex subsystem. Exposes 3–5 high-level methods that orchestrate many lower-level calls. Calling code only needs to know the facade.

```al
codeunit 50300 "Sales Posting Facade"
{
    // Simple high-level methods — hides complexity of Sales-Post, Sales-Calc-Discount, etc.
    procedure PostOrder(var SalesHeader: Record "Sales Header")
    begin
        ValidateOrder(SalesHeader);       // Internal method — calls multiple validators
        ApplyDiscounts(SalesHeader);      // Internal method
        InvokePosting(SalesHeader);       // Internal method — calls Sales-Post
        NotifyIntegrations(SalesHeader);  // Internal method — fires events
    end;

    procedure QuoteToOrder(var SalesHeader: Record "Sales Header")
    begin
        // ... orchestration of quote conversion steps
    end;

    local procedure ValidateOrder(var SalesHeader: Record "Sales Header")
    begin
        // ... multiple validation calls hidden from callers
    end;
}
```

**Use when**: wrapping complex posting engines, external API clients, or multi-step business processes; any codeunit that orchestrates more than 3 subsystems; making a complex API testable by substituting the facade in tests.

______________________________________________________________________

### Pattern 7: Generic Method

**Purpose**: Reusable procedure that accepts varied input through parameters or interfaces. Reduces duplication across similar operations on different record types.

```al
// Generic validation — works on any record with a status field via interface
procedure ValidateStatus(Handler: Interface "IStatusValidatable"; RecordId: RecordId)
begin
    if not Handler.IsValidForPosting() then
        Error(Handler.GetValidationError());
end;
```

**Use when**: utility codeunits with common validation logic applied to multiple record types; any procedure that currently has near-identical implementations for 2+ record types.

______________________________________________________________________

### Pattern 8: No. Series

**Purpose**: Wrap BC No. Series for centralized sequential number generation. Never implement custom number sequences directly — use the BC infrastructure to get gap-free, audit-safe, configurable numbering.

```al
procedure GetNextOrderNo(var MySetup: Record "My Setup"): Code[20]
var
    NoSeriesMgt: Codeunit NoSeriesManagement;
begin
    // Always use BC No. Series infrastructure for gap-free regulatory numbers
    exit(NoSeriesMgt.GetNextNo(MySetup."Order Nos.", WorkDate(), true));
end;
```

**Use when**: any document, entry, or record that requires a user-visible sequential number; any scenario where the number series must be configurable by end users without code deployment.

**Do NOT use `NumberSequence`** (which allows gaps) for regulatory or audit-required numbered series. Use `NumberSequence` only for high-volume technical identifiers where gaps are acceptable.

______________________________________________________________________

### Pattern 9: Template Method

**Purpose**: Define an algorithm skeleton in a base procedure; specific steps are overridable via interface methods. The overall sequence is fixed; the variable parts are pluggable.

```al
// Base posting algorithm — fixed sequence, overridable steps via interface
codeunit 50400 "Base Document Poster"
{
    procedure Post(var DocHeader: Record "My Document Header")
    var
        Strategy: Interface "IPostingStrategy";
    begin
        Strategy := DocHeader."Document Type";    // Enum drives implementation

        ValidateHeader(DocHeader);                  // Fixed step 1
        Strategy.CalculateAmounts(DocHeader);       // Variable step 2
        CreateLedgerEntries(DocHeader, Strategy);   // Fixed step 3
        Strategy.PostAdditionalEntries(DocHeader);  // Variable step 4
        FinalizeDocument(DocHeader);                // Fixed step 5
    end;

    local procedure ValidateHeader(var DocHeader: Record "My Document Header")
    begin
        // ... common validation for all document types
    end;

    local procedure CreateLedgerEntries(var DocHeader: Record "My Document Header"; Strategy: Interface "IPostingStrategy")
    begin
        // ... common ledger entry creation
    end;
}
```

**Use when**: posting engines where the overall flow is fixed but specific calculations vary by document type; import/export processors with shared structure but varying field mappings; any algorithm with a stable skeleton and variable steps.

______________________________________________________________________

## Pattern Selection Guide

| Scenario                                    | Pattern                    |
| ------------------------------------------- | -------------------------- |
| Long-running or retry-safe operation        | Command Queue (2)          |
| Complex multi-operation API                 | Delegate API Operation (3) |
| Any procedure calling external systems      | Error Handling (4)         |
| Decoupling legacy and new modules           | Event Bridge (5)           |
| Wrapping complex subsystem for callers      | Facade (6)                 |
| Same logic applied to multiple record types | Generic Method (7)         |
| User-visible sequential document numbers    | No. Series (8)             |
| Fixed algorithm, variable steps by type     | Template Method (9)        |
| Controllable API field surface              | API Register Fieldset (1)  |

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Apply Command Queue: any long-running or retry-safe operation initiated by user action
- Apply Facade: any codeunit that orchestrates more than 3 subsystems
- Apply No. Series: every document number, entry number, or batch number in a BC extension
- Apply Template Method: posting engines, import/export processors with shared structure but varying logic
- Apply Error Handling: all public procedures at process boundaries — especially those calling external systems

### When NOT to Apply This Knowledge

- Don't apply Template Method when behavior never varies — a direct procedure call is simpler
- Don't apply Command Queue when the operation is fast enough to run synchronously without user impact
- Don't implement custom number generation — always use Pattern 8 (No. Series) or `NumberSequence` as appropriate
- Don't apply all 9 patterns to every feature — choose the pattern that matches the structural problem

______________________________________________________________________

## Related Knowledge

- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — required for patterns 3, 7, 9
- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — required for pattern 4 (correct Session.LogMessage usage)
- `AL_LOCKING_PATTERNS.md` — No. Series (pattern 8) vs NumberSequence for high-volume scenarios

______________________________________________________________________

## References

- ALGuidelines.dev: "Design Patterns" — alguidelines.dev/docs/patterns
- Microsoft Learn: "NoSeriesManagement Codeunit" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/noseriesmanagement/noseriesmanagement-data-type
- Microsoft Learn: "Interfaces in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interfaces-in-al
