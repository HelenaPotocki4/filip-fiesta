# AL API Page Best Practices

**Category**: Best Practice
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, API Page, OData, REST, EntityName, APIVersion, DelayedInsert, Web Services, Integration

______________________________________________________________________

## Overview

API pages are the correct mechanism for exposing BC data over OData v4/REST. They provide better performance than SOAP or UI pages used as web services, and they support versioning, SystemId-based keys, and read scale-out.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Developers expose standard UI pages as SOAP/OData web services, or create API pages with wrong properties, causing poor performance, brittle integrations, and cascading failures under load.

### When Does This Problem Occur?

Any external system integration with Business Central. Common scenarios include Power BI data feeds, external ERP connectors, e-commerce platform integrations, and custom mobile apps.

### Impact

- SOAP web services are up to 10x slower than OData v4 API pages
- UI pages used as web services fire unnecessary triggers, fact box calculations, and SIFT computations on every request
- Missing or incorrect API properties cause paging failures, broken delta-load patterns, and brittle integrations that break on BC upgrades
- Missing 429/503 HTTP handling causes cascading failures under load

______________________________________________________________________

## Solution

### Approach

Create dedicated API pages using `PageType = API` with all required properties set correctly. Use `SystemId` as the OData key, expose system timestamp fields for delta load patterns, and handle all non-200 HTTP responses when calling external APIs from AL.

### Implementation Steps

1. **Create a minimal correct API page** with all required properties
1. **Set naming properties** using camelCase, alphanumeric only
1. **Expose system fields** for delta load support
1. **Apply read-only intent** for analytics-only endpoints
1. **Handle HTTP errors** in outbound AL API calls

### Key Points

- Always use `SystemId` as `ODataKeyFields` — stable across renaming and renumbering
- Expose `SystemCreatedAt` and `SystemModifiedAt` for delta load patterns
- `DelayedInsert = true` is required when the page has subpages (child lines)
- A single API page can serve multiple API versions with `APIVersion = 'v1.0', 'v2.0'`
- API pages support `$filter`, `$top`, `$skip`, `$expand` (subpages) automatically
- API pages cannot be extended by `pageextension` — use versioning instead

______________________________________________________________________

## Examples

### Example 1: Required Properties — Minimal Correct API Page

**Context**: Creating an API page that exposes Sales Header records for external system consumption.

```al
page 50100 "Sales Order API"
{
    PageType = API;
    APIPublisher = 'mycompany';        // camelCase, alphanumeric only (no spaces, no hyphens)
    APIGroup = 'sales';                // camelCase, alphanumeric only
    APIVersion = 'v1.0';              // Can be multi-version: 'v1.0', 'v2.0'
    EntityName = 'salesOrder';         // singular, camelCase
    EntitySetName = 'salesOrders';     // plural, camelCase (EntityName + 's')
    SourceTable = "Sales Header";
    DelayedInsert = true;              // Allows subpage inserts before parent commit
    InsertAllowed = true;
    ModifyAllowed = true;
    DeleteAllowed = false;             // Explicit — never allow unintentional deletions
    ODataKeyFields = SystemId;         // Always use SystemId as OData key

    fields
    {
        field(1; id; Guid)
        {
            Caption = 'Id';
            Editable = false;
            FieldClass = FlowField;
            CalcFormula = Lookup("Sales Header".SystemId where("No." = field("No.")));
        }
        field(2; "No."; Code[20]) { Caption = 'No'; }
        field(3; "Sell-to Customer No."; Code[20]) { Caption = 'customerId'; }
        // Expose system fields for delta load patterns:
        field(100; SystemCreatedAt; DateTime) { Caption = 'createdAt'; }
        field(101; SystemModifiedAt; DateTime) { Caption = 'lastModifiedAt'; }
    }
}
```

**Explanation**: Every API page requires `PageType = API`, all four API naming properties, `ODataKeyFields = SystemId`, and explicit `InsertAllowed`/`ModifyAllowed`/`DeleteAllowed` settings. The `SystemCreatedAt` and `SystemModifiedAt` fields enable external systems to perform incremental (delta) data loads using `$filter=lastModifiedAt gt 2026-01-01T00:00:00Z`.

### Example 2: Read-Only Analytics API Page

**Context**: Creating an API page for Power BI or analytics tools that only reads data.

```al
page 50101 "Item Analytics API"
{
    PageType = API;
    DataAccessIntent = ReadOnly;          // Routes to read replica
    APIPublisher = 'mycompany';
    APIGroup = 'analytics';
    APIVersion = 'v1.0';
    EntityName = 'itemAnalytic';
    EntitySetName = 'itemAnalytics';
    SourceTable = Item;
    InsertAllowed = false;
    ModifyAllowed = false;
    DeleteAllowed = false;

    trigger OnOpenPage()
    begin
        CurrPage.ReadIsolation := IsolationLevel::ReadCommitted;
    end;
}
```

**Explanation**: `DataAccessIntent = ReadOnly` routes all queries to a read replica, offloading analytics traffic from the primary transactional database. Setting `ReadIsolation` in `OnOpenPage` prevents the analytics page from taking locks that would block posting sessions.

### Example 3: Multi-Version API Page

**Context**: Adding fields to an API page without breaking existing integrations.

```al
// API pages cannot be modified by pageextension.
// To add fields for v2, declare multiple versions on the same page:
page 50100 "Sales Order API"
{
    PageType = API;
    APIVersion = 'v1.0', 'v2.0';   // Same page serves both versions

    // v1 fields available to both versions
    fields
    {
        field(1; id; Guid) { Caption = 'Id'; }
        field(2; "No."; Code[20]) { Caption = 'No'; }
    }
}

// For breaking changes (removed or renamed fields), create a new page:
// page 50102 "Sales Order API v2" { APIVersion = 'v2.0'; ... }
```

**Explanation**: The `APIVersion` property accepts a comma-separated list of versions. When a field is added without removing existing fields, a single page can serve multiple versions. When breaking changes are required, a new page must be created for the new version.

### Example 4: HttpClient Pattern for Calling External APIs

**Context**: Calling an external REST API from AL with correct error handling.

```al
procedure CallExternalApi(Url: Text): Text
var
    Client: HttpClient;
    Request: HttpRequestMessage;
    Response: HttpResponseMessage;
    Headers: HttpHeaders;
    Content: HttpContent;
begin
    Request.Method := 'GET';
    Request.SetRequestUri(Url);
    Request.GetHeaders(Headers);
    Headers.Add('Authorization', 'Bearer ' + GetAccessToken());
    Headers.Add('Accept', 'application/json');

    if not Client.Send(Request, Response) then
        Error('The HTTP request failed. Check your internet connection and try again.');

    case Response.HttpStatusCode() of
        200:
            begin
                Response.Content().ReadAs(Content);
                exit(Content.AsText());
            end;
        401: Error('Authorization failed. Check the API credentials.');
        429:
            begin
                Sleep(RetryDelayMs);
                exit(CallExternalApi(Url));  // Simple retry — use exponential backoff in production
            end;
        503, 504:
            begin
                Session.LogMessage('MyApp-0050', 'External API unavailable',
                    Verbosity::Warning, DataClassification::SystemMetadata,
                    TelemetryScope::ExtensionPublisher, Dims);
                Error('The external service is temporarily unavailable. Try again in a few minutes.');
            end;
        else
            Error('Unexpected response from external API: %1', Response.HttpStatusCode());
    end;
end;
```

**Explanation**: Every HTTP call must check the boolean return of `Client.Send` (network failure), then handle all relevant status codes. 429 (rate limit) must be retried with backoff; 503/504 (service unavailable) must be logged to telemetry and surfaced as a user-friendly error. Never assume a non-error means 200.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Use API page: any external system that needs to read or write BC data via REST/OData
- Use `DataAccessIntent = ReadOnly`: Power BI data sources, analytics feeds, export-only endpoints
- Use `DelayedInsert = true`: any API page with subpages (e.g., order lines as a child page)
- Use `SystemId` as the OData key: all new API pages — never use `"No."` or other business keys as the OData key
- Use multi-version declaration: when adding non-breaking fields to an existing API

### When NOT to Apply This Knowledge

- Don't use UI pages as web services: they fire unnecessary triggers and perform orders of magnitude worse than API pages
- Don't use SOAP web services for new integrations: migrate to OData v4 API pages instead
- Don't set `DataAccessIntent = ReadOnly` on pages that also perform writes: any write attempt will throw a runtime error
- Don't use a temp table as `SourceTable` for more than 100 records: no server-side paging; performance degrades
- Don't use integer object IDs in `Codeunit.Run(50100)` — use scope operator `Codeunit::"My Codeunit"` for compile-time safety

______________________________________________________________________

## Anti-Patterns Reference

| Anti-Pattern                               | Problem                                                        | Fix                                  |
| ------------------------------------------ | -------------------------------------------------------------- | ------------------------------------ |
| Expose UI pages as OData                   | All triggers, fact boxes, SIFT calculations fire unnecessarily | Create a dedicated API page          |
| Use SOAP web services                      | Up to 10x slower than OData v4                                 | Migrate to API page + OData          |
| Temp table as SourceTable for >100 records | No server-side caching; slow paging                            | Use a real table                     |
| Integer object ID in scope operator        | Silent runtime failure if renamed                              | Use `Page::"My Page"` scope operator |
| Missing 429/503 handling on HttpClient     | Cascading failures under load                                  | Handle all non-200 status codes      |

______________________________________________________________________

## Naming Rules

- `APIPublisher`, `APIGroup`, `EntityName`, `EntitySetName`: camelCase, alphanumeric only
- No spaces, hyphens, or underscores in any API naming property
- `EntityName` is singular; `EntitySetName` is plural
- Endpoint URL format: `https://api.businesscentral.dynamics.com/v2.0/{tenant}/{env}/api/{publisher}/{group}/{version}/{entitySetName}`

______________________________________________________________________

## Related Knowledge

- `AL_PERFORMANCE_READ_SCALEOUT.md` — DataAccessIntent = ReadOnly routing to read replica
- `AL_QUERY_OBJECT_GUIDE.md` — query objects as OData alternative for analytics-only scenarios
- `AL_ROBUST_CODING_PRINCIPLES.md` — HttpClient error handling patterns and retry logic

______________________________________________________________________

## References

- Microsoft Learn: "API Page Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-api-pagetype
- Microsoft Learn: "HttpClient in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-http-client
- Microsoft Learn: "OData Web Services" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/webservices/odata-web-services
