# AL HTTP Client Integration Guide

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, HttpClient, HttpRequestMessage, HttpResponseMessage, HttpContent, HttpHeaders, REST, web services, integration, GET, POST, PATCH
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

AL's `HttpClient`, `HttpRequestMessage`, `HttpResponseMessage`, and `HttpContent` cover all outbound HTTP integration. All HTTP types are reference types available from runtime 1.0.

> **CRITICAL:** Outbound HTTP is **blocked by default per extension** in BC online. Enable per-extension in Extension Management → Configure → "Allow HttpClient Requests".

For credential and secret handling, see [AL SecretText — Sensitive Data Pattern](AL_SECRETTEXT_SENSITIVE_DATA.md).
For error handling patterns (retry/backoff/degradation), apply standard AL defensive coding — use `if not HttpResponseMessage.IsSuccessStatusCode()` guards, log with `Session.LogMessage`, and implement exponential backoff via `Sleep` with a retry counter.

______________________________________________________________________

## Simple GET Request

```al
procedure GetData(Uri: Text): Text
var
    Client: HttpClient;
    Response: HttpResponseMessage;
    ResponseText: Text;
begin
    if not Client.Get(Uri, Response) then
        Error('Could not reach the service at %1.', Uri);

    if not Response.IsSuccessStatusCode() then
        Error('Service returned HTTP %1: %2', Response.HttpStatusCode(), Response.ReasonPhrase());

    Response.Content().ReadAs(ResponseText);
    exit(ResponseText);
end;
```

`Client.Get` returns `false` when the platform could not make the call at all (network, DNS, timeout). A `false` return means **no HTTP response was received** — `Response` is invalid. Only check `IsSuccessStatusCode()` after a `true` return.

______________________________________________________________________

## POST with JSON Body

```al
procedure PostJson(Uri: Text; JsonPayload: Text): Text
var
    Client: HttpClient;
    Request: HttpRequestMessage;
    Response: HttpResponseMessage;
    Content: HttpContent;
    ContentHeaders: HttpHeaders;
    ResponseText: Text;
begin
    Content.WriteFrom(JsonPayload);

    // Set Content-Type (default is text/plain; must override for JSON)
    Content.GetHeaders(ContentHeaders);
    ContentHeaders.Remove('Content-Type');
    ContentHeaders.Add('Content-Type', 'application/json');

    Request.Content := Content;        // creates a copy of Content
    Request.SetRequestUri(Uri);
    Request.Method('POST');

    if not Client.Send(Request, Response) then
        Error('HTTP request failed');

    if not Response.IsSuccessStatusCode() then
        Error('HTTP %1: %2', Response.HttpStatusCode(), Response.ReasonPhrase());

    Response.Content().ReadAs(ResponseText);
    exit(ResponseText);
end;
```

**Important:** `Request.Content := Content` creates a **copy** of the content object. Changes to `Content` after this assignment do not affect the request.

______________________________________________________________________

## PATCH Request

```al
procedure PatchResource(Uri: Text; PatchPayload: Text): Text
var
    Client: HttpClient;
    Request: HttpRequestMessage;
    Response: HttpResponseMessage;
    Content: HttpContent;
    ContentHeaders: HttpHeaders;
    ResponseText: Text;
begin
    Content.WriteFrom(PatchPayload);
    Content.GetHeaders(ContentHeaders);
    ContentHeaders.Remove('Content-Type');
    ContentHeaders.Add('Content-Type', 'application/json');

    Request.Content := Content;
    Request.SetRequestUri(Uri);
    Request.Method('PATCH');

    if not Client.Send(Request, Response) then
        Error('PATCH request failed');

    Response.Content().ReadAs(ResponseText);
    exit(ResponseText);
end;
```

______________________________________________________________________

## Adding Request Headers

```al
var
    Request: HttpRequestMessage;
    RequestHeaders: HttpHeaders;
begin
    Request.GetHeaders(RequestHeaders);
    RequestHeaders.Add('Accept', 'application/json');
    RequestHeaders.Add('X-Correlation-Id', CorrelationId);
    RequestHeaders.Add('API-Version', '2026-01');
end;
```

### Secret Authorization Header

```al
var
    AuthHeader: SecretText;
begin
    AuthHeader := SecretStrSubstNo('Bearer %1', BearerToken);
    RequestHeaders.Add('Authorization', AuthHeader);   // SecretText overload
end;
```

Secret headers are invisible to `Headers.Contains()` — use `Headers.ContainsSecret('Authorization')` to check for them.

______________________________________________________________________

## Base Address + Default Headers

```al
var
    Client: HttpClient;
begin
    Client.SetBaseAddress('https://api.example.com/v2/');
    Client.DefaultRequestHeaders().Add('Accept', 'application/json');
    Client.DefaultRequestHeaders().Add('X-Client-Id', ClientId);

    // All subsequent calls use the base address
    Client.Get('customers', Response);   // GET https://api.example.com/v2/customers
end;
```

______________________________________________________________________

## Timeout

```al
var
    Client: HttpClient;
begin
    Client.Timeout(30000);   // 30 seconds in milliseconds
end;
```

______________________________________________________________________

## Parsing the Response

```al
procedure ReadJsonResponse(Response: HttpResponseMessage): JsonObject
var
    ResponseText: Text;
    JsonObj: JsonObject;
begin
    Response.Content().ReadAs(ResponseText);

    if not JsonObj.ReadFrom(ResponseText) then
        Error('Response is not valid JSON: %1', ResponseText);

    exit(JsonObj);
end;
```

______________________________________________________________________

## HttpContent — Content-Type Reference

| Content type | Header value                              |
| ------------ | ----------------------------------------- |
| JSON         | `application/json`                        |
| Form data    | `application/x-www-form-urlencoded`       |
| XML          | `application/xml` or `text/xml`           |
| Plain text   | `text/plain; charset=utf-8` (default)     |
| Multipart    | `multipart/form-data;boundary=<boundary>` |

Always call `ContentHeaders.Remove('Content-Type')` before `ContentHeaders.Add(...)` — the default header must be replaced, not supplemented.

______________________________________________________________________

## HttpResponseMessage — Key Methods

```al
Response.IsSuccessStatusCode()    // true for HTTP 2xx
Response.HttpStatusCode()         // e.g. 200, 404, 429
Response.ReasonPhrase()           // e.g. 'OK', 'Not Found'
Response.Content()                // HttpContent — call ReadAs() to get body
Response.Headers()                // response headers
Response.IsBlockedByEnvironment() // true when BC platform blocked the call
```

______________________________________________________________________

## HTTP Status Codes — Common Handling

```al
case Response.HttpStatusCode() of
    200, 201, 204:
        ;   // success — proceed
    400:
        Error('Bad request — check payload format');
    401:
        Error('Unauthorized — check credentials');
    403:
        Error('Forbidden — certificate or permissions issue');
    404:
        Error('Resource not found at %1', Uri);
    429:
        Error('Rate limited — retry after %1s',
              Response.Headers().GetValues('Retry-After'));
    else
        Error('HTTP %1: %2', Response.HttpStatusCode(), Response.ReasonPhrase());
end;
```

______________________________________________________________________

## Version Notes

| Feature                                    | BC Version             |
| ------------------------------------------ | ---------------------- |
| `HttpClient.Patch()` method                | Recent addition        |
| `UseResponseCookies`, cookie methods       | BC 2024 release wave 1 |
| `UseServerCertificateValidation()`         | BC v26 (2025 wave 1)   |
| Certificate validation enforced by default | BC v27                 |
| Anti-SSRF validation (cloud)               | BC v26.11+             |
| Response size limit                        | 150 MiB (online)       |

______________________________________________________________________

## Key Rules

| Rule                                              | Detail                                                                |
| ------------------------------------------------- | --------------------------------------------------------------------- |
| Enable HttpClient per extension                   | Disabled by default — enable in Extension Management                  |
| Check `false` return before `IsSuccessStatusCode` | `false` = no response received; `Response` is invalid                 |
| Override Content-Type for JSON                    | Default is `text/plain` — must `Remove` then `Add` `application/json` |
| `Request.Content := content` copies               | Mutations to `content` after assignment do not affect the request     |
| Secret headers invisible to `Contains`            | Use `ContainsSecret()` not `Contains()` for secret headers            |
