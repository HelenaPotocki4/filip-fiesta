# AL Actionable Errors: Fix-it and Show-it Actions

**Category**: Pattern
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, ErrorInfo, Fix-it, Show-it, Actionable Errors, BC23, Error UX, Recommended Actions

______________________________________________________________________

## Overview

Actionable errors (available from BC 2023 wave 2) allow error dialogs to include recommended action buttons. A "Fix-it" action applies a known correction automatically; a "Show-it" action navigates to the related record. This transforms cryptic errors into guided recovery flows.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Standard BC error dialogs only show a message. Users must manually figure out what to change and where to change it. This creates support tickets and user frustration for preventable issues.

### When Does This Problem Occur?

- Any validation error where the system knows the correct fix
- Any error that relates to a record on a different page
- Setup missing errors where a specific field needs to be populated

### Impact

Users call support; errors are not self-service; recovery path is unclear. Users see a message but have no guided path to resolution.

______________________________________________________________________

## Solution

### Approach

Use `ErrorInfo` to construct a structured error with one or more action buttons. Choose the action type based on whether the system knows the correct value (Fix-it) or the user must navigate to make a decision (Show-it).

**Two Action Types:**

- **Fix-it Action**: System knows the correct value. Button auto-applies the fix.

  - Button label convention: "Set [Field] to [Value]"
  - Use when: solution is deterministic, one-step, user has permission, error is on the current page

- **Show-it Action**: Error relates to a record on a different page. Button opens that page.

  - Button label convention: "Show [PageName]"
  - Tooltip: "Opens page: [PageName]"
  - Use when: error references a missing or misconfigured record elsewhere

### Implementation Steps

1. **Create an ErrorInfo variable** and set Title, Message, and DetailedMessage
1. **Set RecordId** on the ErrorInfo so navigation works correctly
1. **Add Fix-it action** via `EI.AddAction(label, codeunit, procedureName)` — points to a handler codeunit
1. **Add Show-it action** via `EI.AddNavigationAction(label)` then `EI.PageNo()` and `EI.RecordId()`
1. **Implement the Fix-it handler codeunit** with a public procedure that accepts `ErrorInfo`
1. **Call `Error(EI)`** to raise the structured error

### Key Points

- **BC version requirement**: `AddAction`/`AddNavigationAction` require BC 2023 wave 2+; earlier versions silently ignore actions but still show the Message
- **Fix-it handler must be PUBLIC**: not `local` — the platform calls it from outside the codeunit
- **RecordId on ErrorInfo enables navigation**: the "Show [Page]" button uses the RecordId to open the correct record
- **Always include a descriptive Message**: older BC versions show only the Message text as fallback
- **Combine with voice guidelines**: see `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md` for correct title and message wording

______________________________________________________________________

## Examples

### Example 1: Fix-it and Show-it Combined

**Context**: Payment terms missing on a customer — system knows a default value (Fix-it) and can show the customer card (Show-it).

```al
procedure RaisePaymentTermsError(var Cust: Record Customer)
var
    EI: ErrorInfo;
begin
    EI.Title := 'Payment terms are missing';
    EI.Message := 'Add payment terms to this customer before posting the invoice.';
    EI.DetailedMessage := 'BC needs payment terms to calculate invoice due dates. ' +
        'Without them, the posting will fail.';
    EI.RecordId(Cust.RecordId);

    // Fix-it action — calls a handler codeunit procedure
    EI.AddAction(
        'Set to NET30',               // Button label
        Codeunit::"Payment Fix CU",   // Handler codeunit
        'SetToNet30');                // Procedure name in handler

    // Show-it (navigation) action
    EI.AddNavigationAction('Show Customer Card');
    EI.PageNo(Page::"Customer Card");
    EI.RecordId(Cust.RecordId);

    Error(EI);
end;
```

**Explanation**: The error dialog shows two action buttons. "Set to NET30" applies the fix automatically. "Show Customer Card" opens the customer in the customer card page.

### Example 2: Fix-it Handler Codeunit

**Context**: The handler codeunit that the Fix-it button calls.

```al
codeunit 50200 "Payment Fix CU"
{
    procedure SetToNet30(EI: ErrorInfo)
    var
        Cust: Record Customer;
    begin
        // EI.RecordId holds the customer record
        if Cust.Get(EI.RecordId()) then begin
            Cust.Validate("Payment Terms Code", 'NET30');
            Cust.Modify(true);
            Message('Payment terms set to NET30.');
        end;
    end;
}
```

**Explanation**: The procedure must be public (not `local`). It receives the `ErrorInfo` and uses the `RecordId` to retrieve and update the correct record. After modifying, it shows a confirmation message.

### Example 3: Decision Table — Choosing Action Type

**Context**: Reference table for choosing between Fix-it and Show-it.

| Condition                                   | Action Type                |
| ------------------------------------------- | -------------------------- |
| System knows the correct value              | Fix-it                     |
| Error is about a record on the current page | Fix-it                     |
| Fixing requires navigating to another page  | Show-it                    |
| Multiple possible correct values            | Show-it (user must choose) |
| User may not have permission to fix         | Show-it only (safer)       |

### Example 4: Show-it Only — Blocked Customer

**Context**: Invoice blocked because customer has Blocked = All — system cannot auto-fix, but can navigate.

```al
procedure RaiseCustomerBlockedError(var Cust: Record Customer)
var
    EI: ErrorInfo;
begin
    EI.Title := 'Customer is blocked';
    EI.Message := 'This customer is blocked for all transactions. ' +
        'Open the customer card to change the blocked status before posting.';
    EI.RecordId(Cust.RecordId);

    EI.AddNavigationAction('Show Customer Card');
    EI.PageNo(Page::"Customer Card");
    EI.RecordId(Cust.RecordId);

    Error(EI);
end;
```

**Explanation**: No Fix-it is used because the correct "Blocked" value is a business decision the user must make. Show-it navigates directly to the record where the change can be made.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Fix-it: missing required setup (payment terms, posting groups, dimension values)
- Fix-it: field value out of allowed range where the correct value is deterministic
- Show-it: invoice blocked because the customer has "Blocked = All"
- Show-it: item blocked or deprecated — navigate to the item card

### When NOT to Apply This Knowledge

- Do not use Fix-it: when the fix involves complex multi-step decisions the user must make
- Do not use Fix-it: when the user may not have permission to modify the target record
- Do not use either: when the error occurs in BC versions older than BC 2023 wave 2 and must fully degrade — test the Message fallback

______________________________________________________________________

## Related Knowledge

### Related Articles

- `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md` — correct error message text and tone
- `AL_PATTERN_ERROR_HANDLING.md` — ErrorInfo for collecting multiple validation errors
- `AL_ROBUST_CODING_PRINCIPLES.md` — error handling at process boundaries

### See Also

- `ErrorInfo.Collectible := true` — set on all ErrorInfo objects as good metadata practice (see error collection pattern)
- Fix-it handler codeunit procedures must be public and accept `ErrorInfo` as the only parameter

______________________________________________________________________

## References

### Documentation

- Microsoft Learn: "Actionable Errors" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-actionable-errors
- Microsoft Learn: "ErrorInfo Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/errorinfo/errorinfo-data-type
- BC 2023 Wave 2 Release Notes: AddAction / AddNavigationAction

______________________________________________________________________

## Version History

| Date       | Version | Changes          | Author          |
| ---------- | ------- | ---------------- | --------------- |
| 2026-05-29 | 1.0     | Initial creation | Developer Agent |
