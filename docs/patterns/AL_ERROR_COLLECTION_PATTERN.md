# AL Error Collection Pattern (BC27+)

## Overview

**Applies To**: Business Central 27.0+, AL Language\
**Pattern Type**: Error Handling & Validation\
**Microsoft Docs**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-error-collection

This document explains the BC27+ Error Collection pattern, when to use it, and critically, when NOT to use it.

______________________________________________________________________

## Table of Contents

1. [Two Different Concepts](#two-different-concepts)
1. [ErrorInfo.Collectible Flag](#errorinfocollectible-flag)
1. [ErrorBehavior Attribute](#errorbehavior-attribute)
1. [When to Use Error Collection](#when-to-use-error-collection)
1. [When NOT to Use Error Collection](#when-not-to-use-error-collection)
1. [Decision Matrix](#decision-matrix)
1. [Complete Examples](#complete-examples)
1. [Common Mistakes](#common-mistakes)

______________________________________________________________________

## Two Different Concepts

**CRITICAL**: Error Collection involves TWO separate things:

### 1. ErrorInfo.Collectible (Metadata Flag)

```al
ErrorInfo.Collectible := true;  // Just a flag
Error(ErrorInfo);  // Still stops execution!
```

**What it means**: "This error is well-structured and COULD be collected IF collection is enabled"

**Effect**:

- ✅ Better error dialogs
- ✅ Navigation actions work
- ✅ Error logging/telemetry
- ❌ Does NOT enable error collection by itself

### 2. [ErrorBehavior] Attribute (Actual Collection)

```al
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ValidateDocument()
begin
    Error(ErrorInfo1);  // Doesn't stop (collected)
    Error(ErrorInfo2);  // Doesn't stop (collected)
    
    if HasCollectedErrors() then
        Error('');  // Show all collected errors
end;
```

**What it means**: "Errors in this procedure are collected, not thrown immediately"

**Effect**:

- ✅ Multiple errors collected
- ✅ Execution continues after Error()
- ✅ User sees all errors at once

______________________________________________________________________

## ErrorInfo.Collectible Flag

### Purpose

Metadata flag indicating error is well-structured and suitable for collection.

### Usage (Standard Pattern)

```al
procedure ValidateRecord()
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Validation Failed';
    MessageLbl: Label 'Quantity must be positive';
begin
    if Quantity <= 0 then begin
        ErrorInfo.Title := TitleLbl;
        ErrorInfo.Message := MessageLbl;
        ErrorInfo.Collectible := true;  // Metadata flag
        ErrorInfo.RecordId := Rec.RecordId;
        ErrorInfo.PageNo := Page::"My Page";
        Error(ErrorInfo);  // Stops execution immediately
    end;
end;
```

### Benefits

- ✅ Better error dialog formatting
- ✅ Navigation actions work (AddAction, AddNavigationAction)
- ✅ Error telemetry includes structured data
- ✅ Future-proof (ready for error collection if needed)
- ✅ No downside (always set to true on ErrorInfo)

### Best Practice

**Always set `Collectible := true` on ErrorInfo objects**, even if not using error collection. It's just good metadata.

______________________________________________________________________

## ErrorBehavior Attribute

### Syntax

```al
[ErrorBehavior(ErrorBehavior::Collect)]
procedure MyProcedure()
begin
    // Errors collected here
end;
```

### How It Works

1. **Errors are collected** instead of thrown
1. **Execution continues** after Error() call
1. **Check at end** with HasCollectedErrors()
1. **Show all errors** with Error('')

### Complete Pattern

```al
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ValidateDocument()
var
    ErrorInfo: ErrorInfo;
    MissingPostingDateTitleLbl: Label 'Missing Posting Date';
    PostingDateBlankErr: Label 'Posting Date cannot be blank';
    MissingCustomerTitleLbl: Label 'Missing Customer';
    CustomerNoBlankErr: Label 'Customer No. cannot be blank';
    ValidationPassedMsg: Label 'Validation passed!';
begin
    // Multiple validations
    if Header."Posting Date" = 0D then begin
        ErrorInfo.Collectible := true;
        ErrorInfo.Title := MissingPostingDateTitleLbl;
        ErrorInfo.Message := PostingDateBlankErr;
        Error(ErrorInfo);  // Collected, doesn't stop
    end;
    
    if Header."Customer No." = '' then begin
        ErrorInfo.Collectible := true;
        ErrorInfo.Title := MissingCustomerTitleLbl;
        ErrorInfo.Message := CustomerNoBlankErr;
        Error(ErrorInfo);  // Collected, doesn't stop
    end;
    
    // Check for collected errors
    if HasCollectedErrors() then
        Error('');  // Show all errors in list page
    
    Message(ValidationPassedMsg);  // Only reached if no errors
end;
```

### User Experience

**Without Error Collection** (traditional):

1. User runs validation
1. Error: "Missing Posting Date"
1. User fixes it, re-runs
1. Error: "Missing Customer"
1. User fixes it, re-runs
1. Finally succeeds

**With Error Collection** (better UX):

1. User runs validation
1. Error page shows BOTH errors:
   - Missing Posting Date
   - Missing Customer
1. User fixes both at once
1. Re-runs once, succeeds

______________________________________________________________________

## When to Use Error Collection

### ✅ Use Cases

#### 1. Pre-Validation UIs

```al
// "Check Document" action
[ErrorBehavior(ErrorBehavior::Collect)]
procedure CheckDocumentBeforePost()
var
    ValidationPassedMsg: Label 'Document is valid and ready to post';
begin
    ValidateHeader();
    ValidateLines();
    ValidateDimensions();
    
    if HasCollectedErrors() then
        Error('');  // Show all issues
    else
        Message(ValidationPassedMsg);
end;
```

#### 2. Batch Validation

```al
// Validate 100 documents, show all errors
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ValidateDocumentBatch()
begin
    SalesHeader.FindSet();
    repeat
        ValidateSalesHeader(SalesHeader);
    until SalesHeader.Next() = 0;
    
    if HasCollectedErrors() then
        Error('');  // Show all errors from all documents
end;
```

#### 3. Configuration Validation

```al
// Setup page validation
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ValidateSetup()
var
    APIEndpointRequiredErr: Label 'API Endpoint is required';
    APIKeyRequiredErr: Label 'API Key is required';
    TimeoutPositiveErr: Label 'Timeout must be positive';
begin
    if "API Endpoint" = '' then
        Error(APIEndpointRequiredErr);
    
    if "API Key" = '' then
        Error(APIKeyRequiredErr);
    
    if "Timeout" <= 0 then
        Error(TimeoutPositiveErr);
    
    if HasCollectedErrors() then
        Error('');  // Show all setup issues
end;
```

#### 4. Import/Migration Validation

```al
// Import 1000 records, show all errors
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ValidateImportData()
begin
    TempImportBuffer.FindSet();
    repeat
        ValidateImportLine(TempImportBuffer);
    until TempImportBuffer.Next() = 0;
    
    if HasCollectedErrors() then
        Error('');  // Show all import validation errors
end;
```

### Common Pattern: UI vs Processing

```al
// UI validation - use error collection
[ErrorBehavior(ErrorBehavior::Collect)]
procedure CheckDocument()
begin
    ValidateAllFields();
    if HasCollectedErrors() then
        Error('');
end;

// Actual processing - NO error collection
procedure PostDocument()
var
    CannotPostErr: Label 'Cannot post';
begin
    // Transaction-based, stop on first error
    if NotValid then
        Error(CannotPostErr);
    
    // Post to database
end;
```

______________________________________________________________________

## When NOT to Use Error Collection

### ❌ Do NOT Use For

#### 1. Posting Routines (CRITICAL)

**Why**: Transactional integrity requires stopping on first error.

```al
// ❌ WRONG - Error collection in posting
[ErrorBehavior(ErrorBehavior::Collect)]
procedure PostDocument()
begin
    ValidateHeader();  // Might fail
    InsertPostedHeader();  // Database modified!
    ValidateLines();  // Fails later!
    // ❌ BAD: Database in inconsistent state
end;

// ✅ CORRECT - Stop on first error
procedure PostDocument()
begin
    ValidateHeader();  // Stops if fails
    InsertPostedHeader();  // Only reached if valid
    ValidateLines();  // Stops if fails
    InsertPostedLines();  // Only reached if valid
end;
```

**Database State Problem**:

- Error collection continues after errors
- Database changes made before later validation fails
- Transaction rollback may not undo everything
- Inconsistent state = data corruption risk

#### 2. Critical Operations

```al
// ❌ WRONG - Error collection in critical operation
[ErrorBehavior(ErrorBehavior::Collect)]
procedure DeleteCustomerWithOrders()
var
    CannotDeleteErr: Label 'Cannot delete customer with orders';
begin
    if HasOrders then
        Error(CannotDeleteErr);
    
    Customer.Delete();  // WOULD EXECUTE even after error!
end;

// ✅ CORRECT - Stop immediately
procedure DeleteCustomerWithOrders()
var
    CannotDeleteErr: Label 'Cannot delete customer with orders';
begin
    if HasOrders then
        Error(CannotDeleteErr);  // Stops here
    
    Customer.Delete();  // Never reached if error
end;
```

#### 3. Operations with Side Effects

```al
// ❌ WRONG - Error collection with external calls
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ProcessPayment()
var
    AmountMustBePositiveErr: Label 'Amount must be positive';
begin
    if Amount <= 0 then
        Error(AmountMustBePositiveErr);
    
    CallPaymentGateway();  // WOULD CALL even after error!
end;

// ✅ CORRECT - Stop before side effect
procedure ProcessPayment()
var
    AmountMustBePositiveErr: Label 'Amount must be positive';
begin
    if Amount <= 0 then
        Error(AmountMustBePositiveErr);  // Stops here
    
    CallPaymentGateway();  // Only called if valid
end;
```

#### 4. When Old Code Doesn't Use It

**Principle**: If tests PASSED with stop-on-first-error, don't change behavior.

```al
// Old code (tests passed)
procedure OldValidation()
var
    Error1Lbl: Label 'Error 1';
    Error2Lbl: Label 'Error 2';
begin
    if Condition1 then
        Error(Error1Lbl);  // Stops here
    
    if Condition2 then
        Error(Error2Lbl);
end;

// ❌ WRONG - Adding error collection changes behavior
[ErrorBehavior(ErrorBehavior::Collect)]
procedure NewValidation()
var
    Error1Lbl: Label 'Error 1';
    Error2Lbl: Label 'Error 2';
begin
    if Condition1 then
        Error('Error 1');  // Now continues!
    
    if Condition2 then
        Error('Error 2');  // Now both can fail!
    
    if HasCollectedErrors() then
        Error('');
end;

// ✅ CORRECT - Keep original behavior
procedure NewValidation()
begin
    if Condition1 then
        Error('Error 1');  // Still stops
    
    if Condition2 then
        Error('Error 2');
end;
```

______________________________________________________________________

## Decision Matrix

### Should I Use Error Collection?

| Scenario                   | Use Collection? | Reason                            |
| -------------------------- | --------------- | --------------------------------- |
| **Pre-validation UI**      | ✅ YES          | User wants all issues at once     |
| **Batch validation**       | ✅ YES          | Check many items, show all errors |
| **Setup validation**       | ✅ YES          | Configuration check before use    |
| **Import validation**      | ✅ YES          | Validate before importing         |
| **Posting routine**        | ❌ NO           | Transactional integrity required  |
| **Delete operation**       | ❌ NO           | Critical, must stop immediately   |
| **Payment processing**     | ❌ NO           | External side effects             |
| **Any database write**     | ❌ NO           | Stop before inconsistent state    |
| **API calls**              | ❌ NO           | Side effects can't be undone      |
| **Replacing working code** | ❌ NO           | Tests passed with old behavior    |

### Quick Decision Rule

**Ask yourself**: "If this error occurs, can execution safely continue?"

- **YES** (no side effects yet) → Consider error collection ✅
- **NO** (database/API changes made) → Do NOT use error collection ❌

______________________________________________________________________

## Complete Examples

### Example 1: Pre-Validation Action (GOOD Use)

```al
codeunit 50100 "Sales Document Validator"
{
    // User clicks "Check Document" button
    [ErrorBehavior(ErrorBehavior::Collect)]
    procedure CheckSalesDocumentBeforePost(var SalesHeader: Record "Sales Header")
    var
        SalesLine: Record "Sales Line";
        ErrorInfo: ErrorInfo;
        MissingPostingDateTitleLbl: Label 'Missing Posting Date';
        PostingDateBlankErr: Label 'Posting Date cannot be blank';
        MissingCustomerTitleLbl: Label 'Missing Customer';
        CustomerNoBlankErr: Label 'Customer No. cannot be blank';
        InvalidQuantityTitleLbl: Label 'Invalid Quantity';
        QuantityPositiveErr: Label 'Line %1: Quantity must be positive', Comment = '%1 = Line No.';
        InvalidPriceTitleLbl: Label 'Invalid Price';
        PriceNegativeErr: Label 'Line %1: Unit Price cannot be negative', Comment = '%1 = Line No.';
        ValidationPassedMsg: Label 'Document validation passed. Ready to post.';
    begin
        // Validate header
        if SalesHeader."Posting Date" = 0D then begin
            ErrorInfo.Collectible := true;
            ErrorInfo.Title := MissingPostingDateTitleLbl;
            ErrorInfo.Message := PostingDateBlankErr;
            ErrorInfo.RecordId := SalesHeader.RecordId;
            Error(ErrorInfo);  // Collected, continues
        end;
        
        if SalesHeader."Customer No." = '' then begin
            ErrorInfo.Collectible := true;
            ErrorInfo.Title := MissingCustomerTitleLbl;
            ErrorInfo.Message := CustomerNoBlankErr;
            ErrorInfo.RecordId := SalesHeader.RecordId;
            Error(ErrorInfo);  // Collected, continues
        end;
        
        // Validate lines
        SalesLine.SetRange("Document Type", SalesHeader."Document Type");
        SalesLine.SetRange("Document No.", SalesHeader."No.");
        if SalesLine.FindSet() then
            repeat
                if SalesLine.Quantity <= 0 then begin
                    ErrorInfo.Collectible := true;
                    ErrorInfo.Title := InvalidQuantityTitleLbl;
                    ErrorInfo.Message := StrSubstNo(QuantityPositiveErr, SalesLine."Line No.");
                    ErrorInfo.RecordId := SalesLine.RecordId;
                    Error(ErrorInfo);  // Collected, continues
                end;
                
                if SalesLine."Unit Price" < 0 then begin
                    ErrorInfo.Collectible := true;
                    ErrorInfo.Title := InvalidPriceTitleLbl;
                    ErrorInfo.Message := StrSubstNo(PriceNegativeErr, SalesLine."Line No.");
                    ErrorInfo.RecordId := SalesLine.RecordId;
                    Error(ErrorInfo);  // Collected, continues
                end;
            until SalesLine.Next() = 0;
        
        // Show all errors or success message
        if HasCollectedErrors() then
            Error('');  // Shows list of all errors
        else
            Message(ValidationPassedMsg);
    end;
}
```

**UX Flow**:

1. User clicks "Check Document"
1. ALL validation errors shown in list page
1. User fixes all issues
1. Re-runs check, gets success message
1. User posts document with confidence

### Example 2: Posting Routine (NEVER Use Collection)

```al
codeunit 50101 "Sales Document Poster"
{
    // NO [ErrorBehavior] attribute
    procedure PostSalesDocument(var SalesHeader: Record "Sales Header")
    var
        SalesLine: Record "Sales Line";
        ErrorInfo: ErrorInfo;
        MissingPostingDateTitleLbl: Label 'Missing Posting Date';
        CannotPostWithoutDateErr: Label 'Cannot post without Posting Date';
        InvalidQuantityTitleLbl: Label 'Invalid Quantity';
        ZeroQuantityErr: Label 'Cannot post line with zero quantity';
        PostedSuccessfullyMsg: Label 'Document posted successfully';
    begin
        // Validate BEFORE transaction
        if SalesHeader."Posting Date" = 0D then begin
            ErrorInfo.Collectible := true;  // Metadata only
            ErrorInfo.Title := MissingPostingDateTitleLbl;
            ErrorInfo.Message := CannotPostWithoutDateErr;
            Error(ErrorInfo);  // Stops immediately
        end;
        
        // Database operations (AL starts implicit transaction on first write)
        // Insert posted header
        InsertPostedSalesHeader(SalesHeader);
        
        // Insert posted lines
        SalesLine.SetRange("Document Type", SalesHeader."Document Type");
        SalesLine.SetRange("Document No.", SalesHeader."No.");
        if SalesLine.FindSet() then
            repeat
                if SalesLine.Quantity <= 0 then begin
                    ErrorInfo.Collectible := true;
                    ErrorInfo.Title := InvalidQuantityTitleLbl;
                    ErrorInfo.Message := ZeroQuantityErr;
                    Error(ErrorInfo);  // Stops immediately, AL rolls back transaction
                end;
                
                InsertPostedSalesLine(SalesLine);
            until SalesLine.Next() = 0;
        
        // Success
        Message(PostedSuccessfullyMsg);
    end;
}
```

**Why NO Error Collection**:

- ✅ Database modified (InsertPostedSalesHeader)
- ✅ Stopping on error allows AL to rollback transaction automatically
- ✅ Error collection would leave inconsistent state
- ✅ AL manages transaction boundaries implicitly

### Example 3: Hybrid Approach (Best Practice)

```al
codeunit 50102 "Sales Processor"
{
    // Pre-validation with error collection
    [ErrorBehavior(ErrorBehavior::Collect)]
    procedure ValidateSalesDocument(var SalesHeader: Record "Sales Header")
    begin
        ValidateHeader(SalesHeader);
        ValidateLines(SalesHeader);
        
        if HasCollectedErrors() then
            Error('');  // Show all validation errors
    end;
    
    // Actual posting WITHOUT error collection
    procedure PostSalesDocument(var SalesHeader: Record "Sales Header")
    var
        CannotPostErr: Label 'Cannot post without Posting Date';
        PostedSuccessfullyMsg: Label 'Posted successfully';
    begin
        // Validation first (stop on error)
        if SalesHeader."Posting Date" = 0D then
            Error(CannotPostErr);
        
        // Database operations (AL manages transactions implicitly)
        InsertPostedRecords(SalesHeader);
        
        Message(PostedSuccessfullyMsg);
    end;
}
```

**Usage**:

```al
// Page action
trigger OnAction()
var
    CheckDocumentQst: Label 'Check document before posting?';
    PostDocumentQst: Label 'Post document now?';
begin
    // Step 1: Validate with error collection
    if Confirm(CheckDocumentQst, true) then
        SalesProcessor.ValidateSalesDocument(Rec);
    
    // Step 2: Post without error collection
    if Confirm(PostDocumentQst, false) then
        SalesProcessor.PostSalesDocument(Rec);
end;
```

______________________________________________________________________

## Common Mistakes

### Mistake 1: Setting Collectible Without ErrorBehavior

```al
// ❌ MISCONCEPTION: Collectible enables error collection
procedure MyProcedure()
var
    ErrorInfo: ErrorInfo;
    NeverRunsMsg: Label 'This never runs';
begin
    ErrorInfo.Collectible := true;
    Error(ErrorInfo);  // Still stops execution!
    
    Message(NeverRunsMsg);  // Never reached
end;
```

**Reality**: `Collectible` is just metadata. You need `[ErrorBehavior]` attribute to collect.

### Mistake 2: Using Error Collection in Posting

```al
// ❌ WRONG - Database corruption risk
[ErrorBehavior(ErrorBehavior::Collect)]
procedure PostDocument()
begin
    InsertRecord1();  // Database modified
    
    if SomeCondition then
        Error('Validation failed');  // Collected, continues!
    
    InsertRecord2();  // STILL EXECUTES after error!
    // Result: Inconsistent database state
end;
```

**Fix**: Remove `[ErrorBehavior]` attribute. Errors must stop posting immediately.

### Mistake 3: Forgetting HasCollectedErrors Check

```al
// ❌ WRONG - Errors collected but never shown
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ValidateDocument()
var
    Error1Lbl: Label 'Error 1';
    Error2Lbl: Label 'Error 2';
    DoneMsg: Label 'Done';
begin
    if Condition1 then
        Error(Error1Lbl);
    
    if Condition2 then
        Error(Error2Lbl);
    
    // Missing: if HasCollectedErrors() then Error('');
    
    Message(DoneMsg);  // Shows even if errors collected!
end;
```

**Fix**: Always check `HasCollectedErrors()` and call `Error('')` to show them.

### Mistake 4: Mixing Patterns

```al
// ❌ WRONG - Some errors collected, some not
[ErrorBehavior(ErrorBehavior::Collect)]
procedure ValidateDocument()
begin
    ErrorInfo.Collectible := true;
    Error(ErrorInfo);  // Collected
    
    Error('Plain error');  // Also collected
    
    if SomeCondition then
        exit;  // ❌ BAD: Exits without showing errors!
end;
```

**Fix**: Always exit through `HasCollectedErrors()` check when using error collection.

______________________________________________________________________

## Microsoft Examples

### Standard BC Codeunits

**Codeunits that DON'T use error collection** (industry standard):

- Codeunit 80 "Sales-Post"
- Codeunit 90 "Purch.-Post"
- Codeunit 12 "Gen. Jnl.-Post Line"
- Codeunit 22 "Item Jnl.-Post Line"

**Why**: Posting requires transactional integrity, stop on first error.

**Codeunits that DO use error collection** (validation UIs):

- Import/migration codeunits
- Batch validation routines
- Configuration checkers

______________________________________________________________________

## Testing Error Collection

### Unit Test Pattern

```al
[Test]
procedure TestErrorCollection()
var
    MyCodeunit: Codeunit "My Validator";
    ErrorMessages: Record "Error Message" temporary;
begin
    // Arrange
    SetupInvalidData();
    
    // Act
    asserterror MyCodeunit.ValidateWithCollection();
    
    // Assert
    Assert.AreEqual(true, HasCollectedErrors(), 'Should have collected errors');
    
    // Verify multiple errors collected
    ErrorMessages.GetErrorMessages(ErrorMessages);
    Assert.AreEqual(3, ErrorMessages.Count, 'Should have 3 errors');
end;
```

______________________________________________________________________

## Summary Checklist

### Before Using Error Collection

- [ ] Is this a validation UI (not posting)?
- [ ] Do I want to show ALL errors at once?
- [ ] Are there NO side effects (database writes, API calls)?
- [ ] Will execution continue safely after errors?
- [ ] Is this NEW code (not replacing tested code)?

**If ALL checkboxes = YES** → Consider error collection ✅\
**If ANY checkbox = NO** → Do NOT use error collection ❌

### Implementation Checklist

When implementing error collection:

- [ ] Add `[ErrorBehavior(ErrorBehavior::Collect)]` attribute
- [ ] Set `ErrorInfo.Collectible := true` on all errors
- [ ] Call `Error(ErrorInfo)` for each validation
- [ ] Check `if HasCollectedErrors()` at end
- [ ] Call `Error('')` to show collected errors
- [ ] Test with multiple simultaneous errors
- [ ] Verify all errors shown in error page
- [ ] Document why error collection is used

______________________________________________________________________

## References

- **Microsoft Learn**: [Error Collection](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-error-collection)
- **Microsoft Learn**: [ErrorInfo Data Type](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/errorinfo/errorinfo-data-type)
- **Microsoft Learn**: [ErrorBehavior Attribute](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/attributes/devenv-errorbehavior-attribute)

______________________________________________________________________

## Conclusion

**Key Takeaways**:

1. **Two concepts**: `Collectible` flag (metadata) vs `[ErrorBehavior]` attribute (actual collection)
1. **Use for UIs**: Pre-validation, batch validation, setup checks
1. **NEVER for posting**: Transactional integrity requires stop-on-first-error
1. **Always set Collectible**: Even without error collection, it's good metadata
1. **Test behavior**: Verify old code behavior before changing error handling

**Golden Rule**:

> **"If errors occur after database/API changes have started, do NOT use error collection"**

______________________________________________________________________

**Document Version**: 1.0\
**Last Updated**: 2026-02-08\
**Applies To**: Business Central 27.0+, AL Language
