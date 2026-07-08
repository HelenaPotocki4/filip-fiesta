# AL Telemetry: Session.LogMessage Guide

**Category**: Best Practice
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Telemetry, Session.LogMessage, Application Insights, AppInsights, DataClassification, Custom Dimensions, EventId

______________________________________________________________________

## Overview

`Session.LogMessage` sends custom telemetry to Application Insights (AppInsights). It has critical silent-failure modes that cause events to be permanently lost with no error raised. This guide covers the complete correct usage and all failure modes.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Incorrectly configured `Session.LogMessage` calls silently drop telemetry — the event never reaches AppInsights, no error is raised, and there is no indication anything went wrong.

### When Does This Problem Occur?

- Wrong `DataClassification` value on the call
- Missing `applicationInsightsConnectionString` in app.json
- Using the deprecated instrumentation key format
- Reusing the same EventId across multiple call sites

### Impact

Gaps in observability; inability to diagnose production issues; false confidence that telemetry is working. Developers assume logging is active while events are silently discarded.

______________________________________________________________________

## Solution

### Approach

Use the correct method signature, enforce `DataClassification::SystemMetadata`, configure `applicationInsightsConnectionString` in app.json, assign a unique EventId per call site, and follow the custom dimensions naming convention.

### Implementation Steps

1. **Configure app.json** — use `applicationInsightsConnectionString` (not the deprecated key field)
1. **Use the correct method signature** with all required parameters
1. **Set DataClassification::SystemMetadata** — this is the only value that reaches AppInsights
1. **Assign a unique EventId per call site** — prefix with your app identifier
1. **Follow custom dimension naming** — PascalCase keys, no spaces

### Key Points

- **DataClassification::SystemMetadata is mandatory**: all other values are silently filtered and the event is permanently lost with no error
- **One unique EventId per LogMessage call site**: non-negotiable for diagnosability in KQL
- **Prefix EventIds with your app identifier**: avoids collision with BC built-in telemetry
- **Message format**: "Object ActionPastTense" (e.g., "Customer Created", "Invoice Posted")
- **Custom dimension keys**: PascalCase, no spaces, no special characters — keys with spaces require bracket syntax in KQL

______________________________________________________________________

## Examples

### Example 1: Method Signature Reference

**Context**: Full signature with all parameters documented.

```al
Session.LogMessage(
    EventId: Text,                        // Unique per call site
    Message: Text,                        // "Object ActionInPastTense"
    Verbosity: Verbosity,                 // Normal, Warning, Error, Verbose, Critical
    DataClassification: DataClassification,
    TelemetryScope: TelemetryScope,       // ExtensionPublisher or All
    CustomDimensions: Dictionary of [Text, Text]
)
```

**Explanation**: All six parameters are required. The most critical is `DataClassification` — only `SystemMetadata` reaches AppInsights.

### Example 2: Silent Failure — Wrong DataClassification

**Context**: Demonstrating what causes silent telemetry loss.

```al
// BAD — event is silently dropped. No error raised.
Session.LogMessage('MyApp-0042', 'Order Posted', Verbosity::Normal,
    DataClassification::CustomerContent,  // WRONG — dropped silently
    TelemetryScope::ExtensionPublisher, Dims);

// GOOD
Session.LogMessage('MyApp-0042', 'Order Posted', Verbosity::Normal,
    DataClassification::SystemMetadata,   // ONLY valid value for telemetry
    TelemetryScope::ExtensionPublisher, Dims);
```

**Explanation**: `CustomerContent` and all other DataClassification values are filtered before reaching AppInsights. No error or warning is produced — the event is simply lost.

### Example 3: app.json Configuration

**Context**: Required configuration for AppInsights to receive events.

```json
{
    "applicationInsightsConnectionString": "InstrumentationKey=xxx;IngestionEndpoint=https://..."
}
```

**Explanation**: Key-based ingestion ended March 2025. The old `applicationInsightsKey` field causes silent failures. Use `applicationInsightsConnectionString` with the full connection string from the Azure Portal.

### Example 4: Unique EventId Enforcement

**Context**: Avoiding EventId collision across call sites.

```al
// BAD — same EventId in two places; cannot distinguish in KQL
Session.LogMessage('MyApp-0001', 'Customer Created', ...);
Session.LogMessage('MyApp-0001', 'Invoice Posted', ...);   // Same ID!

// GOOD — unique sequential ID per call site
Session.LogMessage('MyApp-0001', 'Customer Created', ...);
Session.LogMessage('MyApp-0002', 'Invoice Posted', ...);
```

**Explanation**: In KQL, filtering on `customDimensions.eventId` is how teams identify specific events. Duplicate EventIds make this impossible.

### Example 5: Custom Dimensions — Naming Convention

**Context**: Adding structured data to telemetry events.

```al
var
    Dims: Dictionary of [Text, Text];
begin
    // Use PascalCase keys, no spaces
    Dims.Add('CustomerId', Format(Rec."No."));       // Good: appears as alCustomerId in KQL
    Dims.Add('Document Type', Format(Rec."Type"));   // Bad: requires bracket syntax in KQL
    Dims.Add('DocumentType', Format(Rec."Type"));    // Good: clean KQL access
end;
```

**Explanation**: Custom dimension keys are automatically prefixed with `al` in AppInsights. Key `CustomerId` appears as `customDimensions.alCustomerId`. Key `Document Type` appears as `customDimensions["alDocument Type"]` — requiring bracket syntax in every KQL query.

### Example 6: Complete Correct Implementation

**Context**: Full production-ready telemetry call with all correct settings.

```al
procedure LogSalesOrderPosted(var SalesHeader: Record "Sales Header")
var
    Dims: Dictionary of [Text, Text];
begin
    Dims.Add('SalesOrderNo', SalesHeader."No.");
    Dims.Add('CustomerId', SalesHeader."Sell-to Customer No.");
    Dims.Add('PostingDate', Format(SalesHeader."Posting Date", 0, '<Year4>-<Month,2>-<Day,2>'));
    Dims.Add('Amount', Format(SalesHeader.Amount, 0, '<Precision,2:2><Standard Format,0>'));

    Session.LogMessage(
        'MyApp-0010',
        'Sales Order Posted',
        Verbosity::Normal,
        DataClassification::SystemMetadata,
        TelemetryScope::ExtensionPublisher,
        Dims);
end;
```

**Explanation**: All dimensions use PascalCase keys. The date is ISO 8601 formatted for easy KQL parsing. The amount uses a consistent decimal format. EventId is unique to this call site.

### Example 7: Feature Telemetry Module

**Context**: Preferred approach for tracking feature adoption metrics.

```al
// From Microsoft's System Application (FeatureTelemetry codeunit)
FeatureTelemetry.LogUsage('MyApp-Feature01', 'My Feature Name', 'Feature Used');
```

**Explanation**: The BCApps System Application provides a `Feature Telemetry` codeunit for standardized feature usage tracking. Prefer it over raw `Session.LogMessage` for feature adoption metrics — it adds standard Microsoft dimensions automatically.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Log: all integration call results (success, failure, retry)
- Log: all posting operations (what was posted, by whom, in what context)
- Log: all exceptional code paths (even those with recovery logic)
- Log: performance-relevant operations (batch sizes, duration milestones)

### When NOT to Apply This Knowledge

- Do not log: personally identifiable information (customer names, email addresses) — use IDs only
- Do not use: `DataClassification::CustomerContent` or any other value — only `SystemMetadata` reaches AppInsights
- Do not apply: to internal log messages intended only for development debugging — use `Verbosity::Verbose` for those

______________________________________________________________________

## Related Knowledge

### Related Articles

- `AL_ROBUST_CODING_PRINCIPLES.md` — Principle 6: assume the improbable, log everything
- `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` — surfacing errors to users (complementary to logging)
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — logging performance impact of event subscriptions

### See Also

- TelemetryScope::All vs ExtensionPublisher — the former also sends to the BC environment's AppInsights
- Verbosity levels: Normal (operational), Warning (recoverable anomaly), Error (failure), Critical (data integrity risk), Verbose (debug detail)

______________________________________________________________________

## References

### Documentation

- Microsoft Learn: "Session.LogMessage" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/session/session-logmessage-method
- Microsoft Learn: "Application Insights Telemetry" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-application-insights-for-extensions
- BCApps Feature Telemetry: github.com/microsoft/BCApps

______________________________________________________________________

## Version History

| Date       | Version | Changes          | Author          |
| ---------- | ------- | ---------------- | --------------- |
| 2026-05-29 | 1.0     | Initial creation | Developer Agent |
