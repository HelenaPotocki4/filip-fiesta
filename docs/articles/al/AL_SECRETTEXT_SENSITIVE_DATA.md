# AL SecretText — Sensitive Data Pattern

**Category**: 🎯 Patterns
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, SecretText, Credentials, Security, NonDebuggable, SecretStrSubstNo, HttpClient, API Keys, Sensitive Data
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

`SecretText` (BC 2023 release wave 2, version 23+) prevents sensitive values from appearing in the AL debugger or snapshot files. The type system enforces protection automatically — once a value is in a `SecretText` variable, it cannot leak to `Text` or `Variant` without an explicit (and restricted) unwrap operation.

______________________________________________________________________

## Core Rules — Assignment Constraints

```al
var
    PlainText: Text;
    Credential: SecretText;
begin
    // ✅ Text → SecretText: allowed
    Credential := PlainText;

    // ❌ SecretText → Text: compiler error
    PlainText := Credential;

    // ❌ String literal → SecretText: compiler error (prevents hardcoding)
    Credential := 'my-secret-key';

    // ❌ SecretText as Text parameter: compiler error
    ProcessText(Credential);   // if ProcessText expects Text

    // ✅ SecretText → SecretText: allowed
    OtherCredential := Credential;
end;
```

The compiler blocks:

- Assigning a `SecretText` to `Text` or `Code`
- Passing `SecretText` where `Text` is expected
- Assigning a string literal to `SecretText` (prevents accidental hardcoding)

______________________________________________________________________

## Retrieving a Credential — `[NonDebuggable]`

Only the **retrieval** procedure needs `[NonDebuggable]`. Once the value is in a `SecretText`, all procedures that pass it around are automatically protected by the type system — they do not need `[NonDebuggable]`.

```al
[NonDebuggable]
procedure GetApiCredential(KeyName: Text): SecretText
var
    IsolatedStorage: Codeunit "Isolated Storage";
    Value: SecretText;
begin
    if not IsolatedStorage.Get(KeyName, DataScope::Module, Value) then
        Error('Credential %1 not found in Isolated Storage.', KeyName);
    exit(Value);
end;
```

After retrieval, pass the `SecretText` through the call chain as a normal parameter — no further attributes are needed:

```al
// No [NonDebuggable] needed here — SecretText protects automatically
procedure CallExternalApi(ApiKeyName: Text; RequestBody: Text)
var
    ApiKey: SecretText;
begin
    ApiKey := GetApiCredential(ApiKeyName);
    SendRequest(RequestBody, ApiKey);        // passes SecretText safely
end;
```

______________________________________________________________________

## Storing Credentials — Isolated Storage

```al
[NonDebuggable]
procedure StoreApiCredential(KeyName: Text; Secret: SecretText)
var
    IsolatedStorage: Codeunit "Isolated Storage";
begin
    IsolatedStorage.Set(KeyName, Secret, DataScope::Module);
end;
```

Use `DataScope::Module` for app-level secrets, `DataScope::Company` for per-company secrets.

______________________________________________________________________

## Composing Secret Values — `SecretStrSubstNo`

`SecretStrSubstNo` builds `SecretText` values from a format string and `SecretText` parameters:

```al
// Bearer token header
AuthHeader := SecretStrSubstNo('Bearer %1', BearerToken);

// Concatenation
FullCredential := SecretStrSubstNo('%1:%2', Username, Password);

// URI with embedded key
SecretUri := SecretStrSubstNo('https://api.example.com/data?key=%1', ApiKey);
```

Format string is `Text`; all `%N` parameters and the return value are `SecretText`.

______________________________________________________________________

## HTTP Integration

The entire HTTP stack accepts `SecretText` for sensitive parts:

### Secret Authorization Header

```al
var
    Headers: HttpHeaders;
    AuthHeader: SecretText;
begin
    Request.GetHeaders(Headers);
    AuthHeader := SecretStrSubstNo('Bearer %1', BearerToken);
    Headers.Add('Authorization', AuthHeader);

    // Checking: secret headers are invisible to Contains()
    if Headers.ContainsSecret('Authorization') then ...   // ✅
    if Headers.Contains('Authorization') then ...         // ❌ returns false
end;
```

### Secret URI

```al
var
    SecretUri: SecretText;
begin
    SecretUri := SecretStrSubstNo('https://api.example.com/v1/data?apiKey=%1', ApiKey);
    Request.SetSecretRequestUri(SecretUri);
end;
```

### Secret Request Body

```al
var
    SecretBody: SecretText;
begin
    SecretBody := SecretStrSubstNo('{"token":"%1"}', AccessToken);
    Request.Content.WriteFrom(SecretBody);
end;
```

### Full Pattern — Authenticated Request

```al
procedure SendSecureRequest(ApiKeyName: Text; Payload: Text)
var
    Client: HttpClient;
    Request: HttpRequestMessage;
    Response: HttpResponseMessage;
    ApiKey: SecretText;
    AuthHeader: SecretText;
    Headers: HttpHeaders;
begin
    ApiKey := GetApiCredential(ApiKeyName);
    AuthHeader := SecretStrSubstNo('Bearer %1', ApiKey);

    Request.SetRequestUri('https://api.example.com/endpoint');
    Request.Method('POST');

    Request.GetHeaders(Headers);
    Headers.Add('Authorization', AuthHeader);

    Request.Content.WriteFrom(Payload);

    if not Client.Send(Request, Response) then
        Error('Request failed');
end;
```

For full error handling patterns, see [AL HTTP Client Integration Guide](AL_HTTP_CLIENT_INTEGRATION_GUIDE.md).

______________________________________________________________________

## JSON Integration

```al
// Inject a secret value into a JSON payload before sending
JsonObj.WriteWithSecretsTo('$.apiKey', ApiKeySecret, SecretPayload);

// Multiple secret fields — declare the Dictionary in the var section
var
    Secrets: Dictionary of [Text, SecretText];
begin
    Secrets.Add('$.apiKey', ApiKeySecret);
    Secrets.Add('$.clientSecret', ClientSecretValue);
    JsonObj.WriteWithSecretsTo(Secrets, SecretPayload);
end;
```

The result is a `SecretText` containing the JSON string with secrets embedded.

______________________________________________________________________

## `Unwrap()` — OnPrem Only

```al
[NonDebuggable]
local procedure GetRawForDotNetInterop(Credential: SecretText): Text
begin
    exit(Credential.Unwrap());   // OnPrem scope only — compiler warning otherwise
end;
```

`Unwrap()` extracts the plain text value. Restrictions:

- **OnPrem scope only** — not available in AppSource/SaaS extensions.
- Produces a compiler warning unless inside a `[NonDebuggable]` procedure.
- Intended solely for .NET interoperability.
- **Do not use for general text extraction.**

______________________________________________________________________

## What NOT to Do

```al
// ❌ Store credentials in Text fields or global variables
var
    ApiKey: Text;   // visible in debugger

// ❌ Hardcode credentials
Credential := 'super-secret-key-123';   // compiler blocks this

// ❌ Log credentials
Session.LogMessage('0001', Credential, Verbosity::Normal, ...);  // compiler blocks

// ❌ Use Unwrap() in AppSource apps
// ❌ Pass credentials via Message(), Error(), StrSubstNo()
```

______________________________________________________________________

## Key Rules

| Rule                                   | Detail                                                                       |
| -------------------------------------- | ---------------------------------------------------------------------------- |
| Available from                         | BC version 23 (2023 release wave 2)                                          |
| `[NonDebuggable]` scope                | Only the retrieval procedure needs it; type system protects the rest         |
| Hardcoded literals blocked             | Compiler prevents `Credential := 'value'`                                    |
| `Headers.Contains` vs `ContainsSecret` | Secret headers are invisible to `Contains()`; use `ContainsSecret()`         |
| `Unwrap()` restriction                 | OnPrem scope only; warn in non-`[NonDebuggable]` context; avoid in AppSource |
| `ReadAs(var SecretText)`               | Only works if content was written with `WriteFrom(SecretText)`               |
