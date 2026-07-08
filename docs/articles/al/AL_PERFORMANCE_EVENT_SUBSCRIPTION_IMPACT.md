# AL Performance: Event Subscription Impact on Bulk Operations

**Category**: Best Practice
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Event Subscribers, ModifyAll, DeleteAll, Performance, Table Events, Row-by-Row

______________________________________________________________________

## Overview

Subscribing to table insert, modify, delete, or rename events forces the platform to switch from bulk SQL operations to row-by-row processing. A single event subscription on a high-volume table can turn a 1-statement SQL operation into 10,000 statements.

## Problem Statement

### What Problem Does This Solve?

`ModifyAll` and `DeleteAll` execute as a single SQL statement by default. If any extension subscribes to the corresponding table events, the platform must iterate record-by-record to fire the event for each row.

### When Does This Problem Occur?

Any time `ModifyAll` or `DeleteAll` is called on a table that has active table event subscribers — whether from your own app or from any other extension installed in the tenant environment.

### Impact

Severe performance regression on high-volume tables such as G/L Entry, Item Ledger Entry, Sales Line, and Purchase Line. 10,000 records processed by `ModifyAll` becomes 10,000 individual SQL statements instead of 1, creating timeouts and blocking under multi-user load.

## Solution

### Approach

Identify all table event subscriptions in your app, evaluate whether each is truly necessary on a per-row basis, and replace row-level table events with process-boundary events on calling codeunits wherever possible.

### Implementation Steps

**Events that trigger row-by-row execution on ModifyAll/DeleteAll**

When ANY extension in the environment subscribes to these events on a table, bulk operations degrade to row-by-row:

- `OnBeforeInsert` / `OnAfterInsert`
- `OnBeforeModify` / `OnAfterModify`
- `OnBeforeDelete` / `OnAfterDelete`
- `OnBeforeRename` / `OnAfterRename`

**Audit strategy — find all table event subscriptions in your app**

```al
// Search pattern in VS Code: Ctrl+Shift+F
// Pattern: [EventSubscriber(ObjectType::Table
// This finds all table event subscribers — review each for high-volume table necessity
```

**Decision checklist for each table event subscription**

1. Is the target table high-volume (G/L Entry, Item Ledger, Sales Line, etc.)?
1. Is this subscription truly needed for every row, or only for process boundaries?
1. Can the subscription be replaced with an IntegrationEvent on the posting codeunit?

### Key Points

- The performance impact only occurs if a subscriber is active — removing the subscription restores bulk operation performance
- The degradation is NOT limited to your own code — any extension in the tenant environment causes it
- `SetFilter` on the source record does NOT prevent the row-by-row switch — the platform still iterates all rows to evaluate each subscriber
- Subscribers on low-volume tables such as Setup tables or the Customer table have negligible impact
- Document the performance impact in a code comment when table events are unavoidable

## Examples

**Preferred alternative — process boundary events**

```al
// BAD — fires for every row modified by ModifyAll on Sales Line
[EventSubscriber(ObjectType::Table, Database::"Sales Line", 'OnAfterModify', '', true, true)]
local procedure SalesLine_OnAfterModify(var Rec: Record "Sales Line")
begin
    SyncToExternalSystem(Rec);
end;

// GOOD — fires once per sales order post, not per line
[EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post", 'OnAfterPostSalesOrder', '', true, true)]
local procedure SalesPost_OnAfterPostSalesOrder(var SalesHeader: Record "Sales Header")
begin
    SyncToExternalSystem(SalesHeader);
end;
```

**When table events are unavoidable**

```al
// Document the performance impact and add telemetry for batch paths
[EventSubscriber(ObjectType::Table, Database::"Sales Line", 'OnAfterModify', '', true, true)]
local procedure SalesLine_OnAfterModify(var Rec: Record "Sales Line")
var
    Dims: Dictionary of [Text, Text];
begin
    // NOTE: This subscriber causes row-by-row processing on ModifyAll.
    // Required for audit logging where each row change must be captured.
    // Acceptable because this table is medium-volume in this tenant context.
    Dims.Add('SalesLineNo', Format(Rec."Line No."));
    Session.LogMessage('MyApp-AUDIT01', 'Sales Line Modified',
        Verbosity::Verbose, DataClassification::SystemMetadata,
        TelemetryScope::ExtensionPublisher, Dims);
    AuditLineChange(Rec);
end;
```

## Use Cases

- **Use table events**: when audit logging requires capturing every individual row change
- **Use table events**: when the trigger logic depends on field values that vary per row and cannot be determined at the process level
- **Do not use table events**: when a process-level event on the calling codeunit would suffice — such as `OnAfterPostSalesOrder` instead of `OnAfterModify` on Sales Line
- **Do not use table events**: on G/L Entry, Item Ledger Entry, Value Entry, Sales Line, or Purchase Line without documented justification and measured performance baseline

## Related Knowledge

- `AL_PERFORMANCE_PAGE_PATTERNS.md` — other row-by-row anti-patterns in page triggers
- `AL_EVENT_SYSTEM_GUIDE.md` — full event system reference and event type selection
- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — logging performance impact via Session.LogMessage

## References

- Microsoft Learn: "Performance in Business Central" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/performance/performance-developer
- Microsoft Learn: "AL Table Events" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-event-types
