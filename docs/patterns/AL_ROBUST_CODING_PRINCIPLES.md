# AL Robust Coding Principles

**Category**: Best Practice
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Robust Code, Error Handling, Defensive Coding, Resilience, HttpClient, ReturnValue, Scope Operator

______________________________________________________________________

## Overview

Microsoft defines six principles for robust AL code. These principles prevent silent failures, unhandled exceptions, and brittle integrations that work in development but fail under production load or unexpected conditions.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

AL code that works in development fails in production due to unhandled return values, external service unavailability, unexpected permissions, or object renaming.

### When Does This Problem Occur?

- Any code that calls external APIs
- Any code that posts documents
- Any code that relies on object IDs as integer literals
- Any code that assumes stable environments or predictable inputs

### Impact

Silent data loss; runtime errors exposed to users; difficult-to-diagnose failures in production. At enterprise scale, even low-probability code paths occur daily.

______________________________________________________________________

## Solution

### Approach

Apply all six robust coding principles to every AL codeunit that operates in a non-trivial context. Principle 1 and 6 are the most commonly violated; Principle 4 prevents extension-caused outages.

### Implementation Steps

1. **Principle 1 — Don't trust code you didn't write**: check all return values, handle all HTTP status codes, use scope operator instead of integer IDs
1. **Principle 2 — Don't trust consumers of your code**: validate all inputs at procedure entry, return Boolean from library procedures that can fail
1. **Principle 3 — Don't trust the environment**: assume permissions may be restricted, assume multi-company context
1. **Principle 4 — Offer graceful degradation**: when external services fail, fall back to cached data or skip non-critical operations rather than blocking BC
1. **Principle 5 — Hide internal data structures**: expose setup and internal data via procedures, not direct field access
1. **Principle 6 — Assume the improbable**: log all exceptional conditions even those with recovery logic

### Key Points

- **Use scope operator always**: `Codeunit::"My Logic"` gives compile-time error if renamed; `Codeunit.Run(50100)` gives runtime error
- **Return Boolean from library procedures**: reserve `Error()` for procedures where failure must stop the entire call chain
- **All HTTP calls must handle 429, 503, 504 explicitly**: never let unexpected status codes propagate as unhandled exceptions
- **Retry with exponential backoff for 429/503/504**: never retry synchronously without a delay — it makes rate limiting worse
- **Log before degrading**: the log is the only way to discover the frequency of rare failures in production

______________________________________________________________________

## Examples

### Example 1: Principle 1 — Don't Trust Code You Didn't Write

**Context**: Handling HTTP responses and using scope operator safely.

```al
// Check all return values from system calls
var
    Client: HttpClient;
    Response: HttpResponseMessage;
begin
    if not Client.Send(Request, Response) then begin
        Session.LogMessage('MyApp-ERR01', 'HTTP send failed', Verbosity::Error,
            DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, Dims);
        Error('The connection to the payment provider failed. Try again later.');
    end;

    case Response.HttpStatusCode() of
        200: ProcessSuccess(Response);
        429: HandleRateLimit(Response);     // Too Many Requests — retry with backoff
        503, 504: HandleServiceUnavailable(); // Service down — graceful degradation
        else
            Error('Unexpected response from payment provider: %1', Response.HttpStatusCode());
    end;
end;
```

**Explanation**: Every HTTP send result is checked. Every known error status code has a specific handler. Unknown status codes produce a meaningful error rather than crashing silently.

### Example 2: Scope Operator — Compile-time Safety

**Context**: Referencing objects safely by name, not integer.

```al
// BAD — integer literal gives runtime error if codeunit is renamed/removed
Codeunit.Run(50100);

// GOOD — scope operator gives compile-time error if object doesn't exist
Codeunit.Run(Codeunit::"My Business Logic");
```

**Explanation**: The scope operator is resolved at compile time. Integer literals are resolved at runtime — they produce errors that only appear in production, not during development.

### Example 3: Principle 2 — Don't Trust Consumers of Your Code

**Context**: Library codeunit that validates inputs and returns Boolean.

```al
// Validate all input at procedure entry
procedure PostOrder(var SalesHeader: Record "Sales Header"): Boolean
var
    Dims: Dictionary of [Text, Text];
begin
    // Validate inputs before doing any work
    if SalesHeader."No." = '' then begin
        Session.LogMessage('MyApp-ERR02', 'PostOrder called with empty No.', Verbosity::Warning,
            DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, Dims);
        exit(false);
    end;

    // Return boolean for operations that can fail — don't Error() from library codeunits
    if not TryPost(SalesHeader) then
        exit(false);

    exit(true);
end;

// TryFunction wraps risky operations
[TryFunction]
local procedure TryPost(var SalesHeader: Record "Sales Header")
begin
    // ... actual posting logic
end;
```

**Explanation**: Library procedures that can fail return Boolean. The caller decides whether to surface the error or handle it. `[TryFunction]` wraps operations that may throw platform errors, converting them to false returns.

### Example 4: Principle 3 — Don't Trust the Environment

**Context**: Checking permissions before sensitive operations.

```al
// Assume other extensions exist and may interfere
// Assume permissions may be restricted — use PERMISSION CHECK
if not SalesHeader.WritePermission() then begin
    Error('You don''t have permission to post sales orders.');
end;

// Assume company context may vary in multi-company scenarios
MyRec.ChangeCompany(CompanyName);
```

**Explanation**: Do not assume the running user has full permissions. In multi-tenant and multi-company environments, the same code may run in different security contexts.

### Example 5: Principle 4 — Offer Graceful Degradation

**Context**: External exchange rate API unavailable — fall back to cached rate.

```al
// If external service is down, degrade gracefully — don't block core BC
procedure GetExchangeRate(CurrencyCode: Code[10]): Decimal
var
    Client: HttpClient;
    Response: HttpResponseMessage;
    Dims: Dictionary of [Text, Text];
begin
    if not TrySendRequest(Client, Response) then begin
        Session.LogMessage('MyApp-0030', 'Exchange rate API unavailable — using cached rate',
            Verbosity::Warning, DataClassification::SystemMetadata,
            TelemetryScope::ExtensionPublisher, Dims);
        exit(GetCachedRate(CurrencyCode));   // Fallback to last known rate
    end;
    exit(ParseRate(Response));
end;
```

**Explanation**: When the external API is unavailable, the procedure uses a cached rate rather than blocking BC. The degradation is logged so the team can investigate frequency and impact.

### Example 6: Principle 5 — Hide Internal Data Structures

**Context**: Exposing setup via a procedure rather than direct field access.

```al
// BAD — consumers access setup fields directly
MySetup.Get();
ApiKey := MySetup."API Key";

// GOOD — expose via a procedure that handles Get() and validation
procedure GetApiKey(): Text
var
    MySetup: Record "My Setup";
begin
    if not MySetup.Get() then
        Error('My Setup is not configured. Open the My Setup page to configure it.');
    exit(MySetup."API Key");
end;
```

**Explanation**: Consumers of internal data structures do not know the correct pattern for retrieving and validating them. Wrapping in a procedure ensures setup missing produces a clear, actionable error rather than a runtime Get() failure.

### Example 7: Principle 6 — Assume the Improbable

**Context**: Logging a theoretically impossible condition with recovery.

```al
// At enterprise scale, 1-in-10,000 code paths happen daily
// Log ALL exceptional conditions — even those with recovery logic

procedure ProcessPayment(Amount: Decimal)
var
    Dims: Dictionary of [Text, Text];
begin
    if Amount < 0 then begin
        // Unexpected — should never happen after upstream validation
        Session.LogMessage('MyApp-WARN01',
            'Negative payment amount received — clamping to zero',
            Verbosity::Warning,
            DataClassification::SystemMetadata,
            TelemetryScope::ExtensionPublisher, Dims);
        Amount := 0;   // Recovery
    end;
    // ... continue processing
end;
```

**Explanation**: Even though negative amounts "should never happen", logging the condition reveals when it does occur in production. Without the log, the recovery runs silently and the root cause is never investigated.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Apply Principle 1: any codeunit that calls external APIs, system functions, or posts documents
- Apply Principle 2: any public or internal procedure that can receive bad inputs
- Apply Principle 4: any integration with external services that BC operations should not depend on
- Apply Principle 6: any code path that is theoretically impossible but would cause data corruption if it occurred
- These principles apply to ALL AL code, not just integrations

### When NOT to Apply This Knowledge

- Do not over-apply Principle 4 to core BC operations that genuinely require the external service — log the failure and surface a clear error rather than silently degrading to wrong data
- Do not use Principle 6 logging as a substitute for fixing actual bugs — log first, then fix the root cause

______________________________________________________________________

## Related Knowledge

### Related Articles

- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — Session.LogMessage correct usage for Principle 6
- `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` — user-facing error recovery patterns
- `AL_API_PAGE_BEST_PRACTICES.md` — HTTP retry patterns in AL

### See Also

- `[TryFunction]` attribute — wraps operations that may throw platform errors, converting them to Boolean return values
- Exponential backoff for retry: delay = base * 2^attemptNumber; cap at a maximum (e.g., 30 seconds)

______________________________________________________________________

## References

### Documentation

- Microsoft Learn: "Robust Coding in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-robust-coding-practices
- Microsoft Learn: "HttpClient in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-http-client

______________________________________________________________________

## Version History

| Date       | Version | Changes          | Author          |
| ---------- | ------- | ---------------- | --------------- |
| 2026-05-29 | 1.0     | Initial creation | Developer Agent |
