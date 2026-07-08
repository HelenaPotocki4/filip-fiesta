# AL Language Quick Reference

**Location**: `docs/languages/AL_LANGUAGE_QUICK_REF.md`\
**Referenced from**: `.github/copilot-instructions.md`\
**Purpose**: Condensed AL Language reference for quick lookup during Business Central development\
**Companion Guide**: [AL_LANGUAGE_GUIDE.md](AL_LANGUAGE_GUIDE.md) (Full comprehensive reference)\
**Last Updated**: February 5, 2026

______________________________________________________________________

**This guide is for Business Central / AL Language development only.**

If you're not working with AL Language, you can skip this document.

______________________________________________________________________

## AL Language Specific Guidelines

<!-- TODO: Skip this section if not developing for Business Central -->

**For Business Central / AL Language Development Only**

### AL Language Overview

AL Language is Microsoft's modern development language for Dynamics 365 Business Central. It's a strongly-typed, object-oriented language specifically designed for business applications.

**Key Resources:**

- **AL Guidelines**: https://alguidelines.dev/ - Community best practices
- **Official Docs**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/
- **AppSource Cop**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/analyzers/appsourcecop
- **Code Analyzers**: https://github.com/StefanMaron/ - Community analyzers

### app.json Structure

The `app.json` file is the manifest for AL extensions. It defines metadata, dependencies, and build configuration.

**Modern app.json Template:**

```json
{
  "id": "00000000-0000-0000-0000-000000000000",
  "name": "Your Extension Name",
  "publisher": "Your Company Name",
  "version": "1.0.0.0",
  "brief": "Short description for AppSource",
  "description": "Detailed description of your extension",
  "privacyStatement": "https://yourcompany.com/privacy",
  "EULA": "https://yourcompany.com/eula",
  "help": "https://yourcompany.com/help",
  "url": "https://yourcompany.com",
  "logo": "./logo.png",
  "dependencies": [
    {
      "id": "63ca2fa4-4f03-4f2b-a480-172fef340d3f",
      "name": "System Application",
      "publisher": "Microsoft",
      "version": "27.0.0.0"
    },
    {
      "id": "437dbf0e-84ff-417a-965d-ed2bb9650972",
      "name": "Base Application",
      "publisher": "Microsoft",
      "version": "27.0.0.0"
    }
  ],
  "screenshots": [],
  "platform": "27.0.0.0",
  "application": "27.0.0.0",
  "idRanges": [
    {
      "from": 50100,
      "to": 50149
    }
  ],
  "features": [
    "NoImplicitWith"
  ],
  "resourceExposurePolicy": {
    "allowDebugging": true,
    "allowDownloadingSource": false,
    "includeSourceInSymbolFile": false
  },
  "runtime": "11.0",
  "target": "Cloud"
}
```

**Key app.json Properties:**

1. **id** - Unique GUID for your extension (never change after publishing)
1. **version** - Semantic versioning (major.minor.patch.build)
1. **platform** / **application** - Minimum BC version compatibility
1. **idRanges** - Object ID ranges you can use (50100-99999 for custom extensions)
1. **runtime** - AL runtime version (use latest: 11.0+ for new projects)
1. **target** - Deployment target (`Cloud`, `OnPrem`, or `Extension`)
1. **features** - Compiler features (`NoImplicitWith` is recommended)
1. **resourceExposurePolicy** - Security settings for production

**Version Numbering:**

- **Major.Minor.Patch.Build** (e.g., `1.2.3.456`)
- Increment **Major** for breaking changes
- Increment **Minor** for new features
- Increment **Patch** for bug fixes
- **Build** is typically auto-incremented by CI/CD

### AL Code Analyzers

AL supports multiple code analyzers to enforce quality and compliance standards.

#### 0. Compiler Rules (AL prefix)

Core AL language compiler rules.

**Critical Rules:**

- **`AL0305`**: Object identifier length cannot exceed 30 characters
  - **ALWAYS check object name length before creating objects**
  - Count includes quotes: `"My Object Name"` = characters between quotes
  - Examples:
    - ✅ `"Retail Post Tests-RetBET"` = 25 chars (GOOD)
    - ❌ `"Retail Posting Validation Tests-RetBET"` = 41 chars (TOO LONG)
  - **Quick fix**: Abbreviate words (Tests → Test, Validation → Valid, Management → Mgt, etc.)
  - **Reference**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/diagnostics/diagnostic-al305

#### 1. CodeCop (CA prefix)

Enforces AL coding guidelines and best practices.

**Common Rules:**

- `CA0001`: Use record instance instead of `Rec` in procedure parameters
- `CA0003`: Functions must return a value
- `CA0011`: Local variable names should not collide with global names
- `CA0013`: Avoid using `WITH` statements (use `NoImplicitWith` feature)
- `CA0018`: Fields must have `DataClassification` property

#### 2. AppSourceCop (AS prefix)

Microsoft's analyzer for AppSource compliance (required for ISV extensions).

**Common Rules:**

- `AS0001`: Breaking changes detected (removed procedures, changed signatures)
- `AS0011`: Object IDs must be within assigned range
- `AS0015`: Translation files must include all text
- `AS0031`: Procedures must not be removed
- `AS0051`: Translations must be provided for all languages
- `AS0084`: Extension objects must have an affix

#### 3. UICop (AW prefix)

Enforces user interface design guidelines.

**Common Rules:**

- `AW0001`: Page should have a UsageCategory for searchability
- `AW0004`: Card pages should not have repeater controls
- `AW0005`: Actions should have a valid Image property
- `AW0006`: Pages should use promoted action groups
- `AW0011`: Tooltip property must be defined

#### 4. PerTenantExtensionCop (PTE prefix)

Validates per-tenant extension compatibility.

**Common Rules:**

- `PTE0001`: Object IDs must be within assigned range
- `PTE0002`: Fields must have `DataClassification` property
- `PTE0003`: Procedures must have `Access` specifiers

### AL Analyzer Configuration

Configure analyzers in `settings.json`:

```json
{
  "al.codeAnalyzers": [
    "${CodeCop}",
    "${UICop}",
    "${PerTenantExtensionCop}"
  ],
  "al.enableCodeAnalysis": true,
  "al.backgroundCodeAnalysis": "Project",
  "al.ruleSetPath": "./.vscode/ruleset.json",
  "al.enableCodeActions": true
}
```

**ruleset.json Example:**

```json
{
  "name": "My AL Rules",
  "description": "Custom rule set for AL development",
  "rules": [
    {
      "id": "CA0013",
      "action": "Error",
      "justification": "NoImplicitWith is required"
    },
    {
      "id": "CA0018",
      "action": "Warning",
      "justification": "DataClassification must be set"
    },
    {
      "id": "AW0001",
      "action": "Warning",
      "justification": "Pages should be searchable"
    }
  ]
}
```

### AL Development Best Practices

#### 1. DataClassification (GDPR Compliance)

**ALWAYS set DataClassification on all fields:**

```al
table 50100 "Customer Data"
{
    fields
    {
        field(1; "Customer No."; Code[20])
        {
            DataClassification = CustomerContent;  // ✅ REQUIRED
        }
        field(2; "Email"; Text[80])
        {
            DataClassification = EndUserIdentifiableInformation;  // ✅ Personal data
        }
        field(3; "Internal Notes"; Text[250])
        {
            DataClassification = CompanyConfidential;  // ✅ Internal only
        }
    }
}
```

**DataClassification Values:**

- `CustomerContent` - Customer-owned data (most common)
- `EndUserIdentifiableInformation` - Personal data (GDPR sensitive)
- `EndUserPseudonymousIdentifiers` - Pseudonymized personal data
- `AccountData` - Account information
- `OrganizationIdentifiableInformation` - Company data
- `CompanyConfidential` - Confidential company data
- `SystemMetadata` - System-generated metadata
- `ToBeClassified` - Temporary (must classify before release)

#### 2. Access Modifiers

**Use appropriate access modifiers to control API surface:**

```al
codeunit 50200 "Customer Management"
{
    // Public API - available to other extensions
    procedure RegisterCustomer(CustomerNo: Code[20]): Boolean
    begin
        exit(ValidateAndInsert(CustomerNo));
    end;
    
    // Internal helper - not accessible outside
    local procedure ValidateAndInsert(CustomerNo: Code[20]): Boolean
    var
        Customer: Record Customer;
    begin
        if CustomerNo = '' then
            exit(false);
        
        Customer.Init();
        Customer."No." := CustomerNo;
        Customer.Insert(true);
        exit(true);
    end;
}
```

**Note**: For extensibility, use **interfaces** (modern approach) instead of events/subscribers (legacy pattern). See section on Interfaces below.

#### 3. Interfaces and Extensibility (Modern Approach)

**⚠️ IMPORTANT: Interfaces are the modern AL approach. Events/subscribers are the legacy pattern.**

**Use Interfaces for extensibility (RECOMMENDED):**

Interfaces provide type-safe, compile-time checked extensibility. They are the preferred modern approach in AL Language.

```al
// NOTE: This is a conceptual example. Replace "Data Table" with your actual table name.
// You would define: table 50100 "Data Table" with appropriate fields including Status enum.

// Define interface
interface "IData Processor"
{
    procedure ProcessData(var DataRecord: Record "Data Table"): Boolean;
    procedure ValidateData(var DataRecord: Record "Data Table"): Boolean;
}

// Implement interface
codeunit 50201 "Standard Data Processor" implements "IData Processor"
{
    procedure ProcessData(var DataRecord: Record "Data Table"): Boolean
    begin
        // Implementation
        DataRecord.Status := DataRecord.Status::Processed;
        DataRecord.Modify(true);
        exit(true);
    end;
    
    procedure ValidateData(var DataRecord: Record "Data Table"): Boolean
    begin
        // Validation logic
        exit(DataRecord."Data Value" <> '');
    end;
}

// NOTE: Additional implementation example (you would create this codeunit)
codeunit 50103 "Advanced Data Processor" implements "IData Processor"
{
    procedure ProcessData(var DataRecord: Record "Data Table"): Boolean
    begin
        // Advanced processing logic
        DataRecord.Status := DataRecord.Status::Processed;
        DataRecord."Processed Date" := Today;
        DataRecord.Modify(true);
        exit(true);
    end;
    
    procedure ValidateData(var DataRecord: Record "Data Table"): Boolean
    begin
        // Advanced validation
        exit((DataRecord."Data Value" <> '') and (DataRecord."Priority" > 0));
    end;
}

// Use interface with enum for flexibility
enum 50100 "Data Processor Type" implements "IData Processor"
{
    Extensible = true;
    
    value(0; Standard)
    {
        Implementation = "IData Processor" = "Standard Data Processor";
    }
    value(1; Advanced)
    {
        Implementation = "IData Processor" = "Advanced Data Processor";
    }
}

// Consumer code - type-safe and extensible
codeunit 50104 "Data Management"
{
    procedure ProcessDataWithType(var DataRecord: Record "Data Table"; ProcessorType: Enum "Data Processor Type"): Boolean
    var
        Processor: Interface "IData Processor";
    begin
        Processor := ProcessorType;
        if Processor.ValidateData(DataRecord) then
            exit(Processor.ProcessData(DataRecord));
        exit(false);
    end;
}
```

**Why Interfaces are Better:**

- ✅ **Type-safe**: Compiler catches missing implementations
- ✅ **Discoverable**: Easy to find all implementations
- ✅ **Extensible**: New implementations via enum values
- ✅ **Testable**: Easy to mock for unit tests
- ✅ **Modern**: Recommended by Microsoft and community

#### 3a. Interface Composition Pattern (ADVANCED - RECOMMENDED)

**⚠️ CRITICAL: For complex workflows, use MULTIPLE SMALL INTERFACES instead of ONE BIG INTERFACE.**

**The Problem with Big Interfaces:**

```al
// ❌ BAD - Monolithic interface (6 methods)
interface "IDataProcessor" {
    ProcessData(...): Boolean;      // Partners must implement ALL 6
    ValidateData(...): Boolean;     // Even if they only want to customize one
    FinalizeData(...): Boolean;
    GetLastError(): Text;
    SetConfiguration(...);
    Reset();
}

// Partner wants ONLY custom validation but must implement ALL 6 methods!
```

**The Solution: Interface Segregation + Composition**

```al
// ✅ GOOD - Small focused interfaces
interface "IDataValidator" {
    Validate(Context): Boolean;  // ONE focused responsibility
}

interface "IDataProcessor" {
    Process(Context): Boolean;   // ONE focused responsibility
}

interface "IDataFinalizer" {
    Finalize(Context): Boolean;  // ONE focused responsibility
}

// Context holds shared state
codeunit "Data Context" {
    procedure GetRecord(): Record;
    procedure SetRecord(Record);
    procedure GetLastError(): Text;
    procedure SetLastError(Text);
    procedure GetConfiguration(): Text;
    // Easy to add more without breaking interfaces!
}

// 3 separate enums in setup (COMPOSABLE!)
table "Setup" {
    field(10; "Validator Type"; Enum "Validator Type")  // Standard / Custom / Partner A
    field(11; "Processor Type"; Enum "Processor Type")  // Standard / Batch / Partner B
    field(12; "Finalizer Type"; Enum "Finalizer Type")  // Standard / EDI / Partner C
}

// Usage: Compose from multiple implementations
procedure ProcessDataWithComposition(var DataRecord: Record)
var
    Context: Codeunit "Data Context";
    Validator: Interface "IDataValidator";
    Processor: Interface "IDataProcessor";
    Finalizer: Interface "IDataFinalizer";
    Setup: Record "Setup";
begin
    Setup.Get();
    Context.SetRecord(DataRecord);
    
    // Get implementations from setup (mix and match!)
    Validator := Setup."Validator Type";     // Could be Partner A's custom validator
    Processor := Setup."Processor Type";     // Could be standard processor
    Finalizer := Setup."Finalizer Type";     // Could be Partner B's EDI finalizer
    
    // Execute workflow
    if not Validator.Validate(Context) then
        Error(Context.GetLastError());
    
    if not Processor.Process(Context) then
        Error(Context.GetLastError());
    
    if not Finalizer.Finalize(Context) then
        Error(Context.GetLastError());
end;
```

**Real-World Example from BE-terna Retail:**

```al
// Retail Posting uses 3 composable interfaces
interface "IRetailValidator-RetBET" { Validate(Context); }
interface "IRetailPoster-RetBET" { Post(Context); }
interface "IRetailFinalizer-RetBET" { Finalize(Context); }

// Retail Setup has 3 configuration points
table "Retail Setup-RetBET" {
    field(90; "Validator Type"; Enum "Retail Validator Type-RetBET")
    field(91; "Poster Type"; Enum "Retail Poster Type-RetBET")
    field(92; "Finalizer Type"; Enum "Retail Finalizer Type-RetBET")
}

// Partner scenarios (composable!):
// Pharmacy Chain:  Custom Validator + Standard Poster + Standard Finalizer
// Grocery Store:   Standard Validator + Batch Poster + EDI Finalizer
// Fashion Retail:  Standard Validator + Standard Poster + Loyalty Finalizer
```

**Benefits of Interface Composition:**

- ✅ **Granular customization**: Override ONLY what you need
- ✅ **Partner-friendly**: Minimal implementation burden (1 method vs 6)
- ✅ **Composable**: Mix standard + custom implementations
- ✅ **Non-breaking changes**: Add context methods without breaking interfaces
- ✅ **Industry-specific**: Different partners customize different parts
- ✅ **Interface Segregation Principle** (SOLID)

**When to Use Composition Pattern:**

- Workflow has distinct phases (validate → process → finalize)
- Partners need granular control (override just validation, not everything)
- Multiple implementation variations exist (standard, batch, multi-currency, EDI, etc.)
- Future extensibility is important (add new phases without breaking existing)

**When NOT to Use:**

- Simple single-responsibility operations (use single interface)
- No distinct phases (use basic interface pattern)
- Only one implementation expected (don't over-engineer)

#### 3b. Events (Legacy Pattern - Use Only When Necessary)

**⚠️ Events are the older pattern. Use interfaces instead for new code.**

Events should only be used when:

- Integrating with older BC base application code that uses events
- Multiple independent extensions need to hook into the same point
- You need fire-and-forget notification pattern

```al
codeunit 50202 "Sales Order Management"
{
    procedure PostSalesOrder(var SalesHeader: Record "Sales Header")
    var
        SalesPost: Codeunit "Sales-Post";
    begin
        // ⚠️ Legacy pattern - consider using interfaces instead
        OnBeforePostSalesOrder(SalesHeader);
        
        // Core logic
        SalesPost.Run(SalesHeader);
        
        OnAfterPostSalesOrder(SalesHeader);
    end;
    
    [IntegrationEvent(false, false)]
    local procedure OnBeforePostSalesOrder(var SalesHeader: Record "Sales Header")
    begin
    end;
    
    [IntegrationEvent(false, false)]
    local procedure OnAfterPostSalesOrder(var SalesHeader: Record "Sales Header")
    begin
    end;
}

// Subscriber (in separate extension)
codeunit 50102 "Sales Order Subscriber"
{
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales Order Management", OnBeforePostSalesOrder, '', false, false)]
    local procedure OnBeforePostSalesOrder(var SalesHeader: Record "Sales Header")
    begin
        // Custom logic
    end;
}
```

**Limitations of Events:**

- ❌ Not type-safe - subscribers can break without compiler errors
- ❌ Hard to discover - must search codebase for subscribers
- ❌ Performance overhead - all subscribers execute even if not needed
- ❌ Difficult to test - subscribers execute globally
- ❌ Legacy pattern - Microsoft recommends interfaces for new code

**Migration Strategy:**

1. **New features**: Always use interfaces
1. **Existing events**: Leave as-is unless refactoring
1. **BC base app events**: Subscribe as needed (base app still uses events)

#### 4. Error Handling

**⚠️ CRITICAL: Use BC 27 ErrorInfo pattern with Labels for all error messages**

**WRONG - Old pattern (BC 18, not user-friendly, non-translatable)**:

```al
// ❌ WRONG - Hardcoded text, no context, not actionable
Error('Document %1 already exists', DocNo);

// ❌ WRONG - Even with Label, old Error() pattern lacks context
var
    ErrorMsg: Label 'Data record %1 not found';
begin
    Error(ErrorMsg, DataId);
end;
```

**CORRECT - Modern ErrorInfo pattern (BC 27+)**:

```al
procedure ProcessData(DataId: Integer): Boolean
var
    DataRecord: Record "Data Table";
begin
    // ✅ CORRECT - ErrorInfo with Labels
    if not DataRecord.Get(DataId) then
        RaiseDataRecordNotFoundError(DataId);
    
    // Process the record
    DataRecord.Validate("Status", DataRecord."Status"::Processed);
    DataRecord.Modify(true);
    
    exit(true);
end;

local procedure RaiseDataRecordNotFoundError(DataId: Integer)
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Data Record Not Found';
    MessageLbl: Label 'Data record %1 does not exist in the system.', Comment = '%1 = Data ID';
    DetailedLbl: Label 'The requested data record could not be found. To resolve: 1) Verify the ID is correct, 2) Check if the record was deleted, 3) Contact your administrator if the issue persists.';
    ViewDataLbl: Label 'View Data Records';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, DataId);
    ErrorInfo.DetailedMessage := DetailedLbl;
    ErrorInfo.PageNo := Page::"Data List";
    ErrorInfo.AddNavigationAction(ViewDataLbl);
    ErrorInfo.Collectible := true;
    Error(ErrorInfo);
end;

// Alternative: Return success/failure without error
procedure TryProcessData(DataId: Integer): Boolean
var
    DataRecord: Record "Data Table";
begin
    if not DataRecord.Get(DataId) then
        exit(false);
    
    DataRecord.Validate("Status", DataRecord."Status"::Processed);
    exit(DataRecord.Modify(true));
end;
```

**ErrorInfo Pattern Requirements**:

1. **Always use Labels** - Never hardcode text (localization requirement)
1. **Add Comment parameters** - Explain placeholders (%1, %2) for translators
1. **Create helper procedures** - Centralize error handling logic
1. **Provide context** - Include Title, Message, DetailedMessage
1. **Add actions** - Help users resolve issues (navigation, custom actions)
1. **Set Collectible** - Allow batch validation errors

**See**: `docs/development/ERROR_HANDLING_GUIDE.md` for complete pattern guide

#### 5. Method Chaining Pattern (MANDATORY for Clean Code)

**⚠️ CRITICAL: Always chain method calls instead of using intermediate variables.**

**The Problem - Unnecessary Variables:**

```al
// ❌ WRONG - Unnecessary intermediate variables clutter code
var
    RetailHeader: Record "Retail Header-RetBET";
    RetailLocation: Record "Retail Location-RetBET";
begin
    RetailHeader := Context.GetHeader();
    DoSomething(RetailHeader.RecordId);  // Only used once!
    
    RetailLocation := Context.GetLocation();
    SetLocationCode(RetailLocation."Code");  // Only used once!
end;
```

**The Solution - Method Chaining:**

```al
// ✅ CORRECT - Chain method calls directly
begin
    DoSomething(Context.GetHeader().RecordId);
    SetLocationCode(Context.GetLocation()."Code");
end;
```

**When to Use Chaining:**

✅ **Always chain when**:

- Accessing record properties: `Context.GetHeader()."Posting Date"`
- Calling record methods: `Context.GetHeader().RecordId`
- Using codeunit methods: `Context.GetGenJnlPostLine().RunWithCheck(Line)`
- Accessing enum values: `Context.GetDocType().AsInteger()`
- Value used once or twice in same procedure

❌ **Don't chain when**:

- Value used 3+ times (use variable for readability)
- Complex calculations with multiple steps
- Debugging specific values needed

**Complete Examples:**

```al
// ❌ WRONG - Unnecessary variables
procedure PostGLEntry(var Context: Codeunit "Posting Context")
var
    RetailHeader: Record "Retail Header-RetBET";
    PostingDate: Date;
    DocumentNo: Code[20];
    Amount: Decimal;
begin
    RetailHeader := Context.GetHeader();
    PostingDate := RetailHeader."Posting Date";
    DocumentNo := RetailHeader."No.";
    Amount := RetailHeader."Amount Including VAT";
    
    CreateGLEntry(PostingDate, DocumentNo, Amount);
end;

// ✅ CORRECT - Direct chaining
procedure PostGLEntry(var Context: Codeunit "Posting Context")
begin
    CreateGLEntry(
        Context.GetHeader()."Posting Date",
        Context.GetHeader()."No.",
        Context.GetHeader()."Amount Including VAT"
    );
end;

// ✅ ALSO CORRECT - Variable when used multiple times (3+)
procedure ValidateAndPost(var Context: Codeunit "Posting Context")
var
    RetailHeader: Record "Retail Header-RetBET";
begin
    RetailHeader := Context.GetHeader();  // Used 4 times below
    
    ValidateDate(RetailHeader."Posting Date");
    ValidateAmount(RetailHeader."Amount Including VAT");
    CheckStatus(RetailHeader.Status);
    PostDocument(RetailHeader."No.");
end;
```

**Benefits of Chaining:**

- ✅ **Shorter code** - Less boilerplate
- ✅ **Clearer intent** - Obvious what data flows where
- ✅ **Less memory** - No temporary variable allocation
- ✅ **Fewer bugs** - Can't accidentally use stale variable
- ✅ **Modern style** - Standard pattern in modern AL code

**Real-World Example (Week 3 PostToGL extraction):**

```al
// Before refactoring (3 unnecessary variables)
var
    RetailHeader: Record "Retail Header-RetBET";
    TotalLine: Record "Retail Line-RetBET";
    TotalLineLCY: Record "Retail Line-RetBET";
begin
    RetailHeader := Context.GetHeader();
    TotalLine := Context.GetTotalLine();
    TotalLineLCY := Context.GetTotalLineLCY();
    
    GenJnlLine.InitNewLine(
        RetailHeader."Posting Date",
        RetailHeader."Document Date",
        // ... 6 more RetailHeader properties
    );
end;

// After refactoring (clean chaining)
begin
    GenJnlLine.InitNewLine(
        Context.GetHeader()."Posting Date",
        Context.GetHeader()."Document Date",
        Context.GetHeader()."Posting Date",
        Context.GetHeader()."Posting Description",
        Context.GetHeader()."Shortcut Dimension 1 Code",
        Context.GetHeader()."Shortcut Dimension 2 Code",
        Context.GetHeader()."Dimension Set ID",
        Context.GetHeader()."Reason Code"
    );
end;
```

**Rule of Thumb:**

- 1-2 uses → Chain directly
- 3+ uses → Use variable

#### 6. Labels - Universal Pattern for ALL Text

**⚠️ CRITICAL: NEVER use hardcoded text. ALWAYS use Labels.**

**This is not optional. This is the ONLY acceptable pattern in AL Language.**

**Why Labels are mandatory:**

1. **Localization** - Enables translation to any language
1. **Code Quality** - Centralized text management
1. **Consistency** - Standard AL pattern across all BC code
1. **XLifF Integration** - Automatic translation file generation

**❌ WRONG - Hardcoded text (NEVER acceptable)**:

```al
// ❌ NEVER DO THIS - Hardcoded strings are a code quality violation
Error('Document not found');
Message('Processing completed');
if Confirm('Do you want to continue?') then
```

**✅ CORRECT - Labels (ALWAYS required)**:

```al
// ✅ ALWAYS use Labels for ALL user-facing text
var
    DocumentNotFoundErr: Label 'Document not found';
    ProcessingCompletedMsg: Label 'Processing completed';
    ContinueQst: Label 'Do you want to continue?';
begin
    Error(DocumentNotFoundErr);
    Message(ProcessingCompletedMsg);
    if Confirm(ContinueQst, false) then
end;
```

**Label with Parameters:**

```al
var
    DocumentNotFoundErr: Label 'Document %1 was not found.', Comment = '%1 = Document Number';
    SuccessMsg: Label 'Customer %1 processed successfully.', Comment = '%1 = Customer Number';
begin
    Error(DocumentNotFoundErr, DocNo);
    Message(SuccessMsg, CustomerNo);
end;
```

**Locked Labels (Technical Text):**

```al
// Use Locked = true for text that should NEVER be translated
var
    APIEndpointTxt: Label 'https://api.example.com/v1', Locked = true;
    JSONPropertyTxt: Label 'customer_id', Locked = true;
    TechnicalErrorTxt: Label 'ERR_INVALID_JSON', Locked = true;
begin
    // These remain in English for all languages
    CallAPI(APIEndpointTxt);
end;
```

**When to use Locked = true:**

- API URLs and endpoints
- JSON/XML property names
- Technical error codes
- File paths
- Database field names (when exposed)
- Code identifiers

**Complete Example:**

```al
page 50100 "Customer Card"
{
    Caption = 'Customer Card';  // Auto-translatable (Caption property uses Labels internally)
    
    actions
    {
        area(Processing)
        {
            action(ProcessCustomer)
            {
                Caption = 'Process Customer';  // Auto-translatable
                ToolTip = 'Process the selected customer';
                
                trigger OnAction()
                var
                    ConfirmQst: Label 'Do you want to process customer %1?', Comment = '%1 = Customer Number';
                    SuccessMsg: Label 'Customer %1 processed successfully.', Comment = '%1 = Customer Number';
                    ErrorMsg: Label 'Failed to process customer %1.', Comment = '%1 = Customer Number';
                begin
                    if Confirm(ConfirmQst, false, Rec."No.") then begin
                        if ProcessCustomer(Rec) then
                            Message(SuccessMsg, Rec."No.")
                        else
                            Error(ErrorMsg, Rec."No.");
                    end;
                end;
            }
        }
    }
}
```

**Label Naming Conventions:**

- `Err` suffix: Error messages (e.g., `DocumentNotFoundErr`)
- `Msg` suffix: Information messages (e.g., `SuccessMsg`)
- `Qst` suffix: Questions/Confirmations (e.g., `DeleteQst`)
- `Lbl` suffix: General labels (e.g., `TitleLbl`)
- `Txt` suffix: Text constants, often locked (e.g., `APIEndpointTxt`)

**Validation Checklist:**

- [ ] No hardcoded strings in Error(), Message(), Confirm()
- [ ] No hardcoded strings in FieldError()
- [ ] All Labels have Comment parameter for placeholders
- [ ] Technical text uses Locked = true
- [ ] Labels follow naming conventions
- [ ] XLIFF files will be generated with all translatable Labels

#### 7. XML Documentation Comments (CRITICAL)

**⚠️ IMPORTANT: Follow Microsoft E-Document pattern for XML documentation**

**Microsoft's Documentation Philosophy:**

- XML comments = **API documentation** (what the code does, not how)
- Keep it simple, concise, and user-focused
- Avoid technical implementation details in XML comments
- No special characters (`<`, `>`, `<=`, `>=`) in descriptions

**Reference**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-xml-comments

**Supported XML Tags:**

- `<summary>` - Brief description of object/method
- `<param name="...">` - Parameter description
- `<returns>` - Return value description
- `<remarks>` - Additional context (use sparingly)
- `<example>` - Usage examples with `<code>` blocks

**✅ CORRECT - Microsoft E-Document Style (Simple, No Special Chars):**

```al
/// <summary>
/// Retrieves the temporary blob used for storing E-Document content.
/// </summary>
procedure GetTempBlob(): Codeunit "Temp Blob"
begin
    exit(this.GlobalTempBlob);
end;

/// <summary>
/// Logs an error message for the E-Document.
/// </summary>
/// <param name="EDocument">The E-Document record.</param>
/// <param name="RelatedRec">Related record that caused the error.</param>
/// <param name="FieldNo">Related field that caused the error.</param>
/// <param name="Message">Error message text.</param>
procedure LogErrorMessage(EDocument: Record "E-Document"; RelatedRec: Variant; FieldNo: Integer; Message: Text)
begin
    // Implementation
end;

/// <summary>
/// Schedules a job to be executed at the specified date and time by the Job Queue Service.
/// </summary>
/// <param name="DocumentRecId">Record ID of the document to process.</param>
/// <param name="StartingDateTime">Date and time when processing should execute.</param>
/// <remarks>
/// The job will be picked up by the Job Queue Service when the start time is reached.
/// </remarks>
procedure ScheduleJob(DocumentRecId: RecordId; StartingDateTime: DateTime)
begin
    // Implementation
end;
```

**❌ WRONG - Complex Technical Details with Special Characters:**

```al
/// <remarks>
/// **Technical Details:**
/// Job Queue Service checks every N seconds for ready jobs with:
/// - Status = Ready
/// - Earliest Start Date/Time <= Current Date/Time  // ← Triggers AL0640 warning!
/// When conditions met, executes OnRun trigger.
/// </remarks>
```

**Special Characters Handling:**

If you MUST use comparison operators in XML comments (not recommended):

- Use XML entities: `&lt;` for `<`, `&gt;` for `>`, `&lt;=` for `<=`, `&gt;=` for `>=`
- OR use pragma directives to suppress AL0640 warnings

**Option A - Microsoft Style (Recommended):**

```al
/// <summary>
/// Checks if the document is ready for processing.
/// </summary>
/// <returns>True if the document meets all processing criteria.</returns>
```

**Option B - With XML Entities (If Technical Details Needed):**

```al
/// <summary>
/// Validates quantity constraints.
/// </summary>
/// <remarks>
/// Returns true when quantity is greater than or equal to minimum required (&gt;= 1).
/// </remarks>
```

**Option C - With Pragma Directive (For Existing Complex Comments):**

```al
#pragma warning disable AL0640
/// <summary>
/// Complex technical documentation with formulas and comparisons.
/// </summary>
/// <remarks>
/// Validates: Quantity <= MaxQuantity AND Price >= MinPrice
/// </remarks>
#pragma warning restore AL0640
```

**Best Practices:**

1. **Keep summaries brief** - One or two sentences maximum
1. **Describe purpose, not implementation** - Focus on "what" not "how"
1. **Use active voice** - "Retrieves...", "Validates...", "Creates..."
1. **Avoid technical jargon** - Write for developers who will use the API
1. **No step-by-step workflows** - High-level description only
1. **Put detailed notes in regular comments** - Use `//` for implementation details

**Example - Before and After:**

```al
// ❌ BEFORE (Too detailed, has special chars)
/// <summary>
/// Main release trigger that creates invoice from blanket order with partial quantity processing.
/// </summary>
/// <remarks>
/// **Process:**
/// 1. Validate Qty. to Invoice <= Outstanding Quantity
/// 2. Check Cumulative Qty. Invoiced + New Qty <= Total Quantity
/// 3. Create new Invoice document (Type = Invoice)
/// 4. Copy lines with requested quantities
/// 5. Update blanket order tracking fields
/// 6. Blanket order remains Open status
/// </remarks>

// ✅ AFTER (Simple, user-focused)
/// <summary>
/// Creates an invoice from the blanket order with the specified quantities.
/// </summary>
/// <param name="BlanketOrder">The source blanket order record.</param>
/// <param name="QuantityToInvoice">The quantity to invoice for each line.</param>
/// <returns>The created invoice record.</returns>
/// <remarks>
/// The blanket order remains active after invoice creation.
/// Validates that requested quantities do not exceed outstanding amounts.
/// </remarks>
```

**When to Use Each Approach:**

- **New code**: Always use Microsoft style (simple, no special chars)
- **Existing code with AL0640**: Add pragma directives OR simplify comments
- **Public APIs**: Detailed documentation with XML entities if needed
- **Internal code**: Use regular `//` comments for technical details

**XML Comment Quality Checklist:**

- [ ] Summary is 1-2 sentences maximum
- [ ] No comparison operators (`<`, `>`, `<=`, `>=`) unless escaped
- [ ] No step-by-step implementation details
- [ ] All parameters documented with `<param>` tags
- [ ] Return value documented with `<returns>` if applicable
- [ ] Technical details moved to regular `//` comments
- [ ] Comments focus on API contract, not implementation

#### 8. Performance Optimization

**Use SetLoadFields for performance:**

```al
procedure GetCustomerName(CustomerNo: Code[20]): Text[100]
var
    Customer: Record Customer;
begin
    // ✅ CORRECT - Load only needed fields
    Customer.SetLoadFields(Name);
    if Customer.Get(CustomerNo) then
        exit(Customer.Name);
    
    exit('');
end;

procedure ProcessLargeDataset()
var
    SalesHeader: Record "Sales Header";
begin
    // ✅ CORRECT - Use filtering and load only needed fields
    SalesHeader.SetRange("Document Type", SalesHeader."Document Type"::Order);
    SalesHeader.SetRange(Status, SalesHeader.Status::Open);
    SalesHeader.SetLoadFields("No.", "Sell-to Customer No.", Amount);
    
    if SalesHeader.FindSet() then
        repeat
            // Process each record
        until SalesHeader.Next() = 0;
end;
```

### AL Project Structure

**Recommended directory structure:**

```
your-extension/
├── app.json                    # Extension manifest
├── .vscode/
│   ├── launch.json            # Debugging configuration
│   ├── settings.json          # AL compiler settings
│   └── ruleset.json           # Code analyzer rules
├── src/
│   ├── tables/                # Table objects
│   ├── tableextensions/       # Table extensions
│   ├── pages/                 # Page objects
│   ├── pageextensions/        # Page extensions
│   ├── codeunits/             # Business logic
│   ├── reports/               # Report objects
│   ├── queries/               # Query objects
│   ├── xmlports/              # XMLPort objects
│   ├── enums/                 # Enum definitions
│   └── interfaces/            # Interface definitions
├── test/
│   └── TestApp/               # Test codeunits
├── translations/              # XLifF translation files
│   ├── YourExt.de-DE.xlf
│   ├── YourExt.es-ES.xlf
│   └── YourExt.fr-FR.xlf
└── .alpackages/               # Symbol packages (gitignored)
```

### AL Testing

#### Test Codeunit Structure

**CRITICAL: Always use Microsoft Test Libraries for realistic test data and proper assertions.**

**Test App Dependencies (app.json)**:

```json
{
  "dependencies": [
    {
      "id": "dd0be2ea-f733-4d65-bb34-a28f4624fb14",
      "name": "Library Assert",
      "publisher": "Microsoft",
      "version": "27.0.0.0"
    },
    {
      "id": "5d86850b-0d76-4eca-bd7b-951ad998e997",
      "name": "Tests-TestLibraries",
      "publisher": "Microsoft",
      "version": "27.0.0.0"
    },
    {
      "id": "d852d5d2-a39d-4179-baeb-f99a19e32510",
      "name": "Application Test Library",
      "publisher": "Microsoft",
      "version": "27.0.0.0"
    }
  ]
}
```

#### Standard Test Codeunit Pattern

**CRITICAL: Use "Mock If Missing" pattern - auto-create data when needed.**

```al
codeunit 90920 "Retail Feature Tests"
{
    Subtype = Test;
    
    var
        Assert: Codeunit "Library Assert";
        LibraryInventory: Codeunit "Library - Inventory";
        LibrarySales: Codeunit "Library - Sales";
        LibraryRandom: Codeunit "Library - Random";
        RetailTestDataMgt: Codeunit "Retail Test Data-RetBET";
        DefaultRetailLocationCode: Code[20];
        DefaultLocationCode: Code[10];
    
    [Test]
    procedure TestRetailLocationPriceCreation()
    var
        RetailLocationPrice: Record "Retail Location Prices-RetBET";
        ItemNo: Code[20];
        UnitPrice: Decimal;
    begin
        // [SCENARIO] Create location-specific price for an item
        // [GIVEN] Test environment initialized
        Initialize();
        ItemNo := RetailTestDataMgt.CreateTestItem('');
        UnitPrice := LibraryRandom.RandDecInRange(50, 500, 2);
        
        // [WHEN] Creating location price
        CreateLocationPrice(DefaultRetailLocationCode, ItemNo, UnitPrice);
        
        // [THEN] Price exists with correct values
        RetailLocationPrice.SetRange("Retail Location Code", DefaultRetailLocationCode);
        RetailLocationPrice.SetRange("No.", ItemNo);
        Assert.IsTrue(RetailLocationPrice.FindFirst(), 'Location price should exist');
        Assert.AreEqual(UnitPrice, RetailLocationPrice."Unit Price Incl. VAT", 'Price mismatch');
        
        Finalize();
    end;
    
    /// <summary>
    /// Initialize test environment - ensure clean state for each test.
    /// </summary>
    local procedure Initialize()
    begin
        // Clean up any existing test data before creating new
        RetailTestDataMgt.CleanupTestData();
        
        // Create fresh test data for this test run
        DefaultLocationCode := RetailTestDataMgt.CreateTestLocation('');
        DefaultRetailLocationCode := RetailTestDataMgt.CreateTestRetailLocation('');

    end;
    
    /// <summary>
    /// Helper: Create location price with auto-mocking pattern.
    /// </summary>
    local procedure CreateLocationPrice(LocationCode: Code[20]; ItemNo: Code[20]; UnitPrice: Decimal)
    var
        RetailLocationPrice: Record "Retail Location Prices-RetBET";
        Item: Record Item;
    begin
        // AUTO-CREATE ITEM IF MISSING (Mock If Missing pattern)
        if not Item.Get(ItemNo) then begin
            LibraryInventory.CreateItem(Item);
            if ItemNo <> '' then
                Item.Rename(ItemNo);
        end else
            Item.Get(ItemNo);
        
        RetailLocationPrice.Init();
        RetailLocationPrice."Retail Location Code" := LocationCode;
        RetailLocationPrice.Type := RetailLocationPrice.Type::Item;
        RetailLocationPrice."No." := Item."No.";
        RetailLocationPrice."Unit of Measure" := Item."Base Unit of Measure";
        RetailLocationPrice."Unit Price Incl. VAT" := UnitPrice;
        RetailLocationPrice.Insert(true);
    end;
    
    local procedure Finalize()
    begin
        Commit();
    end;
}
```

#### Test Data Management Pattern

**Create a dedicated test data management codeunit**:

```al
codeunit 90901 "Test Data Management"
{
    var
        LibraryRandom: Codeunit "Library - Random";
        LibraryInventory: Codeunit "Library - Inventory";
        LibrarySales: Codeunit "Library - Sales";
        LibraryERM: Codeunit "Library - ERM";
    
    /// <summary>
    /// Creates test item with realistic pricing.
    /// </summary>
    procedure CreateTestItem(): Code[20]
    var
        Item: Record Item;
    begin
        LibraryInventory.CreateItem(Item);
        Item.Validate("Unit Price", LibraryRandom.RandDecInRange(50, 500, 2));
        Item.Validate("Unit Cost", Item."Unit Price" / LibraryRandom.RandDecInRange(1.5, 2.5, 2));
        Item.Modify(true);
        exit(Item."No.");
    end;
    
    /// <summary>
    /// Creates test item with specific price.
    /// </summary>
    procedure CreateTestItemWithPrice(UnitPrice: Decimal; UnitCost: Decimal): Code[20]
    var
        Item: Record Item;
    begin
        LibraryInventory.CreateItem(Item);
        Item.Validate("Unit Price", UnitPrice);
        Item.Validate("Unit Cost", UnitCost);
        Item.Modify(true);
        exit(Item."No.");
    end;
    
    /// <summary>
    /// Creates test item with inventory at location.
    /// </summary>
    procedure CreateTestItemWithInventory(Quantity: Decimal; LocationCode: Code[10]): Code[20]
    var
        Item: Record Item;
        ItemJournalLine: Record "Item Journal Line";
        ItemJournalTemplate: Record "Item Journal Template";
        ItemJournalBatch: Record "Item Journal Batch";
    begin
        LibraryInventory.CreateItem(Item);
        
        // Post inventory adjustment
        LibraryInventory.SelectItemJournalTemplateName(ItemJournalTemplate, ItemJournalTemplate.Type::Item);
        LibraryInventory.SelectItemJournalBatchName(ItemJournalBatch, ItemJournalTemplate.Type::Item, ItemJournalTemplate.Name);
        LibraryInventory.CreateItemJournalLine(
            ItemJournalLine,
            ItemJournalTemplate.Name,
            ItemJournalBatch.Name,
            ItemJournalLine."Entry Type"::"Positive Adjmt.",
            Item."No.",
            Quantity);
        
        if LocationCode <> '' then
            ItemJournalLine.Validate("Location Code", LocationCode);
        ItemJournalLine.Modify(true);
        
        LibraryInventory.PostItemJournalLine(ItemJournalTemplate.Name, ItemJournalBatch.Name);
        
        exit(Item."No.");
    end;
    
    /// <summary>
    /// Creates test customer with realistic data.
    /// </summary>
    procedure CreateTestCustomer(): Code[20]
    var
        Customer: Record Customer;
    begin
        LibrarySales.CreateCustomer(Customer);
        Customer.Validate("Credit Limit (LCY)", LibraryRandom.RandDecInRange(5000, 50000, 2));
        Customer.Modify(true);
        exit(Customer."No.");
    end;
    
    /// <summary>
    /// Creates test customer with specific credit limit.
    /// </summary>
    procedure CreateTestCustomerWithCreditLimit(CreditLimit: Decimal): Code[20]
    var
        Customer: Record Customer;
    begin
        LibrarySales.CreateCustomer(Customer);
        Customer.Validate("Credit Limit (LCY)", CreditLimit);
        Customer.Modify(true);
        exit(Customer."No.");
    end;
    
    /// <summary>
    /// Random value generators for test data.
    /// </summary>
    procedure GetRandomQuantity(): Decimal
    begin
        exit(LibraryRandom.RandDecInRange(1, 100, 2));
    end;
    
    procedure GetRandomUnitPrice(): Decimal
    begin
        exit(LibraryRandom.RandDecInRange(10, 1000, 2));
    end;
    
    procedure GetRandomDiscountPct(): Decimal
    begin
        exit(LibraryRandom.RandDecInRange(0, 50, 2));
    end;
}
```

#### Microsoft Test Library Reference

**Common Libraries**:

| Library                 | Purpose       | Key Functions                                                          |
| ----------------------- | ------------- | ---------------------------------------------------------------------- |
| **Library Assert**      | Assertions    | `AreEqual()`, `IsTrue()`, `IsFalse()`, `ExpectedError()`               |
| **Library - Random**    | Random data   | `RandInt()`, `RandDec()`, `RandDecInRange()`, `RandText()`             |
| **Library - Inventory** | Items         | `CreateItem()`, `PostItemJournalLine()`, `CreateItemJournalLine()`     |
| **Library - Sales**     | Sales docs    | `CreateCustomer()`, `CreateSalesHeader()`, `CreateSalesLine()`         |
| **Library - Purchase**  | Purchase docs | `CreateVendor()`, `CreatePurchHeader()`, `CreatePurchLine()`           |
| **Library - ERM**       | Finance       | `CreateGLAccount()`, `PostGeneralJnlLine()`, `CreateGenJournalBatch()` |

**Example Usage**:

```al
// Random values
Quantity := LibraryRandom.RandDecInRange(1, 100, 2);  // 1.00 to 100.00
Price := LibraryRandom.RandDecInRange(10, 1000, 2);   // 10.00 to 1000.00
CustomerNo := LibraryRandom.RandText(10);              // Random 10-char text

// Create item with all defaults
LibraryInventory.CreateItem(Item);

// Create customer with posting groups
LibrarySales.CreateCustomer(Customer);

// Create sales header
LibrarySales.CreateSalesHeader(SalesHeader, SalesHeader."Document Type"::Invoice, CustomerNo);

// Create sales line
LibrarySales.CreateSalesLine(SalesLine, SalesHeader, SalesLine.Type::Item, ItemNo, Quantity);
```

#### Test Best Practices

**DO**:

- ✅ Use `[SCENARIO]`, `[GIVEN]`, `[WHEN]`, `[THEN]` comments
- ✅ Use Microsoft test libraries for data creation
- ✅ Randomize test data with LibraryRandom
- ✅ Call `Initialize()` at start of each test
- ✅ Call `Finalize()` at end of each test
- ✅ Use descriptive test names (`TestCustomerCreationWithDefaults`)
- ✅ Test one thing per test method
- ✅ Use `Assert` codeunit for all assertions

**DON'T**:

- ❌ Hardcode test values (100.00, 'CUSTOMER1')
- ❌ Manually create records without validation
- ❌ Skip Initialize/Finalize
- ❌ Test multiple scenarios in one test
- ❌ Use `Error()` for assertions (use Assert codeunit)
- ❌ Share state between tests

#### Handler Functions

**For dialogs and confirmations**:

```al
[Test]
[HandlerFunctions('ConfirmHandler')]
procedure TestWithConfirmation()
begin
    // Test code that triggers confirmation
end;

[ConfirmHandler]
procedure ConfirmHandler(Question: Text; var Reply: Boolean)
begin
    Reply := true;  // Auto-confirm
end;

[MessageHandler]
procedure MessageHandler(Message: Text)
begin
    // Handle message dialogs
end;

[PageHandler]
procedure PageHandler(var Page: TestPage "Customer Card")
begin
    // Handle page interactions
end;
```

#### Running Tests

**Via AL Test Runner**:

1. Open test codeunit in VS Code
1. Click "Run Tests" code lens
1. View results in Test Results pane

**Via Command Line**:

```powershell
# Run all tests in codeunit
Invoke-ALTestCodeunit -ServerInstance BC210 -CodeunitId 90920

# Run specific test
Invoke-ALTestMethod -ServerInstance BC210 -CodeunitId 90920 -MethodName TestCustomerCreation
```

**Test Output**:

```
✓ TestCustomerCreationWithDefaults (150ms)
✓ TestCustomerWithCreditLimit (120ms)
✓ TestCustomerDeletionWithConfirmation (180ms)

3 passed, 0 failed
```

### AL Deployment

**Build and deploy AL extensions:**

1. **Local Development:**

   ```powershell
   # DEVELOPMENT ONLY - SkipVerification bypasses security checks
   Publish-NAVApp -ServerInstance BC210 -Path "YourExtension.app" -SkipVerification

   # PRODUCTION - Always verify apps to ensure security and compatibility
   Publish-NAVApp -ServerInstance BC210 -Path "YourExtension.app"
   ```

1. **CI/CD Pipeline:**

   ```yaml
   # Example Azure DevOps pipeline
   # NOTE: ALOps tasks are third-party extensions. For production:
   # - Pin to specific immutable version (e.g., ALOpsAppCompiler@1.2.3)
   # - Use isolated build agents
   # - Apply least-privilege service connections
   # - Periodically review extension publisher and updates
   # - Vet updates before changing versions in production pipelines
   - task: ALOpsAppCompiler@1.2.3  # Use specific version, not @1
     inputs:
       usedocker: true
       targetproject: 'app.json'
       failed_on_warnings: true

   - task: ALOpsAppPublish@1.2.3  # Use specific version, not @1
     inputs:
       usedocker: true
       artifact_path: '*.app'
   ```

1. **AppSource Submission:**

   - Validate with AppSourceCop analyzer
   - Include all required translations
   - Provide help documentation
   - Submit through Partner Center

### AL Debugging

**Configure launch.json for debugging:**

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Your BC Server",
      "type": "al",
      "request": "launch",
      "environmentType": "OnPrem",
      "server": "http://localhost",
      "serverInstance": "BC210",
      "authentication": "Windows",
      "startupObjectId": 22,
      "startupObjectType": "Page",
      "breakOnError": true,
      "breakOnRecordWrite": false,
      "enableSqlInformationDebugger": true,
      "enableLongRunningSqlStatements": true,
      "longRunningSqlStatementsThreshold": 500,
      "numberOfSqlStatements": 10
    }
  ]
}
```

______________________________________________________________________

## BC 27+ Quick Pattern Reference

**For complete details, see [AL_LANGUAGE_GUIDE.md](AL_LANGUAGE_GUIDE.md#bc-27-modern-al-patterns)**

### ErrorInfo Pattern (REQUIRED)

```al
// ✅ Use ErrorInfo with Labels (complete example)
// Note: All Labels must have Comment metadata for AL analyzers
procedure ShowValidationError(Value: Text; RecId: RecordId)
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Validation Error', Comment = 'Title for validation error message.';
    MessageLbl: Label 'Invalid value: %1', Comment = '%1 = The invalid value entered by user';
    DetailedLbl: Label 'Please check the value and try again.', Comment = 'Detailed guidance for resolving the error.';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, Value);
    ErrorInfo.DetailedMessage := DetailedLbl;
    ErrorInfo.RecordId := RecId;
    // Optional: ErrorInfo.PageNo := Page::"My Page";  // Replace "My Page" with actual page name
    ErrorInfo.Collectible := true;
    Error(ErrorInfo);
end;
```

### Performance: SetLoadFields

```al
// Load only needed fields
Customer.SetLoadFields(Name, "E-Mail");
Customer.Get(CustomerNo);

// Load only PK for existence check
Customer.SetBaseLoadFields();
if Customer.Get(CustomerNo) then;
```

### Transaction: Codeunit.Run() Commits!

```al
// ⚠️ Codeunit.Run() ALWAYS commits
// Safe pattern: take control with SuppressCommit
procedure PostDocument(var Header: Record "Sales Header")
var
    PostingCodeunit: Codeunit "Sales-Post";
begin
    // 1) Finish any previous work before posting
    Commit();

    PostingCodeunit.SetSuppressCommit(true);
    if not PostingCodeunit.Run(Header) then
        Error(GetLastErrorText());

    // 2) Controlled final commit if everything succeeded
    Commit();
end;
```

### ReadIsolation for Better Performance

```al
// Read-only operations = no locks
[ReadIsolation(IsolationLevel::ReadUncommitted)]
procedure GetItemPrice(ItemNo: Code[20]): Decimal
var
    Item: Record Item;
begin
    Item.SetLoadFields("Unit Price");
    if Item.Get(ItemNo) then
        exit(Item."Unit Price");
    exit(0);
end;
```

______________________________________________________________________

## Mandatory Code Quality Checks (REQUIRED)
