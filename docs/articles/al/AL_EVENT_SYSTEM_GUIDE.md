# AL Event System Guide

**Category**: Other
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Events, IntegrationEvent, BusinessEvent, EventSubscriber, Publisher, Subscriber, SkipOnMissingLicense

______________________________________________________________________

## Overview

Complete reference for the AL event system. Events are the primary extensibility mechanism in BC — they allow extensions to react to business logic without modifying the original code. This guide covers all event types, declaration syntax, subscription syntax, and key behavioral rules.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Developers are unsure which event type to use, how to declare publishers vs raise them, and how to handle edge cases like missing permissions or missing licenses in subscribers.

### When Does This Problem Occur?

Any time an extension needs to react to or hook into BC business logic. Common scenarios include extending the Sales posting flow, syncing records to external systems on change, or making base-app behavior configurable by subscribers.

### Impact

- Wrong event type used (e.g., `BusinessEvent` where `IntegrationEvent` was intended) leads to semantic confusion and incorrect subscriber behavior
- Missing `SkipOnMissingLicense = true` causes runtime errors when tenants have restricted licenses in multi-tenant SaaS environments
- Relying on subscriber execution order causes non-deterministic behavior when multiple extensions subscribe to the same event
- Publisher method bodies that contain code (instead of being empty) cause unpredictable platform behavior

______________________________________________________________________

## Solution

### Approach

Use the correct event type for the scenario, always declare publisher method bodies as empty, raise events by calling the publisher method, and always set `SkipOnMissingLicense = true` and `SkipOnMissingPermission = true` in published apps.

### Implementation Steps

1. **Choose the correct event type** using the reference table below
1. **Declare the publisher** as a local procedure with an empty body and the appropriate attribute
1. **Raise the event** by calling the publisher method from business logic
1. **Handle `IsHandled`** if the event supports short-circuit behavior
1. **Subscribe** using `[EventSubscriber]` with correct parameters and `SkipOnMissingLicense = true`

### Key Points

- Publisher method body is ALWAYS empty — no code inside the declaration
- The event is raised by calling the publisher method like any regular procedure
- `IsHandled` pattern: publisher initializes `IsHandled := false`, subscriber sets it to `true` to skip default logic — always check `if IsHandled then exit;` after raising
- Subscribers have NO guaranteed call order — design accordingly
- Table trigger events (`OnBeforeModify` etc.) cause row-by-row execution on bulk operations — see `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md`

______________________________________________________________________

## Examples

### Example 1: Declaring and Raising an IntegrationEvent

**Context**: Adding an extensibility hook to a posting codeunit so external extensions can react before and after posting.

```al
codeunit 50100 "Sales Order Processor"
{
    // Step 1: Declare the event — method body is always empty
    [IntegrationEvent(false, false)]
    local procedure OnBeforePostSalesOrder(var SalesHeader: Record "Sales Header"; var IsHandled: Boolean)
    begin
        // DO NOT put code here — always empty
    end;

    // Step 2: Raise the event from business logic
    procedure PostOrder(var SalesHeader: Record "Sales Header")
    var
        IsHandled: Boolean;
    begin
        IsHandled := false;
        OnBeforePostSalesOrder(SalesHeader, IsHandled);  // Raise the event
        if IsHandled then
            exit;                                         // Subscriber handled it — skip default logic

        // ... default posting logic
    end;
}
```

**Explanation**: `IntegrationEvent(false, false)` — first parameter is `GlobalVarAccess` (deprecated, always false), second is `IncludeSender` (false unless subscribers need the codeunit instance). The `IsHandled` variable lets a subscriber take over entirely and prevent the default logic from running.

### Example 2: BusinessEvent Declaration

**Context**: Signaling a business process milestone (not just a hook) after a sales order is posted.

```al
[BusinessEvent(false)]   // false = IncludeSender
local procedure OnSalesOrderPosted(var SalesHeader: Record "Sales Header")
begin
    // Empty body — always
end;
```

**Explanation**: `BusinessEvent` is semantically similar to `IntegrationEvent` but signals a business milestone rather than a hook. In practice, use `IntegrationEvent` for hooks within your own code; use `BusinessEvent` for publishable milestones that represent meaningful business events other systems may care about.

### Example 3: Subscribing to an Event

**Context**: A subscriber codeunit that syncs data to an external system after a sales order is posted.

```al
codeunit 50200 "My Event Subscriber"
{
    // Single-instance codeunit preferred for subscribers — slight efficiency gain
    SingleInstance = true;

    [EventSubscriber(
        ObjectType::Codeunit,                    // Publisher object type
        Codeunit::"Sales-Post",                  // Publisher object — scope operator
        'OnAfterPostSalesOrder',                 // Event name (string)
        '',                                      // Element name (empty for codeunit events)
        true,                                    // SkipOnMissingLicense
        true)]                                   // SkipOnMissingPermission
    local procedure SalesPost_OnAfterPostSalesOrder(
        var SalesHeader: Record "Sales Header";
        var SalesInvoiceHeader: Record "Sales Invoice Header")
    begin
        // Subscriber logic
        SyncToExternalSystem(SalesInvoiceHeader);
    end;
}
```

**Explanation**: The scope operator (`Codeunit::"Sales-Post"`) provides compile-time safety. Both `SkipOnMissingLicense` and `SkipOnMissingPermission` are set to `true` — critical for AppSource apps deployed to tenants with varying license configurations.

### Example 4: Manual EventSubscriberInstance (for Tests)

**Context**: A test codeunit that needs to isolate subscriber behavior by binding and unbinding explicitly.

```al
codeunit 50300 "My Test Codeunit"
{
    SubType = Test;

    [Test]
    procedure TestOrderPostingWithMockSubscriber()
    var
        MockSubscriber: Codeunit "Mock Order Subscriber";
    begin
        // Bind the mock subscriber only for this test
        BindSubscription(MockSubscriber);

        // ... test logic that triggers the event

        // Unbind after test to avoid affecting other tests
        UnbindSubscription(MockSubscriber);
    end;
}

codeunit 50301 "Mock Order Subscriber"
{
    EventSubscriberInstance = Manual;   // Must be Manual to use BindSubscription

    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post", 'OnAfterPostSalesOrder', '', true, true)]
    local procedure HandlePost(var SalesHeader: Record "Sales Header")
    begin
        // Controlled test behavior
    end;
}
```

**Explanation**: `EventSubscriberInstance = Manual` requires explicit `BindSubscription`/`UnbindSubscription` calls. This is the correct pattern for test isolation — it ensures the mock subscriber only fires during the specific test, not during all tests in the session.

______________________________________________________________________

## Event Types Reference Table

| Type              | Attribute                           | Who Raises | Use Case                                       |
| ----------------- | ----------------------------------- | ---------- | ---------------------------------------------- |
| Integration       | `[IntegrationEvent(false, false)]`  | Developer  | Extensibility hooks in your own business logic |
| Business          | `[BusinessEvent(false)]`            | Developer  | Business process milestone notifications       |
| Internal          | `[InternalEvent]`                   | Developer  | Internal hooks within a single app only        |
| Table trigger     | Platform                            | Platform   | OnBeforeInsert, OnAfterModify, etc.            |
| Page trigger      | Platform                            | Platform   | OnBeforeValidate, OnAction, etc.               |
| Global session    | Platform                            | Platform   | OnBeforeCompanyOpen, OnAfterCompanyOpen        |
| External Business | `[ExternalBusinessEvent]` (preview) | Developer  | Webhook notifications to external systems      |

______________________________________________________________________

## SkipOnMissingLicense and SkipOnMissingPermission

Always set both to `true` in published apps:

- `SkipOnMissingLicense = true` — if the extension's license is not active in a tenant, the subscriber is skipped (not a runtime error)
- `SkipOnMissingPermission = true` — if the subscriber's codeunit cannot be executed due to permissions, skip it

Setting either to `false` in a multi-tenant SaaS scenario causes runtime errors when tenants have restricted licenses.

______________________________________________________________________

## EventSubscriberInstance Modes

```al
codeunit 50200 "My Subscriber"
{
    EventSubscriberInstance = StaticAutomatic;  // Default — auto-bound, slight overhead per call
    // Alternative: Manual — explicitly bind/unbind via BindSubscription/UnbindSubscription
}
```

`StaticAutomatic` subscribers are automatically active for the lifetime of the session. `Manual` subscribers must be bound with `BindSubscription(MyCU)` and unbound with `UnbindSubscription(MyCU)` — essential for test codeunits that need to isolate subscriber behavior.

______________________________________________________________________

## VS Code Shortcuts

- `Shift+Alt+E`: Browse available events in the project
- Snippet `teventsub`: Scaffold a complete event subscriber

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Use `IntegrationEvent`: add extensibility hooks to your own business logic so other extensions can subscribe
- Use `BusinessEvent`: signal a business process milestone (order posted, payment applied, shipment confirmed)
- Use table trigger events (`OnBeforeModify` etc.): audit logging, per-record integration sync where every row change must be captured
- Use `EventSubscriberInstance = Manual`: test codeunits that need to isolate or mock subscriber behavior

### When NOT to Apply This Knowledge

- Don't use `[EventSubscriber]` within the same app as the publisher — use direct procedure calls instead (see `AL_DIRECT_CALLS_VS_EVENTSUBSCRIBERS_PATTERN.md`)
- Don't use table trigger events on high-volume tables without documenting the performance impact — they force row-by-row execution on `ModifyAll`/`DeleteAll`
- Don't set `SkipOnMissingLicense = false` in AppSource apps — it will cause runtime errors in tenants with restricted licenses
- Don't rely on subscriber execution order — multiple extensions may subscribe to the same event; order is undefined

______________________________________________________________________

## Related Knowledge

- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — table event performance cost; how subscribers degrade `ModifyAll`/`DeleteAll`
- `AL_DIRECT_CALLS_VS_EVENTSUBSCRIBERS_PATTERN.md` — when to use events vs direct calls within one app
- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — alternative extensibility mechanism via interface + enum polymorphism

______________________________________________________________________

## References

- Microsoft Learn: "Events in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-events-in-al
- Microsoft Learn: "Event Types" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-event-types
- Microsoft Learn: "SkipOnMissingLicense" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-skiponmissinglicense-property
