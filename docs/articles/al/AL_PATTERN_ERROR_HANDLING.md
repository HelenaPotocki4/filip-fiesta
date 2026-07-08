# AL Error Handling Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, Error Handling, ErrorInfo, TryFunction, Error Collection, Collectible, Validation, User Experience, Posting
**Date Added**: 2026-06-28

______________________________________________________________________

## When to Use

Apply this pattern when:

- **Validating multiple fields before a posting operation** — surface all problems at once instead of making users fix one error, re-run, discover the next error, and repeat
- **Batch operations** — collect all errors across multiple records before stopping, so users can fix everything in one pass
- **Any user-triggered process** where a single cryptic `Error()` call would leave users confused about what failed and how to recover
- **API operations** that need structured error responses with machine-readable context

Do NOT apply this pattern when:

- Writing a **simple single-field `OnValidate` trigger** — a plain `Error()` is appropriate and sufficient; collectible errors add complexity with no benefit
- Handling **internal developer assertions** that should never reach end users — use assertion patterns or guard clauses instead, not user-facing `ErrorInfo`
- The error is **non-recoverable at runtime** and no user action can fix it — raise a standard `Error()` without collection overhead

______________________________________________________________________

## The Pattern

The standard AL `Error()` function halts execution on the first failure. For multi-field
validation or batch operations this forces users into a slow error-fix-rerun cycle.
Business Central's `ErrorInfo` type and the `Error Message Management` codeunit provide
four complementary mechanisms to improve this experience.

### Mechanism 1 — Collectible Errors (ErrorInfo.Collectible)

Mark errors as collectible so AL accumulates them during a process run rather than
stopping at the first failure. The runtime collects all `Collectible := true` errors
and presents them together after the codeunit completes (or fails).

```al
var
    ErrInfo: ErrorInfo;
begin
    ErrInfo.Message := 'Customer No. must be filled.';
    ErrInfo.Collectible := true;
    Error(ErrInfo);  // does not halt when inside a collectible-error context
end;
```

The caller checks collected errors after running the codeunit:

```al
var
    ErrorMessages: Record "Error Message" temporary;
begin
    if not Codeunit.Run(Codeunit::"My Validation CU", Rec) then begin
        // All collected errors are available here — not just the first one
        // Display or process ErrorMessages as needed
    end;
end;
```

### Mechanism 2 — Structured ErrorInfo (Title + Message + DetailedMessage + RecordId)

Provide users with a clear, three-level error structure instead of a bare string:

| Property          | Purpose                                                                 |
| ----------------- | ----------------------------------------------------------------------- |
| `Title`           | Short headline (sentence case, no punctuation) — identifies the problem |
| `Message`         | One or two sentences — explains the problem and what to do              |
| `DetailedMessage` | Technical context hidden by default — safe for field names, IDs         |
| `RecordId`        | Links the error to a record — enables ShowIt navigation actions         |

```al
var
    ErrInfo: ErrorInfo;
begin
    ErrInfo.Title := 'Sales order cannot be posted';
    ErrInfo.Message := 'The quantity on line 1 exceeds the available inventory.';
    ErrInfo.DetailedMessage :=
        'Available: 5, Required: 10. Adjust the quantity or replenish inventory before posting.';
    ErrInfo.RecordId := SalesLine.RecordId;
    Error(ErrInfo);
end;
```

See `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` for adding Fix-it and Show-it action buttons
to this structure, and `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md` for title/message wording rules.

### Mechanism 3 — TryFunction (Recoverable Operations)

A `[TryFunction]` procedure catches runtime errors without crashing the calling context.
Use it to attempt an operation and branch on success or failure without relying on
`if Codeunit.Run(...)` for every case.

```al
[TryFunction]
local procedure TryPostSalesOrder(SalesHeader: Record "Sales Header"): Boolean
begin
    Codeunit.Run(Codeunit::"Sales-Post", SalesHeader);
end;
```

Caller pattern:

```al
if TryPostSalesOrder(SalesHeader) then
    Message('Posted successfully.')
else
    ShowPostingError();
```

**Hard restrictions on TryFunction** (enforced by CodeCop — see `AL_CLEAN_CODE_CHECKLIST.md`):

- `var` parameters are **not permitted** inside a `TryFunction` — the compiler rejects them
- **Database writes** (Insert, Modify, Delete) are **not permitted** inside a `TryFunction` — use `Codeunit.Run()` for transactional posting instead
- A `TryFunction` cannot call another `TryFunction` in a way that chains transactions

See `AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md` for how `Codeunit.Run()` and implicit commits interact with this pattern.

### Mechanism 4 — Error Message Management Codeunit (Batch Operations)

For complex batch scenarios, the built-in `Error Message Management` codeunit activates
a structured collection mode. It captures errors without throwing them, then makes them
available for bulk display or logging.

```al
var
    ErrorMessageMgt: Codeunit "Error Message Management";
    ErrorMessageHandler: Codeunit "Error Message Handler";
    TempErrorMessage: Record "Error Message" temporary;
begin
    // Activate collection — errors from this point are captured, not thrown
    ErrorMessageMgt.Activate(ErrorMessageHandler);

    // Run validation — errors accumulate rather than halting
    MyValidation.Run();

    // Retrieve all collected errors
    if ErrorMessageMgt.GetErrors(TempErrorMessage) then begin
        // TempErrorMessage now contains all errors — display or log them
        TempErrorMessage.FindSet();
        repeat
            // Process each error record
        until TempErrorMessage.Next() = 0;
    end;
end;
```

______________________________________________________________________

## Example

### Example 1 — Collectible Multi-Field Validation Before Posting

**Context**: A pre-posting validation codeunit that checks multiple required fields on a
Sales Header. Without collectible errors, the user discovers one missing field at a time.

```al
codeunit 50100 "Sales Header Validator"
{
    trigger OnRun()
    var
        SalesHeader: Record "Sales Header";
    begin
        SalesHeader := Rec;
        ValidateCustomer(SalesHeader);
        ValidatePostingDate(SalesHeader);
        ValidateShipmentDate(SalesHeader);
    end;

    local procedure ValidateCustomer(SalesHeader: Record "Sales Header")
    var
        ErrInfo: ErrorInfo;
    begin
        if SalesHeader."Sell-to Customer No." = '' then begin
            ErrInfo.Title := 'Customer number is missing';
            ErrInfo.Message := 'Add a customer number to the sales order before posting.';
            ErrInfo.RecordId := SalesHeader.RecordId;
            ErrInfo.Collectible := true;
            Error(ErrInfo);
        end;
    end;

    local procedure ValidatePostingDate(SalesHeader: Record "Sales Header")
    var
        ErrInfo: ErrorInfo;
    begin
        if SalesHeader."Posting Date" = 0D then begin
            ErrInfo.Title := 'Posting date is missing';
            ErrInfo.Message := 'Set a posting date on the sales order before posting.';
            ErrInfo.RecordId := SalesHeader.RecordId;
            ErrInfo.Collectible := true;
            Error(ErrInfo);
        end;
    end;

    local procedure ValidateShipmentDate(SalesHeader: Record "Sales Header")
    var
        ErrInfo: ErrorInfo;
    begin
        if SalesHeader."Shipment Date" = 0D then begin
            ErrInfo.Title := 'Shipment date is missing';
            ErrInfo.Message := 'Set a shipment date before posting.';
            ErrInfo.RecordId := SalesHeader.RecordId;
            ErrInfo.Collectible := true;
            Error(ErrInfo);
        end;
    end;
}
```

**Caller** — runs the validator and surfaces all errors at once:

```al
if not Codeunit.Run(Codeunit::"Sales Header Validator", SalesHeader) then begin
    // All three validation errors are available here, not just the first one
    // The platform presents them in a consolidated error dialog
end;
```

**Result**: If all three fields are missing, the user sees all three errors in one dialog —
one correction pass instead of three separate rerun cycles.

______________________________________________________________________

### Example 2 — TryFunction for Recoverable Posting Attempt

**Context**: A background batch runner that attempts to post each sales order and logs
failures without crashing the entire batch.

```al
codeunit 50101 "Batch Post Sales Orders"
{
    trigger OnRun()
    var
        SalesHeader: Record "Sales Header";
    begin
        SalesHeader.SetRange(Status, SalesHeader.Status::Released);
        if SalesHeader.FindSet() then
            repeat
                if not TryPostSalesOrder(SalesHeader) then
                    LogPostingFailure(SalesHeader, GetLastErrorText());
            until SalesHeader.Next() = 0;
    end;

    [TryFunction]
    local procedure TryPostSalesOrder(SalesHeader: Record "Sales Header"): Boolean
    begin
        // var parameters are NOT permitted in TryFunction — pass by value
        // Codeunit.Run handles the transaction — no direct DB writes here
        Codeunit.Run(Codeunit::"Sales-Post", SalesHeader);
    end;

    local procedure LogPostingFailure(SalesHeader: Record "Sales Header"; ErrorText: Text)
    begin
        // Record the failure for the operator to review after the batch completes
        Session.LogMessage(
            '0000ERR',
            StrSubstNo('Failed to post Sales Order %1: %2', SalesHeader."No.", ErrorText),
            Verbosity::Error,
            DataClassification::SystemMetadata,
            TelemetryScope::ExtensionPublisher,
            'Category', 'SalesPosting');
    end;
}
```

**Key points**: `TryPostSalesOrder` delegates to `Codeunit.Run` for the actual posting
(which handles transaction boundaries). `GetLastErrorText()` retrieves the failure reason
after a `TryFunction` returns false. The batch continues regardless of individual failures.

______________________________________________________________________

### Example 3 — When to Choose Each Mechanism

| Scenario                                      | Mechanism to Use                                                                     |
| --------------------------------------------- | ------------------------------------------------------------------------------------ |
| Single-field `OnValidate` trigger             | Plain `Error()` — no overhead needed                                                 |
| Multiple fields validated before posting      | Collectible `ErrorInfo` (Mechanism 1)                                                |
| Structured, navigable error with RecordId     | `ErrorInfo` with Title/Message/RecordId (Mechanism 2)                                |
| Error dialog needs Fix-it or Show-it buttons  | Add `AddAction` / `AddNavigationAction` — see `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` |
| Attempt-and-recover without crashing caller   | `[TryFunction]` (Mechanism 3)                                                        |
| Large batch — collect all errors, then report | `Error Message Management` codeunit (Mechanism 4)                                    |
| Internal guard / developer assertion          | Guard clause with plain `Error()` — not user-facing                                  |

______________________________________________________________________

## Related Articles

- `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` — Fix-it and Show-it action buttons on `ErrorInfo`; complements the structured error approach in Mechanism 2
- `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md` — rules for title and message text, tone, Label variable requirements
- `AL_CLEAN_CODE_CHECKLIST.md` — TryFunction restrictions and CodeCop rules that enforce them
- `AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md` — how `Codeunit.Run()` manages transaction boundaries relevant to Mechanism 3 and 4

______________________________________________________________________

## References

- Microsoft Learn: "Error Handling" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-error-handling
- Microsoft Learn: "ErrorInfo Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/errorinfo/errorinfo-data-type
- Microsoft Learn: "Collecting Errors" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-error-collection
- Microsoft Learn: "TryFunction Attribute" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/attributes/devenv-tryfunction-attribute
- alguidelines.dev: "Error Handling Pattern"

______________________________________________________________________

## Version History

| Date       | Version | Changes          | Author         |
| ---------- | ------- | ---------------- | -------------- |
| 2026-06-28 | 1.0     | Initial creation | Article Writer |
