# AL Performance: Page Anti-Patterns and Fixes

**Category**: Best Practice
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Page Performance, FlowField, CalcFields, OnAfterGetRecord, CurrPage.Update, Background Task, ClientType, Performance

______________________________________________________________________

## Overview

Five common page performance anti-patterns cause slow list rendering, excessive database calls, or unnecessary page re-renders. Each has a specific, mechanical fix. Because `OnAfterGetRecord` fires once per row in a list, anything expensive in it is multiplied by the record count — 100 rows at 100 ms each produces a 10-second page load.

## Problem Statement

### What Problem Does This Solve?

Pages load slowly, lists take seconds to scroll, or Role Centers feel sluggish despite simple-looking trigger code. The root causes are hidden FlowField calculations, per-row CalcFields calls, unnecessary page re-renders, synchronous cue calculations, and UI-specific logic firing for API clients.

### When Does This Problem Occur?

- FlowField columns present on list pages even when `Visible = false`
- `CalcFields` called in `OnAfterGetRecord` on a list page
- `CurrPage.Update` called in a per-row trigger
- Role Center cues calculated synchronously on page open
- OData or API clients hitting pages that contain UI-only logic in `OnAfterGetRecord`

### Impact

Every row in a list compounds the performance hit. A list with 500 rows and a 50 ms per-row cost adds 25 seconds to page load time. Role Centers with synchronous cue calculations block the user from seeing any content until all cues finish.

## Solution

### Approach

Apply each fix mechanically — these are not architectural changes but targeted removals or redirections of existing code.

### Implementation Steps

Apply each fix to the specific anti-pattern found in the page object.

### Key Points

- `OnAfterGetRecord` fires once per row in a list — anything expensive in it is multiplied by the record count
- `OnAfterGetCurrRecord` fires once for the currently selected row only — safe for CalcFields
- `Visible = false` on a FlowField does NOT prevent calculation — remove the field definition from the page entirely
- `CurrPage.Update(false)` (without save) still forces a page refresh — never call it in `OnAfterGetRecord`
- Use `CurrClientType()` to skip UI-only logic when requests come from OData or API clients

## Examples

**Anti-Pattern 1: Hidden FlowField still calculates**

```al
// BAD — FlowField calculates even when Visible = false
field(50100; "Total Sales"; Decimal)
{
    FieldClass = FlowField;
    CalcFormula = Sum("Sales Line".Amount where ("Sell-to Customer No." = field("No.")));
    Visible = false;       // Does NOT prevent calculation
}

// GOOD — Remove the field from the page definition entirely if it is never shown
// If conditionally shown: use Visible = IsShown; and ensure IsShown is false by default
```

Rule: Remove unused FlowField columns from the page definition. Hiding them is not enough.

**Anti-Pattern 2: CalcFields in OnAfterGetRecord**

```al
// BAD — runs one CalcFields SQL query per row in the list
trigger OnAfterGetRecord()
begin
    Rec.CalcFields("Balance (LCY)");  // Fires for every row — catastrophic on large lists
end;

// GOOD option 1: Move to OnAfterGetCurrRecord (fires once, for the current record only)
trigger OnAfterGetCurrRecord()
begin
    Rec.CalcFields("Balance (LCY)");
end;

// GOOD option 2: Use a FlowField on the page field (platform handles batching)
// GOOD option 3: Use a Page Background Task for async KPI loading
```

**Anti-Pattern 3: CurrPage.Update in OnAfterGetRecord**

```al
// BAD — triggers a page re-render for every row during list load
trigger OnAfterGetRecord()
begin
    MyVisibilityFlag := Rec."Status" = Rec."Status"::Open;
    CurrPage.Update(false);   // Re-renders the page — never call this per-row
end;

// GOOD — set the flag only; the field binding updates automatically
trigger OnAfterGetRecord()
begin
    MyVisibilityFlag := Rec."Status" = Rec."Status"::Open;
    // No CurrPage.Update needed — page renders based on current field values
end;
```

**Anti-Pattern 4: Role Center cues block page open**

```al
// BAD — Cue calculations run synchronously, blocking page open
trigger OnOpenPage()
begin
    CalcOpenOrderCount();   // Slow FlowField calc — blocks until done
end;

// GOOD — enqueue as background task so page opens immediately
trigger OnOpenPage()
var
    TaskId: Integer;
    Params: Dictionary of [Text, Text];
begin
    CurrPage.EnqueueBackgroundTask(TaskId, Codeunit::"My Cue Calc", Params, 10000, PageBackgroundTaskErrorLevel::Warning);
end;
```

**Anti-Pattern 5: UI triggers fire for OData/API clients**

```al
// BAD — defaulting logic fires for every OData GET request (no UI needed)
trigger OnAfterGetRecord()
begin
    SetDefaultShippingMethod();   // Expensive lookup — meaningless for API clients
end;

// GOOD — skip UI-only logic for non-UI clients
trigger OnAfterGetRecord()
begin
    if CurrClientType() in [ClientType::ODataV4, ClientType::Api] then
        exit;
    SetDefaultShippingMethod();
end;
```

## Use Cases

- Apply when reviewing any list page that contains FlowFields or expensive trigger logic
- Apply to any Role Center page with Cue groups — cue calculations must be async
- Apply to any page exposed as a web service or OData endpoint — check for UI-only trigger logic
- Apply when profiling shows slow list page scrolling or page open times exceeding 1 second

## Related Knowledge

- `AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md` — background tasks for cue calculations
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — row-by-row cost of table event subscribers
- `AL_API_PAGE_BEST_PRACTICES.md` — dedicated API pages vs UI pages for OData

## References

- Microsoft Learn: "Page Performance" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/performance/performance-developer#al-code-and-the-runtime
- Microsoft Learn: "ClientType Enum" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/clienttype/clienttype-option
