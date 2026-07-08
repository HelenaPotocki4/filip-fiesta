# AL Language Business Central Patterns

**Purpose**: This document provides AL Language specific patterns and examples for Business Central development that complement the main copilot-instructions.md guidelines.

______________________________________________________________________

## Interface Implementation Patterns

### Pattern 1: Enum-Based Interface Selection

This pattern allows extensible, type-safe selection of different implementations:

```al
// Define the interface
interface "IDocument Processor"
{
    procedure Process(var Document: Record "Sales Header"): Boolean;
    procedure Validate(var Document: Record "Sales Header"): Text;
}

// Create implementations
codeunit 50100 "Simple Document Processor" implements "IDocument Processor"
{
    procedure Process(var Document: Record "Sales Header"): Boolean
    begin
        // Simple processing logic
        Document."Status" := Document."Status"::Processed;
        Document.Modify(true);
        exit(true);
    end;
    
    procedure Validate(var Document: Record "Sales Header"): Text
    begin
        if Document."Sell-to Customer No." = '' then
            exit('Customer is required');
        exit('');
    end;
}

// Advanced implementation with additional features
codeunit 50101 "Advanced Document Processor" implements "IDocument Processor"
{
    procedure Process(var Document: Record "Sales Header"): Boolean
    begin
        // Advanced processing logic with notifications
        Document."Status" := Document."Status"::Processed;
        Document."Processed Date" := Today;
        Document.Modify(true);
        
        // Send notification
        SendProcessingNotification(Document."No.");
        exit(true);
    end;
    
    procedure Validate(var Document: Record "Sales Header"): Text
    begin
        // Advanced validation with multiple checks
        if Document."Sell-to Customer No." = '' then
            exit('Customer is required');
        if Document."Posting Date" = 0D then
            exit('Posting date is required');
        if Document."Document Date" > Today then
            exit('Document date cannot be in the future');
        exit('');
    end;
    
    local procedure SendProcessingNotification(DocumentNo: Code[20])
    begin
        // Notification logic here
    end;
}

// Register implementations in enum
enum 50100 "Document Processor Type" implements "IDocument Processor"
{
    Extensible = true;
    
    value(0; Simple)
    {
        Implementation = "IDocument Processor" = "Simple Document Processor";
    }
    value(1; Advanced)
    {
        Implementation = "IDocument Processor" = "Advanced Document Processor";
    }
}

// Usage in business logic
codeunit 50102 "Document Management"
{
    procedure ProcessDocument(var Document: Record "Sales Header"; ProcessorType: Enum "Document Processor Type")
    var
        Processor: Interface "IDocument Processor";
        ValidationError: Text;
    begin
        Processor := ProcessorType;
        
        ValidationError := Processor.Validate(Document);
        if ValidationError <> '' then
            Error(ValidationError);
            
        if not Processor.Process(Document) then
            Error('Processing failed');
    end;
}
```

### Pattern 2: Factory Pattern with Interfaces

Use this when you need to create different objects based on configuration:

```al
interface "IReport Generator"
{
    procedure Generate(ReportData: JsonObject): Text;
    procedure GetFormat(): Text;
}

codeunit 50200 "PDF Report Generator" implements "IReport Generator"
{
    procedure Generate(ReportData: JsonObject): Text
    begin
        // PDF generation logic
        exit('PDF content...');
    end;
    
    procedure GetFormat(): Text
    begin
        exit('PDF');
    end;
}

codeunit 50201 "Excel Report Generator" implements "IReport Generator"
{
    procedure Generate(ReportData: JsonObject): Text
    begin
        // Excel generation logic
        exit('Excel content...');
    end;
    
    procedure GetFormat(): Text
    begin
        exit('EXCEL');
    end;
}

// Factory codeunit
codeunit 50202 "Report Generator Factory"
{
    procedure CreateGenerator(Format: Text): Interface "IReport Generator"
    var
        PDFGenerator: Codeunit "PDF Report Generator";
        ExcelGenerator: Codeunit "Excel Report Generator";
    begin
        case Format of
            'PDF': exit(PDFGenerator);
            'EXCEL': exit(ExcelGenerator);
            else Error('Unknown format: %1', Format);
        end;
    end;
}
```

______________________________________________________________________

## DataClassification Best Practices

### Our Project Standards

For this project, we use these DataClassification values:

1. **CustomerContent**: All transactional data (orders, invoices, shipments)
1. **EndUserIdentifiableInformation**: Customer names, emails, phone numbers
1. **CompanyConfidential**: Pricing information, cost data
1. **SystemMetadata**: System-generated timestamps, record IDs

Example:

```al
table 50300 "Customer Transaction"
{
    fields
    {
        field(1; "Transaction ID"; Integer)
        {
            DataClassification = SystemMetadata;
            AutoIncrement = true;
        }
        field(2; "Customer No."; Code[20])
        {
            DataClassification = CustomerContent;
            TableRelation = Customer;
        }
        field(3; "Customer Email"; Text[80])
        {
            DataClassification = EndUserIdentifiableInformation;
        }
        field(10; "Unit Price"; Decimal)
        {
            DataClassification = CompanyConfidential;
        }
        field(11; "Quantity"; Decimal)
        {
            DataClassification = CustomerContent;
        }
    }
}
```

______________________________________________________________________

## Performance Patterns

### SetLoadFields Pattern

Always use SetLoadFields when you only need specific fields:

```al
// ❌ BAD: Loads all fields (expensive)
procedure GetCustomerName(CustomerNo: Code[20]): Text[100]
var
    Customer: Record Customer;
begin
    if Customer.Get(CustomerNo) then
        exit(Customer.Name);
    exit('');
end;

// ✅ GOOD: Load only required field
procedure GetCustomerName(CustomerNo: Code[20]): Text[100]
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Name);
    if Customer.Get(CustomerNo) then
        exit(Customer.Name);
    exit('');
end;

// ✅ EVEN BETTER: Load multiple fields if needed
procedure GetCustomerInfo(CustomerNo: Code[20]; var Name: Text[100]; var Email: Text[80])
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Name, "E-Mail");
    if Customer.Get(CustomerNo) then begin
        Name := Customer.Name;
        Email := Customer."E-Mail";
    end;
end;
```

### Filtering Best Practices

```al
// ✅ Use filters for large datasets
procedure CountActiveOrders(CustomerNo: Code[20]): Integer
var
    SalesHeader: Record "Sales Header";
begin
    SalesHeader.SetRange("Document Type", SalesHeader."Document Type"::Order);
    SalesHeader.SetRange("Sell-to Customer No.", CustomerNo);
    SalesHeader.SetRange(Status, SalesHeader.Status::Open);
    exit(SalesHeader.Count);
end;

// ✅ Use SetLoadFields with filtering
procedure GetOpenOrderNumbers(CustomerNo: Code[20]): List of [Code[20]]
var
    SalesHeader: Record "Sales Header";
    OrderNumbers: List of [Code[20]];
begin
    SalesHeader.SetLoadFields("No.");
    SalesHeader.SetRange("Document Type", SalesHeader."Document Type"::Order);
    SalesHeader.SetRange("Sell-to Customer No.", CustomerNo);
    SalesHeader.SetRange(Status, SalesHeader.Status::Open);
    
    if SalesHeader.FindSet() then
        repeat
            OrderNumbers.Add(SalesHeader."No.");
        until SalesHeader.Next() = 0;
        
    exit(OrderNumbers);
end;
```

______________________________________________________________________

## Testing Patterns

### Interface Mocking Pattern

Use interfaces to make code testable:

```al
// Production implementation
codeunit 50400 "Real Email Sender" implements "IEmail Sender"
{
    procedure SendEmail(ToAddress: Text; Subject: Text; Body: Text): Boolean
    begin
        // Real email sending logic
        exit(true);
    end;
}

// Test mock implementation
codeunit 50401 "Mock Email Sender" implements "IEmail Sender"
{
    var
        EmailsSent: List of [Text];
    
    procedure SendEmail(ToAddress: Text; Subject: Text; Body: Text): Boolean
    begin
        // Just record that email was "sent"
        EmailsSent.Add(StrSubstNo('%1|%2|%3', ToAddress, Subject, Body));
        exit(true);
    end;
    
    procedure GetEmailsSent(): List of [Text]
    begin
        exit(EmailsSent);
    end;
}

// Test codeunit
codeunit 50402 "Order Process Tests"
{
    [Test]
    procedure TestOrderConfirmationEmail()
    var
        OrderProcessor: Codeunit "Order Processor";
        MockEmailSender: Codeunit "Mock Email Sender";
        EmailsSent: List of [Text];
    begin
        // Inject mock
        OrderProcessor.SetEmailSender(MockEmailSender);
        
        // Execute
        OrderProcessor.ProcessOrder('ORD-001');
        
        // Verify
        EmailsSent := MockEmailSender.GetEmailsSent();
        Assert.AreEqual(1, EmailsSent.Count, 'Should send 1 email');
    end;
}
```

______________________________________________________________________

## Error Handling Patterns

### Our Standard Approach

```al
// For user-facing errors: Use Error() with Label
procedure PostDocument(var Document: Record "Sales Header")
var
    ValidationErr: Label 'Cannot post document %1: %2';
    MissingCustomerErr: Label 'Customer number is required';
begin
    if Document."Sell-to Customer No." = '' then
        Error(ValidationErr, Document."No.", MissingCustomerErr);
        
    // Post logic
end;

// For try/catch scenarios: Use TryFunction
[TryFunction]
local procedure TryPostDocument(var Document: Record "Sales Header")
begin
    // Posting logic that might fail
    Document."Status" := Document."Status"::Posted;
    Document.Modify(true);
end;

// Caller handles the try
procedure SafePostDocument(var Document: Record "Sales Header"): Boolean
var
    ErrorText: Text;
begin
    if not TryPostDocument(Document) then begin
        ErrorText := GetLastErrorText();
        Message('Posting failed: %1', ErrorText);
        exit(false);
    end;
    exit(true);
end;
```

______________________________________________________________________

## When to Use Events (Legacy Pattern)

⚠️ **Use events only when necessary**. Prefer interfaces for new code.

Events are acceptable when:

1. **Subscribing to BC Base Application events** (you can't change base app)
1. **Fire-and-forget notifications** where you don't need return values
1. **Multiple independent extensions** need to hook the same point

Example (acceptable use):

```al
// Subscribing to base application event
codeunit 50500 "Customer Event Subscriber"
{
    [EventSubscriber(ObjectType::Table, Database::Customer, 'OnAfterInsertEvent', '', false, false)]
    local procedure OnAfterCustomerInsert(var Rec: Record Customer)
    begin
        // Custom logic after customer insert
        SendWelcomeEmail(Rec."No.");
    end;
}
```

______________________________________________________________________

## Common Pitfalls

### Pitfall 1: Forgetting DataClassification

❌ **Wrong**:

```al
field(1; "Customer Email"; Text[80]) { }
```

✅ **Correct**:

```al
field(1; "Customer Email"; Text[80])
{
    DataClassification = EndUserIdentifiableInformation;
}
```

### Pitfall 2: Not Using SetLoadFields

❌ **Wrong** (loads entire Customer record):

```al
if Customer.Get(CustomerNo) then
    CustomerName := Customer.Name;
```

✅ **Correct**:

```al
Customer.SetLoadFields(Name);
if Customer.Get(CustomerNo) then
    CustomerName := Customer.Name;
```

### Pitfall 3: Using Events for New Extensibility

❌ **Wrong** (events for new code):

```al
procedure Calculate()
begin
    OnBeforeCalculate();
    // logic
    OnAfterCalculate();
end;
```

✅ **Correct** (interfaces for new code):

```al
procedure Calculate(Calculator: Interface "ICalculator")
begin
    Calculator.Calculate();
end;
```

______________________________________________________________________

## Quick Reference

### Must-Use Patterns

1. ✅ Interfaces for extensibility (not events)
1. ✅ DataClassification on ALL fields
1. ✅ SetLoadFields for performance
1. ✅ Labels for user-facing text
1. ✅ TryFunction for error handling

### Avoid

1. ❌ Events for new code (use interfaces)
1. ❌ Magic strings (use enums)
1. ❌ Loading entire records when only need few fields
1. ❌ Hardcoded text (use Labels)
1. ❌ WITH statements (use NoImplicitWith)

______________________________________________________________________

**Last Updated**: January 23, 2026\
**Maintained By**: Development Team\
**Related**: See `.github/copilot-instructions.md` for comprehensive AL Language guidelines
