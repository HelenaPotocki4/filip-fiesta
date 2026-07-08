# AL Error Handling Guide

This document provides comprehensive error handling patterns for AL Language in Business Central 27+.

**Project**: BE-terna Retail\
**BC Version**: 27.0+\
**Pattern**: ErrorInfo with Labels (BC 27+ standard)

______________________________________________________________________

## Table of Contents

- [BC 27 ErrorInfo Pattern](#bc-27-errorinfo-pattern-required)
- [ErrorInfo Properties](#errorinfo-properties)
- [Localization Requirements](#localization-requirements)
- [Adding Actions](#adding-actions)
- [Error Helper Patterns](#error-helper-patterns)
- [Generic Principles](#generic-error-handling-principles)

______________________________________________________________________

## BC 27 ErrorInfo Pattern (REQUIRED)

**⚠️ CRITICAL: Always use ErrorInfo with Labels for BC 27+ projects**

### Complete Example

**This is the ONLY acceptable pattern for new code:**

```al
local procedure RaiseDocumentConflictError(RetailHeader: Record "Retail Header-RetBET")
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Document Number Conflict';
    MessageLbl: Label 'Cannot post because document ID %1 is already assigned.', Comment = '%1 = Document Number';
    DetailedLbl: Label 'The posting number is already in use. This typically occurs when: 1) The document was already posted, 2) Another document used this number, or 3) The number series needs updating. To resolve: 1) Check if this is a duplicate, 2) Review number series configuration, 3) Contact your administrator.';
    ViewDocLbl: Label 'View Document';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, RetailHeader."Posting No.");
    ErrorInfo.DetailedMessage := DetailedLbl;
    ErrorInfo.RecordId := RetailHeader.RecordId;
    ErrorInfo.PageNo := Page::"Retail Document-RetBET";
    ErrorInfo.FieldNo := RetailHeader.FieldNo("Posting No.");
    ErrorInfo.AddNavigationAction(ViewDocLbl);
    ErrorInfo.Collectible := true;
    Error(ErrorInfo);
end;
```

### Why ErrorInfo?

**Benefits over old Error() pattern:**

- ✅ Structured error information
- ✅ Clickable navigation to related records
- ✅ Custom actions (buttons in error dialog)
- ✅ Collectible errors for batch validation
- ✅ Detailed troubleshooting information
- ✅ Better user experience

**Old pattern (DON'T USE):**

```al
// ❌ OLD WAY - Don't use in new code
Error('Cannot post document %1', DocNo);
```

______________________________________________________________________

## ErrorInfo Properties

| Property          | Required    | Description                    | Example                                                                  |
| ----------------- | ----------- | ------------------------------ | ------------------------------------------------------------------------ |
| `Title`           | **Yes**     | Short error title (3-5 words)  | `TitleLbl: Label 'Document Already Exists';`                             |
| `Message`         | **Yes**     | Primary error message          | `MessageLbl: Label 'Cannot post document %1.', Comment = '%1 = Doc No';` |
| `DetailedMessage` | Recommended | Extended troubleshooting steps | `DetailedLbl: Label 'This error occurs when...';`                        |
| `RecordId`        | Recommended | Links to specific record       | `ErrorInfo.RecordId := Rec.RecordId;`                                    |
| `PageNo`          | Recommended | Page to open on click          | `ErrorInfo.PageNo := Page::"My Page";`                                   |
| `FieldNo`         | Optional    | Specific field causing error   | `ErrorInfo.FieldNo := Rec.FieldNo("Field Name");`                        |
| `Collectible`     | Optional    | Allow batch validation         | `ErrorInfo.Collectible := true;`                                         |

### Property Guidelines

**Title:**

- Keep it short (3-5 words)
- Use noun phrases ("Document Not Found", "Quantity Exceeded")
- Don't include technical details

**Message:**

- Primary user-facing explanation
- Include placeholders for dynamic values (%1, %2, etc.)
- Keep it concise (1-2 sentences)

**DetailedMessage:**

- Extended explanation
- Include troubleshooting steps
- Numbered lists work well
- Help user resolve the issue independently

**RecordId:**

- Links error to specific database record
- Clicking error opens the record
- User can see context

**PageNo:**

- Page that opens when user clicks error
- Usually the card/document page
- Provides quick navigation

**FieldNo:**

- Highlights specific field causing error
- Focuses user attention
- Helps with data entry errors

**Collectible:**

- Set to `true` for batch validation
- Allows collecting multiple errors
- User sees all errors at once
- Better UX for bulk operations

______________________________________________________________________

## Localization Requirements

**⚠️ CRITICAL: Hardcoded text is NEVER acceptable in AL Language**

**This applies to ALL text, not just ErrorInfo. Labels are the UNIVERSAL pattern.**

### Hardcoded Text (NEVER DO THIS)

**❌ WRONG - Hardcoded text:**

```al
// ❌ NEVER - Hardcoded in ErrorInfo
ErrorInfo.Title := 'Document Not Found';  // WRONG!
ErrorInfo.Message := StrSubstNo('Cannot find document %1', DocNo);  // WRONG!

// ❌ NEVER - Hardcoded in Error/Message
Error('Document not found');  // WRONG!
Message('Processing completed');  // WRONG!

// ❌ NEVER - Hardcoded in Confirm
if Confirm('Do you want to continue?') then  // WRONG!
```

### Labels (ALWAYS USE THIS)

**✅ CORRECT - Labels (ALWAYS required):**

```al
var
    TitleLbl: Label 'Document Not Found';
    MessageLbl: Label 'Cannot find document %1.', Comment = '%1 = Document Number';
    ProcessingMsg: Label 'Processing completed.';
    ContinueQst: Label 'Do you want to continue?';
begin
    // ✅ ErrorInfo with Labels
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, DocNo);
    
    // ✅ Standard Error/Message with Labels
    Error(MessageLbl, DocNo);
    Message(ProcessingMsg);
    
    // ✅ Confirm with Labels
    if Confirm(ContinueQst, false) then
end;
```

### Locked Labels (Technical Text)

**For text that should NEVER be translated:**

```al
var
    APIEndpointTxt: Label 'https://api.example.com/v1', Locked = true;
    ErrorCodeTxt: Label 'ERR_INVALID_JSON', Locked = true;
begin
    // Locked = true prevents translation (for technical text)
    CallAPI(APIEndpointTxt);
    LogError(ErrorCodeTxt);
end;
```

### Label Guidelines

1. **Always declare Labels** - Never hardcode text
1. **Use descriptive names**:
   - `TitleLbl` - Error titles
   - `MessageLbl`, `Err` - Error messages
   - `Qst` - Questions (Confirm dialogs)
   - `Msg` - Informational messages
   - `Txt` - General text
1. **Add Comment parameter** - Explain placeholders (%1, %2, etc.) for translators
1. **Use Locked = true** - For technical text that should never be translated
1. **This is mandatory** - Not optional, not just best practice

______________________________________________________________________

## Adding Actions

### Navigation Actions

**Opens the related record when clicked:**

```al
var
    ViewDocLbl: Label 'View Document';
begin
    ErrorInfo.AddNavigationAction(ViewDocLbl);
end;
```

**How it works:**

- User clicks "View Document" button in error dialog
- BC opens the page specified in `ErrorInfo.PageNo`
- Page shows the record specified in `ErrorInfo.RecordId`

### Custom Actions

**Calls a procedure when clicked:**

```al
var
    CheckSettingsLbl: Label 'Check Settings';
begin
    ErrorInfo.AddAction(CheckSettingsLbl, Codeunit::"My Codeunit", 'OpenSettingsPage');
end;
```

**How it works:**

- User clicks "Check Settings" button
- BC calls `OpenSettingsPage()` procedure in "My Codeunit"
- Procedure can open pages, show messages, fix issues automatically

### Multiple Actions

**You can add multiple actions:**

```al
var
    ViewDocLbl: Label 'View Document';
    CheckSettingsLbl: Label 'Check Settings';
    ContactAdminLbl: Label 'Contact Administrator';
begin
    ErrorInfo.AddNavigationAction(ViewDocLbl);
    ErrorInfo.AddAction(CheckSettingsLbl, Codeunit::"Setup Codeunit", 'OpenSetup');
    ErrorInfo.AddAction(ContactAdminLbl, Codeunit::"Support Codeunit", 'SendSupportEmail');
end;
```

______________________________________________________________________

## Error Helper Patterns

### Centralized Error Handling

**Best Practice: Create reusable error helper procedures**

```al
codeunit 50100 "Error Handler"
{
    procedure RaiseQuantityExceededError(CurrentQty: Decimal; MaxQty: Decimal)
    var
        ErrorInfo: ErrorInfo;
        TitleLbl: Label 'Quantity Exceeded';
        MessageLbl: Label 'Quantity (%1) cannot exceed maximum (%2).', Comment = '%1 = Current Quantity, %2 = Maximum Quantity';
        DetailedLbl: Label 'The entered quantity exceeds the maximum allowed. To resolve: 1) Reduce the quantity, 2) Check inventory availability, 3) Verify maximum limits in setup.';
        CheckInventoryLbl: Label 'Check Inventory';
    begin
        ErrorInfo.Title := TitleLbl;
        ErrorInfo.Message := StrSubstNo(MessageLbl, CurrentQty, MaxQty);
        ErrorInfo.DetailedMessage := DetailedLbl;
        ErrorInfo.Collectible := true;
        ErrorInfo.AddAction(CheckInventoryLbl, Codeunit::"Item Availability", 'CheckAvailability');
        Error(ErrorInfo);
    end;
    
    procedure RaiseRecordNotFoundError(RecordName: Text; RecordId: RecordId)
    var
        ErrorInfo: ErrorInfo;
        TitleLbl: Label 'Record Not Found';
        MessageLbl: Label '%1 not found.', Comment = '%1 = Record Name';
        DetailedLbl: Label 'The record may have been deleted or you may not have permission to view it.';
    begin
        ErrorInfo.Title := TitleLbl;
        ErrorInfo.Message := StrSubstNo(MessageLbl, RecordName);
        ErrorInfo.DetailedMessage := DetailedLbl;
        ErrorInfo.RecordId := RecordId;
        Error(ErrorInfo);
    end;
    
    procedure RaiseValidationError(FieldName: Text; FieldValue: Text; ValidationRule: Text)
    var
        ErrorInfo: ErrorInfo;
        TitleLbl: Label 'Validation Failed';
        MessageLbl: Label 'Value "%2" in field "%1" does not meet validation rule: %3', Comment = '%1 = Field Name, %2 = Field Value, %3 = Validation Rule';
    begin
        ErrorInfo.Title := TitleLbl;
        ErrorInfo.Message := StrSubstNo(MessageLbl, FieldName, FieldValue, ValidationRule);
        ErrorInfo.Collectible := true;
        Error(ErrorInfo);
    end;
}
```

### Usage

```al
procedure ValidateQuantity(Qty: Decimal; MaxQty: Decimal)
var
    ErrorHandler: Codeunit "Error Handler";
begin
    if Qty > MaxQty then
        ErrorHandler.RaiseQuantityExceededError(Qty, MaxQty);
end;
```

______________________________________________________________________

## Generic Error Handling Principles

**For reference (other languages):**

1. **Fail Fast** - Validate inputs early, throw errors immediately
1. **Be Specific** - Use specific exception types, not generic ones
1. **Add Context** - Include relevant information in error messages
1. **Log Appropriately** - Log errors with stack traces and context
1. **User-Friendly Messages** - Show localized, non-technical messages to users
1. **Clean Up Resources** - Always clean up in finally blocks (or AL triggers)
1. **Don't Swallow Exceptions** - Either handle or propagate, never silently ignore

### Generic Exception Hierarchy (Other Languages)

**Python Example:**

```python
class ApplicationError(Exception):
    """Base exception for application errors."""
    pass

class BusinessLogicError(ApplicationError):
    """Raised for business rule violations."""
    pass

class ValidationError(ApplicationError):
    """Raised for validation failures."""
    pass

# Usage
def delete_entity(entity_id: int):
    if not entity:
        raise NotFoundError(f"Entity {entity_id} not found")
```

**C# Example:**

```csharp
public class ApplicationException : Exception
{
    public ApplicationException(string message) : base(message) { }
}

public class BusinessLogicException : ApplicationException
{
    public BusinessLogicException(string message) : base(message) { }
}
```

______________________________________________________________________

## Standard Error Categories

### Validation Errors

```al
procedure RaiseValidationError(FieldName: Text; Reason: Text)
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Validation Failed';
    MessageLbl: Label 'Field "%1": %2', Comment = '%1 = Field Name, %2 = Reason';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, FieldName, Reason);
    ErrorInfo.Collectible := true;
    Error(ErrorInfo);
end;
```

### Business Logic Errors

```al
procedure RaiseBusinessRuleViolation(RuleName: Text; Details: Text)
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Business Rule Violation';
    MessageLbl: Label 'Rule "%1" violated: %2', Comment = '%1 = Rule Name, %2 = Details';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, RuleName, Details);
    Error(ErrorInfo);
end;
```

### Permission Errors

```al
procedure RaisePermissionError(Operation: Text)
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Permission Denied';
    MessageLbl: Label 'You do not have permission to %1.', Comment = '%1 = Operation';
    DetailedLbl: Label 'Contact your administrator to request access.';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, Operation);
    ErrorInfo.DetailedMessage := DetailedLbl;
    Error(ErrorInfo);
end;
```

### Data Integrity Errors

```al
procedure RaiseDataIntegrityError(Description: Text)
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Data Integrity Error';
    DetailedLbl: Label 'This error indicates a data consistency issue. Contact your administrator.';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := Description;
    ErrorInfo.DetailedMessage := DetailedLbl;
    Error(ErrorInfo);
end;
```

______________________________________________________________________

## Migration from Old Error() Pattern

### Old Pattern

```al
// ❌ OLD WAY
if not Customer.Get(CustomerNo) then
    Error('Customer %1 not found', CustomerNo);
```

### New Pattern

```al
// ✅ NEW WAY (BC 27+)
procedure ValidateCustomerExists(CustomerNo: Code[20])
var
    Customer: Record Customer;
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Customer Not Found';
    MessageLbl: Label 'Customer %1 does not exist.', Comment = '%1 = Customer No.';
    DetailedLbl: Label 'Verify the customer number is correct or create a new customer.';
begin
    if not Customer.Get(CustomerNo) then begin
        ErrorInfo.Title := TitleLbl;
        ErrorInfo.Message := StrSubstNo(MessageLbl, CustomerNo);
        ErrorInfo.DetailedMessage := DetailedLbl;
        ErrorInfo.PageNo := Page::"Customer Card";
        Error(ErrorInfo);
    end;
end;
```

______________________________________________________________________

## Testing Checklist

When implementing error handling:

- [ ] All errors use ErrorInfo pattern
- [ ] All text uses Labels (no hardcoded strings)
- [ ] Labels have Comment parameter for placeholders
- [ ] Title is short and descriptive
- [ ] Message is clear and user-friendly
- [ ] DetailedMessage provides troubleshooting steps
- [ ] RecordId set when applicable
- [ ] PageNo set for navigation
- [ ] Actions added when helpful
- [ ] Collectible = true for batch operations
- [ ] Test error dialog appearance
- [ ] Test navigation actions work
- [ ] Test custom actions work

______________________________________________________________________

## Related Documentation

- [AL Language Quick Reference](../../languages/AL_LANGUAGE_QUICK_REF.md)
- Code Quality Checklist (file not available in current repo structure)
- [Coding Standards](CODING_STANDARDS.md)
- [Localization Guide](LOCALIZATION_AL.md)
- [Testing Guide](../../domains/TESTING_GUIDE.md)
