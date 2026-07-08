# Error Handling Patterns Guide

**Domain**: Error Handling & Exception Management\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides error handling patterns and best practices across different programming languages and frameworks.

**Target Audience**: GitHub Copilot AI agents implementing error handling logic

**Related Guides**:

- **AL Language**: See `AL_LANGUAGE_GUIDE.md` for BC 27 ErrorInfo pattern (mandatory)
- **Python**: See `PYTHON_GUIDE.md` for exception hierarchies
- **C#**: See `CSHARP_GUIDE.md` for custom exception patterns
- **Security**: See `SECURITY_GUIDE.md` for secure error messaging

**Key Documentation**:

- `docs/development/ERROR_HANDLING_GUIDE.md` - Complete BC 27 ErrorInfo pattern guide

______________________________________________________________________

## Error Handling Patterns

### AL Language Error Handling (Business Central 27+)

**⚠️ CRITICAL: Always use ErrorInfo with Labels for BC 27+ projects**

#### BC 27 ErrorInfo Pattern (REQUIRED)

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

#### ErrorInfo Properties (BC 27)

| Property          | Required    | Description                    | Example                                                                  |
| ----------------- | ----------- | ------------------------------ | ------------------------------------------------------------------------ |
| `Title`           | **Yes**     | Short error title (3-5 words)  | `TitleLbl: Label 'Document Already Exists';`                             |
| `Message`         | **Yes**     | Primary error message          | `MessageLbl: Label 'Cannot post document %1.', Comment = '%1 = Doc No';` |
| `DetailedMessage` | Recommended | Extended troubleshooting steps | `DetailedLbl: Label 'This error occurs when...';`                        |
| `RecordId`        | Recommended | Links to specific record       | `ErrorInfo.RecordId := Rec.RecordId;`                                    |
| `PageNo`          | Recommended | Page to open on click          | `ErrorInfo.PageNo := Page::"My Page";`                                   |
| `FieldNo`         | Optional    | Specific field causing error   | `ErrorInfo.FieldNo := Rec.FieldNo("Field Name");`                        |
| `Collectible`     | Optional    | Allow batch validation         | `ErrorInfo.Collectible := true;`                                         |

#### Localization Requirements

**⚠️ CRITICAL: Hardcoded text is NEVER acceptable in AL Language**

**This applies to ALL text, not just ErrorInfo. Labels are the UNIVERSAL pattern.**

**❌ WRONG - Hardcoded text (NEVER use this)**:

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

**✅ CORRECT - Labels (ALWAYS required)**:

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

**Locked Labels for Technical Text:**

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

**Label Guidelines**:

1. **Always declare Labels** - Never hardcode text
1. **Use descriptive names**: `TitleLbl`, `MessageLbl`, `Qst`, `Err`, `Msg`, `Txt`
1. **Add Comment parameter** - Explain placeholders (%1, %2, etc.) for translators
1. **Use Locked = true** - For technical text that should never be translated
1. **This is mandatory** - Not optional, not just best practice

#### Adding Actions

```al
// Navigation action (opens the record)
var
    ViewDocLbl: Label 'View Document';
begin
    ErrorInfo.AddNavigationAction(ViewDocLbl);
end;

// Custom action (calls codeunit procedure)
var
    CheckSettingsLbl: Label 'Check Settings';
begin
    ErrorInfo.AddAction(CheckSettingsLbl, Codeunit::"My Codeunit", 'OpenSettingsPage');
end;
```

#### Error Helper Pattern

**Best Practice**: Create reusable error helper procedures

```al
// Centralized error handling
local procedure RaiseQuantityExceededError(CurrentQty: Decimal; MaxQty: Decimal)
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
    ErrorInfo.RecordId := Rec.RecordId;
    ErrorInfo.FieldNo := Rec.FieldNo(Quantity);
    ErrorInfo.PageNo := Page::"Item Card";
    ErrorInfo.Collectible := true;
    ErrorInfo.AddAction(CheckInventoryLbl, Codeunit::"Item Availability", 'CheckAvailability');
    Error(ErrorInfo);
end;
```

#### Complete Documentation

See `docs/development/ERROR_HANDLING_GUIDE.md` for:

- Complete ErrorInfo pattern guide
- Standard error categories
- Label pattern examples
- Migration strategy from old Error() calls
- Testing checklist

### Generic Error Handling Principles (Other Languages)

1. **Fail Fast**: Validate inputs early, throw errors immediately
1. **Be Specific**: Use specific exception types, not generic ones
1. **Add Context**: Include relevant information in error messages
1. **Log Appropriately**: Log errors with stack traces and context
1. **User-Friendly Messages**: Show localized, non-technical messages to users
1. **Clean Up Resources**: Always clean up in finally blocks
1. **Don't Swallow Exceptions**: Either handle or propagate, never silently ignore

### Custom Exception Hierarchy

**Example for Python:**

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

**Example for C#:**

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

**Example for Java:**

```java
public class ApplicationException extends Exception {
    public ApplicationException(String message) {
        super(message);
    }
}
```

______________________________________________________________________
