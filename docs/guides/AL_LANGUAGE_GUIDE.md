# AL Language Development Guide

**Language**: AL (Application Language) for Microsoft Dynamics 365 Business Central\
**Version**: For BC 25+ (supports BC 20-27)\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides comprehensive AL Language development patterns, best practices, and guidelines for Microsoft Dynamics 365 Business Central extension development.

**📚 Related Guides**:

- **`AL_LANGUAGE_LEARNINGS.md`** (in docs/) - AL-specific patterns, analyzers, interfaces vs events, BC 27 modernization
- **`MICROSOFT_TEST_LIBRARIES_COMPLETE.md`** (in docs/) - Complete reference for all 43 test libraries
- **`TEST_FRAMEWORK_LEARNINGS.md`** (in docs/) - Universal testing patterns (language-agnostic)

**Target Audience**: GitHub Copilot AI agents working on Business Central AL Language projects

______________________________________________________________________

## AL Language Specific Guidelines

**For Business Central / AL Language Development Only**

**📚 COMPREHENSIVE AL GUIDES IN THIS DIRECTORY**:

- **`AL_LANGUAGE_LEARNINGS.md`** - AL-specific patterns, analyzers, interfaces vs events, BC 27 modernization
- **`MICROSOFT_TEST_LIBRARIES_COMPLETE.md`** - Complete reference for all 43 test libraries (LibrarySales, LibraryInventory, LibraryWarehouse, LibraryERM, etc.)
- **`TEST_FRAMEWORK_LEARNINGS.md`** - Universal testing patterns (language-agnostic)

### Quick Reference: AL Modern Patterns

**CRITICAL Modern vs Legacy Patterns**:

| Aspect              | ❌ Legacy (Avoid)  | ✅ Modern (Use)           |
| ------------------- | ------------------ | ------------------------- |
| **Extensibility**   | Events/Subscribers | **Interfaces**            |
| **WITH statements** | `WITH Record DO`   | **NoImplicitWith**        |
| **Error handling**  | `Error('text')`    | **ErrorInfo + Labels**    |
| **Text**            | Hardcoded strings  | **Labels with Comment**   |
| **Type checking**   | Runtime errors     | **Interface type safety** |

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

#### 0. Context Codeunit Pattern (BC 27+ / E-Document Core Pattern)

**Context codeunits** are state management objects passed between interface implementations. They encapsulate runtime data and provide clean interface signatures.

**Why Use Context Codeunits:**

- ✅ **Cleaner signatures** - 5-6 parameters → 1 context parameter
- ✅ **Extensibility** - Add state without breaking interfaces
- ✅ **Type safety** - No variants, strongly typed
- ✅ **Composability** - Nest contexts inside contexts
- ✅ **Self-documenting** - Context name explains purpose

**Microsoft E-Document Core Pattern (Reference Implementation):**

E-Document Core v28 uses 3 context codeunits: SendContext, ReceiveContext, ActionContext

```al
// Example: SendContext from E-Document Core
codeunit 6189 SendContext
{
    Access = Public;
    InherentEntitlements = X;
    InherentPermissions = X;

    /// <summary>
    /// Retrieves the temporary blob used for storing E-Document content.
    /// </summary>
    procedure GetTempBlob(): Codeunit "Temp Blob"
    begin
        exit(this.GlobalTempBlob);
    end;

    /// <summary>
    /// Sets the temporary blob with the E-Document content.
    /// </summary>
    procedure SetTempBlob(TempBlob: codeunit "Temp Blob")
    begin
        this.GlobalTempBlob := TempBlob;
    end;

    /// <summary>
    /// Get the Http Message State codeunit.
    /// </summary>
    procedure Http(): Codeunit "Http Message State"
    begin
        exit(this.HttpMessageState);
    end;

    /// <summary>
    /// Retrieves the Action Status object.
    /// </summary>
    procedure Status(): Codeunit "Integration Action Status"
    begin
        exit(this.IntegrationActionStatus);
    end;

    var
        HttpMessageState: Codeunit "Http Message State";
        IntegrationActionStatus: Codeunit "Integration Action Status";
        GlobalTempBlob: Codeunit "Temp Blob";
}
```

**BE-terna Retail Application:**

```al
// PostingContext for posting operations
codeunit 90190 "Posting Context-RetBET"
{
    Access = Public;
    
    procedure GetHeader(): Record "Retail Header-RetBET"
    begin
        exit(this.GlobalHeader);
    end;
    
    procedure SetHeader(Header: Record "Retail Header-RetBET")
    begin
        this.GlobalHeader := Header;
    end;
    
    procedure GetLines(): Record "Retail Line-RetBET"
    begin
        exit(this.GlobalLines);
    end;
    
    procedure ValidationResults(): Codeunit "Validation Results-RetBET"
    begin
        exit(this.GlobalValidationResults);
    end;
    
    procedure Status(): Enum "Posting Status-RetBET"
    begin
        exit(this.GlobalStatus);
    end;
    
    procedure SetStatus(Status: Enum "Posting Status-RetBET")
    begin
        this.GlobalStatus := Status;
    end;
    
    var
        GlobalHeader: Record "Retail Header-RetBET";
        GlobalLines: Record "Retail Line-RetBET";
        GlobalValidationResults: Codeunit "Validation Results-RetBET";
        GlobalStatus: Enum "Posting Status-RetBET";
}

// PricingContext for pricing calculations
codeunit 90191 "Pricing Context-RetBET"
{
    Access = Public;
    
    procedure GetItem(): Record Item
    begin
        exit(this.GlobalItem);
    end;
    
    procedure SetItem(Item: Record Item)
    begin
        this.GlobalItem := Item;
    end;
    
    procedure GetCustomer(): Record Customer
    begin
        exit(this.GlobalCustomer);
    end;
    
    procedure SetCustomer(Customer: Record Customer)
    begin
        this.GlobalCustomer := Customer;
    end;
    
    procedure GetQuantity(): Decimal
    begin
        exit(this.GlobalQuantity);
    end;
    
    procedure SetQuantity(Quantity: Decimal)
    begin
        this.GlobalQuantity := Quantity;
    end;
    
    procedure CalculationDate(): Date
    begin
        exit(this.GlobalCalculationDate);
    end;
    
    procedure SetCalculationDate(CalcDate: Date)
    begin
        this.GlobalCalculationDate := CalcDate;
    end;
    
    var
        GlobalItem: Record Item;
        GlobalCustomer: Record Customer;
        GlobalQuantity: Decimal;
        GlobalCalculationDate: Date;
}
```

**Interface Usage - Before and After:**

```al
// ❌ OLD - Many parameters (hard to extend, error-prone)
interface "IRetailValidator-RetBET"
{
    procedure ValidateBeforePost(var RetailHeader: Record "Retail Header-RetBET"; 
                                  var RetailLine: Record "Retail Line-RetBET"; 
                                  ValidationDate: Date; 
                                  CheckInventory: Boolean; 
                                  var ErrorMessages: List of [Text]): Boolean;
}

// ✅ NEW - Context parameter (clean, extensible)
interface "IRetailValidator-RetBET"
{
    procedure ValidateBeforePost(var Context: Codeunit "Posting Context-RetBET"): Boolean;
}

// Usage
procedure ValidateDocument()
var
    Context: Codeunit "Posting Context-RetBET";
    Validator: Interface "IRetailValidator-RetBET";
begin
    Context.SetHeader(RetailHeader);
    Context.SetStatus(PostingStatus::Validating);
    
    Validator := ValidatorType; // From enum
    if Validator.ValidateBeforePost(Context) then
        Message('Validation passed');
end;
```

**Context Codeunit Best Practices:**

**DO**:

- ✅ Keep them simple (getters/setters only, no business logic)
- ✅ Make them Public for extensibility
- ✅ Use descriptive names (PostingContext, PricingContext)
- ✅ Compose contexts (Context.ValidationResults() returns another context)
- ✅ Return strongly-typed values (codeunits, enums, records)
- ✅ Use InherentEntitlements/InherentPermissions = X

**DON'T**:

- ❌ Add business logic to context codeunits
- ❌ Make them too complex (>10 properties is a smell)
- ❌ Store persistent data (contexts are transient)
- ❌ Use variants (use typed properties)
- ❌ Mix concerns (separate PostingContext from PricingContext)

**When to Create Context Codeunits:**

1. Interface has >3 parameters
1. Parameters are logically related (header + lines, item + customer)
1. You anticipate adding more state in the future
1. Multiple interfaces share the same state

**Integration Action Status Pattern:**

Microsoft's pattern for status management within contexts:

```al
codeunit 90193 "Posting Action Status-RetBET"
{
    Access = Public;
    InherentEntitlements = X;
    InherentPermissions = X;

    /// <summary>
    /// Sets the status of the posting action.
    /// </summary>
    procedure SetStatus(Status: Enum "Posting Status-RetBET")
    begin
        this.GlobalStatus := Status;
    end;

    /// <summary>
    /// Retrieves the status of the posting action.
    /// </summary>
    procedure GetStatus(): Enum "Posting Status-RetBET"
    begin
        exit(this.GlobalStatus);
    end;

    /// <summary>
    /// Sets the error status. Used when actions result in error.
    /// </summary>
    procedure SetErrorStatus(ErrorStatus: Enum "Posting Status-RetBET")
    begin
        this.GlobalErrorStatus := ErrorStatus;
    end;

    /// <summary>
    /// Retrieves the error status.
    /// </summary>
    procedure GetErrorStatus(): Enum "Posting Status-RetBET"
    begin
        exit(this.GlobalErrorStatus);
    end;

    var
        GlobalStatus, GlobalErrorStatus : Enum "Posting Status-RetBET";
}
```

**Key insight**: Dual status (normal + error) for clear state management.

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

#### 3a. Interface Best Practices - E-Document Pattern

**⚠️ CRITICAL: Follow Microsoft E-Document Core pattern for interfaces**

**Reference**: Microsoft's E-Document Core app (28 small, focused interfaces)

##### **Small, Focused Interfaces (Interface Segregation Principle)**

```al
// ❌ BAD - One large interface with many responsibilities
interface "IRetailEngine-RetBET"
{
    procedure Post(var Header: Record "Retail Header-RetBET"): Boolean;
    procedure ValidateBeforePost(var Header: Record "Retail Header-RetBET"): Boolean;
    procedure CalculatePrice(var Line: Record "Retail Line-RetBET"): Decimal;
    procedure CalculateDiscount(var Line: Record "Retail Line-RetBET"): Decimal;
    // Too many responsibilities - violates Single Responsibility Principle!
}

// ✅ GOOD - Small, focused interfaces (E-Document style)
interface "IRetailDocumentPoster-RetBET"
{
    /// Posts retail document and creates posted records
    procedure Post(var RetailHeader: Record "Retail Header-RetBET"): Boolean;
}

interface "IRetailPostingValidator-RetBET"
{
    /// Validates document before posting
    procedure ValidateBeforePost(var RetailHeader: Record "Retail Header-RetBET"): Boolean;
}

interface "IRetailPriceCalculator-RetBET"
{
    /// Calculates unit price for retail line
    procedure CalculatePrice(var RetailLine: Record "Retail Line-RetBET"): Decimal;
}

interface "IRetailDiscountCalculator-RetBET"
{
    /// Calculates discount for retail line
    procedure CalculateDiscount(var RetailLine: Record "Retail Line-RetBET"): Decimal;
}
```

##### **Enum Implements Multiple Interfaces**

**E-Document pattern**: One enum can implement multiple related interfaces

```al
// Enum implements 3 related interfaces (E-Document pattern)
enum 90150 "Retail Service Integration-RetBET" implements 
    "IRetailDocumentPoster-RetBET", 
    "IRetailPostingValidator-RetBET", 
    "IRetailPaymentProcessor-RetBET"
{
    Extensible = true;
    Access = Public;
    
    // DefaultImplementation for fallback behavior
    DefaultImplementation = "IRetailPaymentProcessor-RetBET" = "Default Payment Processor-RetBET";
    
    value(0; Standard)
    {
        Caption = 'Standard Integration';
        // Each interface gets its own implementation
        Implementation = "IRetailDocumentPoster-RetBET" = "Standard Poster-RetBET",
                         "IRetailPostingValidator-RetBET" = "Standard Validator-RetBET",
                         "IRetailPaymentProcessor-RetBET" = "Standard Payment-RetBET";
    }
    
    value(1; Custom)
    {
        Caption = 'Custom Integration';
        Implementation = "IRetailDocumentPoster-RetBET" = "Custom Poster-RetBET",
                         "IRetailPostingValidator-RetBET" = "Custom Validator-RetBET",
                         "IRetailPaymentProcessor-RetBET" = "Custom Payment-RetBET";
    }
}
```

##### **Real-World E-Document Examples**

**Microsoft E-Document Core has 28 interfaces, including:**

1. **IDocumentSender** (1 method) - Sends E-Document to service
1. **IDocumentReceiver** (2 methods) - Receives documents from service
1. **IVendorProvider** (1 method) - Gets vendor from E-Document
1. **IItemProvider** (1 method) - Gets item from E-Document line
1. **IUnitOfMeasureProvider** (1 method) - Gets UOM from E-Document
1. **IPrepareDraft** (1 method) - Prepares draft document
1. **IConsentManager** (multiple methods) - Manages user consent

**Key Insight**: Most interfaces have **1-3 methods** focused on ONE responsibility.

##### **Interface Usage Pattern**

```al
// Using single interface
procedure PostDocument(var RetailHeader: Record "Retail Header-RetBET"; PosterType: Enum "Retail Document Poster-RetBET")
var
    Poster: Interface "IRetailDocumentPoster-RetBET";
begin
    Poster := PosterType;  // Enum assigns implementation
    if Poster.Post(RetailHeader) then
        Message('Document posted successfully');
end;

// Using multiple interfaces from same enum
procedure PostWithValidation(
    var RetailHeader: Record "Retail Header-RetBET"; 
    ServiceType: Enum "Retail Service Integration-RetBET")
var
    Validator: Interface "IRetailPostingValidator-RetBET";
    Poster: Interface "IRetailDocumentPoster-RetBET";
begin
    // Get different interfaces from same enum value
    Validator := ServiceType;
    Poster := ServiceType;
    
    if Validator.ValidateBeforePost(RetailHeader) then
        Poster.Post(RetailHeader);
end;
```

##### **Benefits of E-Document Pattern**

1. ✅ **Single Responsibility**: Each interface does ONE thing
1. ✅ **Easy to Implement**: Small interfaces = less code per implementation
1. ✅ **Easy to Test**: Mock single method, not entire engine
1. ✅ **Flexible Composition**: Enum can implement multiple interfaces
1. ✅ **Clear Contracts**: 1-3 methods = obvious purpose
1. ✅ **Partner Friendly**: Partners can implement just what they need

##### **When to Split Interfaces**

**Split if interface has methods for different responsibilities:**

```al
// ❌ BAD - Mixed responsibilities
interface "IRetailEngine-RetBET"
{
    procedure Post(...);           // Posting responsibility
    procedure ValidateBeforePost(...);  // Validation responsibility
    procedure CalculatePrice(...); // Pricing responsibility
}

// ✅ GOOD - Separate responsibilities
interface "IRetailDocumentPoster-RetBET" { procedure Post(...); }
interface "IRetailPostingValidator-RetBET" { procedure ValidateBeforePost(...); }
interface "IRetailPriceCalculator-RetBET" { procedure CalculatePrice(...); }
```

**Rule of thumb**: If you can describe the interface in 3-5 words, it's focused enough.

##### **Interface Naming Conventions**

- **Pattern**: `I{Domain}{Action}-{Affix}`
- **Examples**:
  - `IRetailDocumentPoster-RetBET` - Posts retail documents
  - `IRetailPriceCalculator-RetBET` - Calculates prices
  - `IRetailPaymentProcessor-RetBET` - Processes payments
  - `IRetailVendorProvider-RetBET` - Provides vendor information

##### **Advanced Interface Patterns (BC 25+ Wave 2)**

**⚠️ IMPORTANT: Interface Inheritance vs Extension Objects**

**AL has NO `interfaceextension` object!** Unlike tables and enums:

- ✅ `tableextension` - Extends existing tables (separate object)
- ✅ `enumextension` - Extends existing enums (separate object)
- ❌ ~~`interfaceextension`~~ - **DOES NOT EXIST**

**Instead, use `extends` keyword when declaring a NEW interface:**

```al
// ❌ WRONG - No such thing as interfaceextension
interfaceextension 50100 "My Extension" extends "IExisting Interface"
{
    // This syntax does NOT exist!
}

// ✅ CORRECT - Declare new interface that extends existing ones
interface "IMyCompositeInterface" extends "IExistingInterface1", "IExistingInterface2"
{
    procedure NewMethod();
}
```

**Key Difference:**

- **Table/Enum Extensions**: Add to EXISTING object (modify base app)
- **Interface Inheritance**: Create NEW interface that inherits from existing ones (composition)

______________________________________________________________________

**1. Runtime Type Checking (`is` operator)**

Test if an interface implementation also implements another interface:

```al
procedure ProcessDocument(Poster: Interface "IRetailDocumentPoster-RetBET")
var
    Validator: Interface "IRetailPostingValidator-RetBET";
begin
    // Check if same implementation also supports validation
    if Poster is "IRetailPostingValidator-RetBET" then begin
        Message('This poster also validates!');
        Validator := Poster as "IRetailPostingValidator-RetBET";
        Validator.ValidateBeforePost(RetailHeader);
    end;
    
    Poster.Post(RetailHeader);
end;
```

**2. Interface Casting (`as` operator)**

Cast interface to another interface type (throws error if not supported):

```al
procedure GetValidator(Poster: Interface "IRetailDocumentPoster-RetBET"): Interface "IRetailPostingValidator-RetBET"
begin
    // Cast to validator interface (error if not implemented)
    exit(Poster as "IRetailPostingValidator-RetBET");
end;

// Safe casting with IS check first
procedure TryGetValidator(Poster: Interface "IRetailDocumentPoster-RetBET"; var Validator: Interface "IRetailPostingValidator-RetBET"): Boolean
begin
    if Poster is "IRetailPostingValidator-RetBET" then begin
        Validator := Poster as "IRetailPostingValidator-RetBET";
        exit(true);
    end;
    exit(false);
end;
```

**3. Interface Inheritance (`extends` keyword - BC 25+ Wave 2)**

**Create NEW interfaces that inherit methods from existing interfaces:**

```al
// Base interfaces (small, focused)
interface "IRetailDocumentPoster-RetBET"
{
    procedure Post(var RetailHeader: Record "Retail Header-RetBET"): Boolean;
}

interface "IRetailPostingValidator-RetBET"
{
    procedure ValidateBeforePost(var RetailHeader: Record "Retail Header-RetBET"): Boolean;
}

// NEW composite interface that inherits from both base interfaces
interface "IRetailPostingEngine-RetBET" extends "IRetailDocumentPoster-RetBET", "IRetailPostingValidator-RetBET"
{
    // Inherits Post() and ValidateBeforePost() from base interfaces
    // Can add new methods specific to composite interface
    procedure GetPostingPreview(var RetailHeader: Record "Retail Header-RetBET"): Text;
}

// Implementation must implement ALL methods from ALL interfaces
codeunit 90200 "Standard Posting Engine-RetBET" implements "IRetailPostingEngine-RetBET"
{
    // From IRetailDocumentPoster-RetBET
    procedure Post(var RetailHeader: Record "Retail Header-RetBET"): Boolean
    begin
        // Implementation
    end;
    
    // From IRetailPostingValidator-RetBET
    procedure ValidateBeforePost(var RetailHeader: Record "Retail Header-RetBET"): Boolean
    begin
        // Implementation
    end;
    
    // From IRetailPostingEngine-RetBET (new method)
    procedure GetPostingPreview(var RetailHeader: Record "Retail Header-RetBET"): Text
    begin
        // Implementation
    end;
}
```

**How `extends` Works:**

```al
interface IComposite extends IBase1, IBase2
{
    procedure NewMethod();
}

// Implementor MUST implement:
// - All methods from IBase1
// - All methods from IBase2  
// - All methods from IComposite (NewMethod)
```

**Benefits of `extends`:**

- ✅ **Composition over duplication** - Combine existing interfaces without redefining methods
- ✅ **Cleaner code** - Don't manually list all inherited methods in new interface
- ✅ **Better maintainability** - Changes to base interfaces automatically propagate
- ✅ **Flexible contracts** - Build sophisticated interfaces from simple building blocks
- ✅ **Type safety** - Can use as any of the base interfaces OR composite interface

**When to use `extends`:**

- Creating **full-featured** interfaces from specialized ones (e.g., "Full Service" = Sender + Receiver + ResponseHandler)
- Building **composite contracts** that require multiple capabilities
- **Gradual enhancement** - Start with small interfaces, compose larger ones as needed
- **Flexibility** - Allow implementations to support just base interface OR full composite

**Usage Patterns:**

```al
// Pattern 1: Check if supports composite interface
procedure ProcessWithFullService(Poster: Interface "IRetailDocumentPoster-RetBET")
var
    FullService: Interface "IRetailPostingEngine-RetBET";
begin
    if Poster is "IRetailPostingEngine-RetBET" then begin
        // This implementation supports full service (validation + posting + preview)
        FullService := Poster as "IRetailPostingEngine-RetBET";
        Message(FullService.GetPostingPreview(RetailHeader));
    end;
    
    Poster.Post(RetailHeader);
end;

// Pattern 2: Accept base interface, use composite if available
procedure SmartPosting(Validator: Interface "IRetailPostingValidator-RetBET")
var
    Poster: Interface "IRetailDocumentPoster-RetBET";
begin
    if Validator is "IRetailPostingEngine-RetBET" then begin
        // Same object handles both validation and posting
        Poster := Validator as "IRetailDocumentPoster-RetBET";
        Validator.ValidateBeforePost(RetailHeader);
        Poster.Post(RetailHeader);
    end else begin
        // Only validation supported, use separate poster
        Validator.ValidateBeforePost(RetailHeader);
        // Call separate posting logic
    end;
end;
```

**Real-World E-Document Pattern:**

Microsoft E-Document Core COULD use `extends` (though it predates BC 25):

```al
// Hypothetical modern E-Document pattern with extends
interface "IDocumentSender"
{
    procedure Send(...);
}

interface "IDocumentResponseHandler"
{
    procedure GetResponse(...): Boolean;
}

// Composite interface for async document senders
interface "IAsyncDocumentSender" extends "IDocumentSender", "IDocumentResponseHandler"
{
    procedure GetSendStatus(): Text;
}

// Now ServiceIntegration enum can implement just IDocumentSender
// OR the full IAsyncDocumentSender (with response handling)
enum "Service Integration" implements "IDocumentSender", "IDocumentReceiver"
{
    value(0; "Simple Sync")
    {
        // Only implements IDocumentSender
        Implementation = "IDocumentSender" = "Simple Sender";
    }
    value(1; "Advanced Async")
    {
        // Implements IAsyncDocumentSender (which extends IDocumentSender + IDocumentResponseHandler)
        Implementation = "IDocumentSender" = "Async Sender"; // Async Sender implements IAsyncDocumentSender
    }
}
```

**Design Strategy:**

1. **Start with small interfaces** (1-3 methods each, Single Responsibility)
1. **Identify common combinations** (which interfaces are often used together?)
1. **Create composite interfaces** using `extends` for those combinations
1. **Let implementations choose** - Implement base interface OR composite interface

**This gives maximum flexibility:**

- ✅ Simple implementations can use base interfaces
- ✅ Advanced implementations can use composite interfaces
- ✅ Code can check which level of support exists (using `is` operator)
- ✅ No duplication of method signatures

______________________________________________________________________

**Quick Reference: AL Interface Features**

| Feature                       | Syntax                                 | Available         | Purpose                          |
| ----------------------------- | -------------------------------------- | ----------------- | -------------------------------- |
| **Interface Declaration**     | `interface IFoo { }`                   | All BC versions   | Define contract                  |
| **Interface Implementation**  | `codeunit X implements IFoo`           | All BC versions   | Implement contract               |
| **Enum Implements Interface** | `enum X implements IFoo, IBar`         | BC 20+            | Select implementation            |
| **Multiple Interfaces**       | `implements IFoo, IBar, IBaz`          | BC 20+            | One codeunit, multiple contracts |
| **Interface Inheritance**     | `interface IFooBar extends IFoo, IBar` | **BC 25+ Wave 2** | Compose interfaces               |
| **Type Testing**              | `if x is IFoo then`                    | **BC 25+ Wave 2** | Runtime type check               |
| **Type Casting**              | `y := x as IFoo`                       | **BC 25+ Wave 2** | Cast to interface                |

**⚠️ DOES NOT EXIST:**

- ❌ `interfaceextension` object (like tableextension, enumextension)
- ❌ Modifying existing interfaces from another extension

**Use `extends` to create NEW interfaces that inherit from existing ones.**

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
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales Order Management", 'OnBeforePostSalesOrder', '', false, false)]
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

**Interfaces vs Events - Decision Guide:**

| Use Case                           | Use Interfaces                             | Use Events                              |
| ---------------------------------- | ------------------------------------------ | --------------------------------------- |
| **Swappable Logic**                | ✅ YES - Price calculation, posting engine | ❌ NO - Use interfaces                  |
| **Single Implementation Selected** | ✅ YES - Customer chooses which engine     | ❌ NO - Use interfaces                  |
| **Return Values Needed**           | ✅ YES - Calculation results               | ❌ NO - Events are void                 |
| **Multiple Observers**             | ❌ NO - Use events                         | ✅ YES - Logging, notifications         |
| **Side Effects Only**              | ❌ NO - Use events                         | ✅ YES - Audit, telemetry               |
| **BC Base App Integration**        | ❌ NO - Use events                         | ✅ YES - Subscribe to BC events         |
| **Configuration Changes**          | ❌ NO - Use events                         | ✅ YES - Setup modified, status changed |

**Examples:**

```al
// ✅ GOOD - Use Interface for swappable calculation logic
interface "IRetailPriceCalculator-RetBET"
{
    procedure CalculatePrice(var RetailLine: Record "Retail Line-RetBET"): Decimal;
}

// ✅ GOOD - Use Events for notifications (multiple observers, no return value)
codeunit 90100 "Retail Setup-RetBET"
{
    procedure ModifySetup(var RetailSetup: Record "Retail Setup-RetBET")
    begin
        OnBeforeModifySetup(RetailSetup);  // Multiple extensions can react
        
        RetailSetup.Modify(true);
        
        OnAfterModifySetup(RetailSetup);   // Notification, no return value
    end;
    
    [IntegrationEvent(false, false)]
    local procedure OnBeforeModifySetup(var RetailSetup: Record "Retail Setup-RetBET")
    begin
    end;
    
    [IntegrationEvent(false, false)]
    local procedure OnAfterModifySetup(var RetailSetup: Record "Retail Setup-RetBET")
    begin
    end;
}
```

**Migration Strategy:**

1. **New calculation/validation logic**: Always use interfaces (swappable, return values)
1. **New notification points**: Use events (multiple observers, side effects)
1. **Existing events**: Leave as-is unless refactoring
1. **BC base app integration**: Subscribe to BC events (no choice)

#### 4. Error Handling - Dual Approach Pattern (BC 27+ / E-Document Core)

**⚠️ CRITICAL: AL Language supports TWO error handling approaches. Use the right one for the situation.**

**Approach A: Error Message Table (Batch Validation)**

Use when collecting multiple errors for user review (form validation, import processing, batch operations).

**Microsoft E-Document Core Pattern (Reference Implementation):**

```al
// E-Document Error Helper pattern from Microsoft
codeunit 6115 "E-Document Error Helper"
{
    /// <summary>
    /// Use it to get the number of errors for E-Document.
    /// </summary>
    procedure ErrorMessageCount(var EDocument: Record "E-Document"): Integer
    var
        ErrorMessage: Record "Error Message";
    begin
        ErrorMessage.SetContext(EDocument);
        exit(ErrorMessage.ErrorMessageCount(ErrorMessage."Message Type"::Error));
    end;

    /// <summary>
    /// Use it to check if there are errors for E-Document.
    /// </summary>
    procedure HasErrors(var EDocument: Record "E-Document"): Boolean
    var
        ErrorMessage: Record "Error Message";
    begin
        ErrorMessage.SetContext(EDocument.RecordId);
        exit(ErrorMessage.HasErrors(false));
    end;

    /// <summary>
    /// Use it to clear errors for E-Document.
    /// </summary>
    procedure ClearErrorMessages(EDocument: Record "E-Document")
    var
        ErrorMessage: Record "Error Message";
    begin
        ErrorMessage.SetRange("Context Record ID", EDocument.RecordId());
        ErrorMessage.DeleteAll();
    end;

    /// <summary>
    /// Use it to log warning message for E-Document.
    /// </summary>
    procedure LogWarningMessage(EDocument: Record "E-Document"; RelatedRec: Variant; 
                                FieldNo: Integer; Message: Text)
    var
        ErrorMessage: Record "Error Message";
    begin
        ErrorMessage.SetContext(EDocument);
        ErrorMessage.LogMessage(RelatedRec, FieldNo, 
                                ErrorMessage."Message Type"::Warning, Message);
    end;

    /// <summary>
    /// Use it to log error message for E-Document.
    /// </summary>
    procedure LogErrorMessage(EDocument: Record "E-Document"; RelatedRec: Variant; 
                              FieldNo: Integer; Message: Text)
    var
        ErrorMessage: Record "Error Message";
    begin
        LogErrorToTelemetry(EDocument, Message);  // ← Automatic telemetry!
        ErrorMessage.SetContext(EDocument);
        ErrorMessage.LogMessage(RelatedRec, FieldNo, 
                                ErrorMessage."Message Type"::Error, Message);
    end;

    /// <summary>
    /// Use it to log simple error message for E-Document.
    /// </summary>
    procedure LogSimpleErrorMessage(var EDocument: Record "E-Document"; Message: Text)
    var
        ErrorMessage: Record "Error Message";
    begin
        LogErrorToTelemetry(EDocument, Message);
        ErrorMessage.SetContext(EDocument);
        ErrorMessage.LogSimpleMessage(ErrorMessage."Message Type"::Error, Message);
    end;

    local procedure LogErrorToTelemetry(var EDocument: Record "E-Document"; Message: Text)
    var
        FeatureTelemetry: Codeunit "Feature Telemetry";
        TelemetryDimensions: Dictionary of [Text, Text];
        ErrorText: text;
    begin
        ErrorText := GetLastErrorText();
        if ErrorText = '' then
            ErrorText := Message;
        TelemetryDimensions.Add('E-Document', EDocument.ToString());
        TelemetryDimensions.Add('Message', Message);
        FeatureTelemetry.LogError('0000LBJ', GetTelemetryFeatureName(), 
                                   GetTelemetryImplErrLbl(), ErrorText, 
                                   GetLastErrorCallStack(), TelemetryDimensions);
    end;

    var
        EDocTelemetryCategoryLbl: Label 'E-Document', Locked = true;
        EDocTelemetryImplErr: Label 'E-Document Implementation Error', Locked = true;
}
```

**BE-terna Retail Application:**

```al
codeunit 90195 "Retail Error Helper-RetBET"
{
    /// <summary>
    /// Log error message with automatic telemetry
    /// </summary>
    procedure LogErrorMessage(RetailHeader: Record "Retail Header-RetBET"; 
                              RelatedRec: Variant; 
                              FieldNo: Integer; 
                              Message: Text)
    var
        ErrorMessage: Record "Error Message";
    begin
        LogErrorToTelemetry(RetailHeader, Message);
        ErrorMessage.SetContext(RetailHeader);
        ErrorMessage.LogMessage(RelatedRec, FieldNo, 
                                ErrorMessage."Message Type"::Error, Message);
    end;
    
    /// <summary>
    /// Check if document has any errors
    /// </summary>
    procedure HasErrors(var RetailHeader: Record "Retail Header-RetBET"): Boolean
    var
        ErrorMessage: Record "Error Message";
    begin
        ErrorMessage.SetContext(RetailHeader.RecordId);
        exit(ErrorMessage.HasErrors(false));
    end;
    
    /// <summary>
    /// Get count of errors for document
    /// </summary>
    procedure ErrorMessageCount(var RetailHeader: Record "Retail Header-RetBET"): Integer
    var
        ErrorMessage: Record "Error Message";
    begin
        ErrorMessage.SetContext(RetailHeader);
        exit(ErrorMessage.ErrorMessageCount(ErrorMessage."Message Type"::Error));
    end;
    
    /// <summary>
    /// Clear all errors for document
    /// </summary>
    procedure ClearErrorMessages(RetailHeader: Record "Retail Header-RetBET")
    var
        ErrorMessage: Record "Error Message";
    begin
        ErrorMessage.SetRange("Context Record ID", RetailHeader.RecordId());
        ErrorMessage.DeleteAll();
    end;
    
    local procedure LogErrorToTelemetry(var RetailHeader: Record "Retail Header-RetBET"; 
                                        Message: Text)
    var
        FeatureTelemetry: Codeunit "Feature Telemetry";
        TelemetryDimensions: Dictionary of [Text, Text];
        ErrorText: Text;
    begin
        ErrorText := GetLastErrorText();
        if ErrorText = '' then
            ErrorText := Message;
        TelemetryDimensions.Add('Document No.', RetailHeader."No.");
        TelemetryDimensions.Add('Document Type', Format(RetailHeader."Document Type"));
        TelemetryDimensions.Add('Message', Message);
        FeatureTelemetry.LogError('RetBET001', 'BE-terna Retail', 
                                   'Retail Processing Error', 
                                   ErrorText, GetLastErrorCallStack(), 
                                   TelemetryDimensions);
    end;
}
```

**Usage Example - Batch Validation:**

```al
procedure ValidateDocument(var RetailHeader: Record "Retail Header-RetBET"): Boolean
var
    RetailLine: Record "Retail Line-RetBET";
    ErrorHelper: Codeunit "Retail Error Helper-RetBET";
    ErrorMsg1: Label 'Customer %1 is blocked.', Comment = '%1 = Customer No.';
    ErrorMsg2: Label 'Quantity on line %1 exceeds available inventory.', Comment = '%1 = Line No.';
begin
    // Clear previous errors
    ErrorHelper.ClearErrorMessages(RetailHeader);
    
    // Validation 1: Check customer
    if CustomerIsBlocked(RetailHeader."Customer No.") then
        ErrorHelper.LogErrorMessage(RetailHeader, RetailHeader, 
                                     RetailHeader.FieldNo("Customer No."), 
                                     StrSubstNo(ErrorMsg1, RetailHeader."Customer No."));
    
    // Validation 2: Check lines
    RetailLine.SetRange("Document No.", RetailHeader."No.");
    if RetailLine.FindSet() then
        repeat
            if RetailLine.Quantity > GetAvailableInventory(RetailLine."Item No.") then
                ErrorHelper.LogErrorMessage(RetailHeader, RetailLine, 
                                             RetailLine.FieldNo(Quantity), 
                                             StrSubstNo(ErrorMsg2, RetailLine."Line No."));
        until RetailLine.Next() = 0;
    
    // Return validation result
    exit(not ErrorHelper.HasErrors(RetailHeader));
end;
```

**Approach B: ErrorInfo Direct (Immediate Hard Error)**

Use for critical validation before posting, single failure points, immediate user action needed.

**Microsoft E-Document Core Pattern:**

```al
// Inline ErrorInfo from E-Document Core
procedure Create(EDocumentFormat: Record "E-Document Service"; 
                var EDocument: Record "E-Document"; 
                var SourceDocumentHeader: RecordRef; 
                var SourceDocumentLines: RecordRef; 
                var TempBlob: Codeunit "Temp Blob")
var
    EDocumentDataExchDef: Record "E-Doc. Service Data Exch. Def.";
    ErrorNoDataExchFound: ErrorInfo;
    ErrorMsg: Label 'E-Doc Service Data Exchange %1 not found for document type %2.', 
                    Comment = '%1 = Service Code, %2 = Document Type';
begin
    // Build ErrorInfo inline
    ErrorNoDataExchFound.Title := 'E-Doc Service Data Exchange not found';
    ErrorNoDataExchFound.Message := StrSubstNo(ErrorMsg, 
                                                 EDocumentFormat.Code, 
                                                 Format(EDocument."Document Type"));
    ErrorNoDataExchFound.RecordId := EDocumentFormat.RecordId;
    ErrorNoDataExchFound.PageNo := Page::"E-Document Service";
    ErrorNoDataExchFound.AddNavigationAction('Show E-Document Service');

    // Use ErrorInfo
    if not EDocumentDataExchDef.Get(EDocumentFormat.Code, EDocument."Document Type") then
        Error(ErrorNoDataExchFound);
    
    // Continue with processing...
end;
```

**⚠️ NOTE**: Microsoft's code example above does NOT use Labels (internal code exception). **YOU MUST USE LABELS!**

**BE-terna Retail Application (with Labels):**

```al
procedure PostDocument(var RetailHeader: Record "Retail Header-RetBET")
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Document Already Posted';
    MessageLbl: Label 'Cannot post document %1 because it has already been posted.', 
                      Comment = '%1 = Document Number';
    DetailedLbl: Label 'This document was already processed. To resolve: 1) Check if this is a duplicate, 2) Review document history, 3) Contact your administrator if you believe this is an error.';
    ViewDocLbl: Label 'View Posted Document';
begin
    // Check if already posted
    if IsAlreadyPosted(RetailHeader) then begin
        ErrorInfo.Title := TitleLbl;
        ErrorInfo.Message := StrSubstNo(MessageLbl, RetailHeader."No.");
        ErrorInfo.DetailedMessage := DetailedLbl;
        ErrorInfo.RecordId := RetailHeader.RecordId;
        ErrorInfo.PageNo := Page::"Retail Document-RetBET";
        ErrorInfo.FieldNo := RetailHeader.FieldNo("Posting No.");
        ErrorInfo.AddNavigationAction(ViewDocLbl);
        ErrorInfo.Collectible := true;
        
        Error(ErrorInfo);
    end;
    
    // Proceed with posting...
end;
```

**Decision Matrix - Which Approach to Use:**

| Scenario                                       | Approach            | Reason                       |
| ---------------------------------------------- | ------------------- | ---------------------------- |
| Form validation (collect all errors)           | Error Message Table | Show all issues at once      |
| Import processing (show all errors)            | Error Message Table | Batch error reporting        |
| Pre-posting validation (one failure stops all) | ErrorInfo Direct    | Immediate stop, clear action |
| Configuration missing (critical setup)         | ErrorInfo Direct    | Cannot proceed, fix setup    |
| Multiple field validation                      | Error Message Table | Collect all field errors     |
| Single critical check (already posted)         | ErrorInfo Direct    | Hard stop with navigation    |

**Key Benefits of Error Helper Pattern:**

- ✅ **Automatic telemetry** - Every error logged to telemetry
- ✅ **Centralized** - One place for error handling
- ✅ **Record linkage** - Errors tied to specific records and fields
- ✅ **User-friendly** - Users see all errors at once (batch) or get clear action (ErrorInfo)
- ✅ **Consistent** - Same pattern across entire application

**See**: `docs/development/ERROR_HANDLING_GUIDE.md` for complete BC 27 ErrorInfo pattern guide

#### 5. Labels - Universal Pattern for ALL Text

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

#### 5. Labels - Universal Pattern for ALL Text

**⚠️ CRITICAL: NEVER use hardcoded text. ALWAYS use Labels.**

**This is not optional. This is the ONLY acceptable pattern in AL Language.**

**Why Labels are mandatory:**

1. **Localization** - Enables translation to any language
1. **Code Quality** - Centralized text management
1. **Consistency** - Standard AL pattern across all BC code
1. **XLIFF Integration** - Automatic translation file generation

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
                    ConfirmMsg: Label 'Do you want to process customer %1?';
                    SuccessMsg: Label 'Customer %1 processed successfully';
                begin
                    if Confirm(ConfirmMsg, false, Rec."No.") then begin
                        // Process customer
                        Message(SuccessMsg, Rec."No.");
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
- [ ] No hardcoded strings in ErrorInfo properties
- [ ] All Labels have Comment parameter for placeholders
- [ ] Technical text uses Locked = true
- [ ] Labels follow naming conventions
- [ ] XLIFF files will be generated with all translatable Labels

#### 6. Performance Optimization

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
├── translations/              # XLIFF translation files
│   ├── YourExt.de-DE.xlf
│   ├── YourExt.es-ES.xlf
│   └── YourExt.fr-FR.xlf
└── .alpackages/               # Symbol packages (gitignored)
```

### AL Testing

**Use Test Codeunits for automated testing:**

```al
codeunit 50110 "Customer Management Tests"
{
    Subtype = Test;
    
    [Test]
    procedure TestCustomerCreation()
    var
        Customer: Record Customer;
        CustomerNo: Code[20];
    begin
        // Arrange
        CustomerNo := LibraryUtility.GenerateRandomCode20();
        
        // Act
        Customer.Init();
        Customer."No." := CustomerNo;
        Customer.Insert(true);
        
        // Assert
        Assert.IsTrue(Customer.Get(CustomerNo), 'Customer should exist');
    end;
    
    [Test]
    [HandlerFunctions('ConfirmHandler')]
    procedure TestCustomerDeletion()
    var
        Customer: Record Customer;
    begin
        // Arrange - Create test customer
        Customer.Init();
        Customer."No." := LibraryUtility.GenerateRandomCode20();
        Customer.Insert(true);
        
        // Act
        Customer.Delete(true);
        
        // Assert
        Assert.IsFalse(Customer.Get(Customer."No."), 'Customer should be deleted');
    end;
    
    [ConfirmHandler]
    procedure ConfirmHandler(Question: Text; var Reply: Boolean)
    begin
        Reply := true;
    end;
}
```

#### AL Test Philosophy & Best Practices

**⚠️ CRITICAL: Follow these principles for AL testing**

##### What to Test vs. What NOT to Test

**❌ DON'T Test Microsoft BC Base Functionality:**

- Standard BC entities (Customer, Item, Location, Sales Order, etc.)
- Standard BC processes (posting, VAT calculation, inventory adjustments)
- Microsoft test libraries (LibraryInventory, LibrarySales, etc.)
- Test infrastructure (unique ID generation, random number generation)

**✅ DO Test YOUR Custom Functionality:**

- Your custom tables and pages
- Your custom business logic and validations
- Your custom posting procedures
- Your custom integrations
- Edge cases and error handling in YOUR code

**Principle**: Microsoft tests Microsoft. You test YOUR code.

##### Mock If Missing Pattern (REQUIRED)

**ALWAYS auto-create missing test data instead of failing:**

```al
// ❌ WRONG - Fails if item doesn't exist
procedure CreateLocationPrice(ItemNo: Code[20]; LocationCode: Code[10])
var
    LocationPrice: Record "Location Price";
begin
    LocationPrice.Init();
    LocationPrice."Item No." := ItemNo;  // Fails if item doesn't exist!
    LocationPrice."Location Code" := LocationCode;
    LocationPrice.Insert(true);
end;

// ✅ CORRECT - Auto-create missing item
procedure CreateLocationPrice(ItemNo: Code[20]; LocationCode: Code[10])
var
    Item: Record Item;
    LocationPrice: Record "Location Price";
begin
    // Mock if missing
    if not Item.Get(ItemNo) then
        LibraryInventory.CreateItem(Item);
    
    LocationPrice.Init();
    LocationPrice."Item No." := Item."No.";
    LocationPrice."Location Code" := LocationCode;
    LocationPrice.Insert(true);
end;
```

##### Default Test Data Caching Pattern

**Create expensive test data ONCE in Initialize(), then reuse:**

```al
var
    DefaultRetailLocationCode: Code[20];
    DefaultLocationCode: Code[10];
    IsInitialized: Boolean;

local procedure Initialize()
begin
    if IsInitialized then
        exit;
    
    // Create default test data once
    DefaultRetailLocationCode := RetailTestDataMgt.CreateTestRetailLocation('');
    DefaultLocationCode := RetailTestDataMgt.CreateTestLocation('');
    
    IsInitialized := true;
    Commit();
end;

[Test]
procedure TestRetailPosting()
var
    RetailHeader: Record "Retail Header";
begin
    // Reuse cached default data
    Initialize();
    RetailHeader."Location Code" := DefaultRetailLocationCode;
    // ... test logic
end;
```

**Benefits:**

- Tests run faster (data created once, not per test)
- No random failures from missing data
- Cleaner test code

##### Unique Identifier Best Practices

**Use appropriate lengths and collision-resistant patterns:**

```al
// For 20-character codes
LocationCode := CopyStr(RetailTestHelper.GetUniqueIdentifier(), 1, MaxStrLen(LocationCode));

// For 10-character codes
ShortCode := CopyStr(RetailTestHelper.GetShortUniqueIdentifier(), 1, MaxStrLen(ShortCode));

// Pattern: TEST-MMDDHHMMSS-RRRR (20 chars, large random range)
// Avoids collisions even with parallel test execution
```

##### Microsoft Test Library Usage

**ALWAYS use Microsoft libraries for BC entities:**

```al
var
    LibraryInventory: Codeunit "Library - Inventory";
    LibrarySales: Codeunit "Library - Sales";
    LibraryERM: Codeunit "Library - ERM";
    LibraryRandom: Codeunit "Library - Random";

procedure CreateTestCustomer(): Code[20]
var
    Customer: Record Customer;
begin
    // ✅ CORRECT - Microsoft library handles all dependencies
    LibrarySales.CreateCustomer(Customer);
    exit(Customer."No.");
end;

procedure CreateTestItem(): Code[20]
var
    Item: Record Item;
begin
    // ✅ CORRECT - Microsoft library sets posting groups, UOM, etc.
    LibraryInventory.CreateItem(Item);
    exit(Item."No.");
end;
```

**Why use Microsoft libraries?**

- They handle ALL dependencies (posting groups, number series, etc.)
- They're tested by Microsoft
- They're updated with BC platform changes
- You don't maintain the setup code

##### Test Codeunit Cleanup

**Delete empty test codeunits immediately:**

```powershell
# Check test count in all codeunits
Get-ChildItem "*.Codeunit.al" | ForEach-Object {
    $content = Get-Content $_.FullName -Raw
    $testCount = ([regex]::Matches($content, '\[Test\]')).Count
    if ($testCount -eq 0 -and $content -match 'Subtype = Test') {
        Write-Warning "Empty test codeunit: $($_.Name)"
    }
}
```

**If a test codeunit has 0 tests → DELETE IT**

Don't leave empty test codeunits in the repository.

##### Complete Test Codeunit Pattern

```al
codeunit 90920 "My Feature Tests"
{
    Subtype = Test;
    TestPermissions = Disabled;
    
    var
        Assert: Codeunit "Library Assert";
        LibraryInventory: Codeunit "Library - Inventory";
        LibrarySales: Codeunit "Library - Sales";
        LibraryRandom: Codeunit "Library - Random";
        TestHelper: Codeunit "Test Helper";
        TestDataMgt: Codeunit "Test Data Management";
        DefaultLocationCode: Code[10];
        IsInitialized: Boolean;
    
    [Test]
    procedure TestMyCustomFeature()
    var
        MyRecord: Record "My Custom Table";
    begin
        // [SCENARIO] Test my custom business logic
        // [GIVEN] Test environment initialized
        Initialize();
        
        // [WHEN] Performing custom operation
        MyRecord.Init();
        MyRecord."Location Code" := DefaultLocationCode;
        MyRecord.Insert(true);
        MyRecord.MyCustomMethod();  // Testing YOUR code
        
        // [THEN] Custom logic produces expected result
        MyRecord.Get(MyRecord."No.");
        Assert.AreEqual('PROCESSED', MyRecord.Status, 'Status should be processed');
        
        // Cleanup
        Finalize();
    end;
    
    local procedure Initialize()
    begin
        if IsInitialized then
            exit;
        
        // Create default test data once
        DefaultLocationCode := TestDataMgt.CreateTestLocation('');
        
        IsInitialized := true;
        Commit();
    end;
    
    local procedure Finalize()
    begin
        TestDataMgt.CleanupTestData();
        Commit();
    end;
}
```

##### Pre-Commit Test Checklist

Before committing test code:

- [ ] Tests only YOUR custom code (not Microsoft BC)
- [ ] All missing data auto-created (mock if missing)
- [ ] Expensive data cached in Initialize()
- [ ] Microsoft libraries used for BC entities
- [ ] CopyStr with MaxStrLen used for length constraints
- [ ] No empty test codeunits (0 tests)
- [ ] No hardcoded test data (IDs, codes, names)
- [ ] All tests use [SCENARIO], [GIVEN], [WHEN], [THEN] comments

### 🔬 AL Language Testing Best Practices (Phase 2 Learnings)

**CRITICAL PATTERNS discovered during Phase 2 BC 27 Modernization testing.**

#### 1. Test Isolation vs Database Persistence ⚠️

**THE PROBLEM**: Tests run in ISOLATED codeunit instances, but ALL tests share the SAME DATABASE.

```al
// ❌ WRONG - IsInitialized pattern FAILS in AL testing
var
    IsInitialized: Boolean;

procedure Initialize()
begin
    if IsInitialized then  // ← ALWAYS FALSE! (per-instance variable)
        exit;
    
    CreateTestData();  // ← Runs EVERY test, creates duplicates!
    IsInitialized := true;
end;
```

**Why it fails**:

- Each `[Test]` procedure = NEW codeunit instance
- `IsInitialized` is per-instance (always false on new test)
- Database persists across ALL test runs
- Result: Stale data from previous tests affects current test

**✅ CORRECT - Explicit cleanup pattern**:

```al
[Test]
procedure TestMultiplePaymentMethods()
var
    PaymentMethod: Record "Payment Method";
begin
    // [GIVEN] Clean slate - DELETE before CREATE
    PaymentMethod.SetRange("Show In Retail", true);
    if PaymentMethod.FindSet() then
        repeat
            PaymentMethod.Delete(true);
        until PaymentMethod.Next() = 0;
    
    // [WHEN] Create fresh test data
    CreatePaymentMethod('CASH', true);
    CreatePaymentMethod('CARD', true);
    
    // [THEN] Count is predictable
    PaymentMethod.Reset();
    PaymentMethod.SetRange("Show In Retail", true);
    Assert.AreEqual(2, PaymentMethod.Count, 'Expected exactly 2 payment methods');
end;
```

**Pattern**: **DELETE before CREATE** in every test to handle shared database.

______________________________________________________________________

#### 2. Filter Management Critical Bug ⚠️

**THE PROBLEM**: Filters ACCUMULATE unless explicitly reset.

```al
// ❌ WRONG - Filters accumulate (hidden bug!)
Record.SetRange("Location Code", Location1);  // Filter 1
Record.SetRange("Item No.", ItemNo);          // Filter 2
Assert.AreEqual(100, Record.Count);           // ✅ Pass

// Later in same test...
Record.SetRange("Location Code", Location2);  // Filter 1 updated
// Filter 2 STILL ACTIVE! (Item No. filter not cleared)
Assert.AreEqual(120, Record.Count);           // ❌ FAIL - Expected 120, got 100
```

**Why it fails**:

- `SetRange()` adds/updates filters but NEVER removes them
- Filters persist until explicitly cleared
- Subsequent queries have HIDDEN filters from earlier code

**✅ CORRECT - Always Reset() before new filter criteria**:

```al
// Test Location1
Record.Reset();  // ← CRITICAL: Clear ALL filters
Record.SetRange("Location Code", Location1);
Record.SetRange("Item No.", ItemNo);
Assert.AreEqual(100, Record.Count);

// Test Location2
Record.Reset();  // ← CRITICAL: Clear ALL filters again
Record.SetRange("Location Code", Location2);
Record.SetRange("Item No.", ItemNo);
Assert.AreEqual(120, Record.Count);  // ✅ Pass
```

**Pattern**: **Reset() before setting new filter criteria** to avoid filter accumulation bugs.

______________________________________________________________________

#### 3. GetUniqueIdentifier Collision Issue ⚠️

**THE PROBLEM**: `GetUniqueIdentifier()` uses Day+Hour+Minute = only 6 digits precision.

```al
// ❌ WRONG - Multiple calls within same second return SAME CODE
Location1 := CreateTestRetailLocation('');  // Returns "150940"
Location2 := CreateTestRetailLocation('');  // Returns "150940" (DUPLICATE!)

// Test expects different locations
Assert.AreNotEqual(Location1, Location2, 'Locations should be different');  // ❌ FAIL
```

**Why it fails**:

- `GetUniqueIdentifier()` = `Format(Day) + Format(Hour) + Format(Minute)`
- Resolution: 1 minute (60 seconds)
- Multiple calls in same minute = SAME CODE

**✅ CORRECT - Retry with Sleep() for uniqueness**:

```al
local procedure CreateTestRetailLocation(LocationCode: Code[20]): Code[20]
var
    RetailLocation: Record "Retail Location-RetBET";
    Attempt: Integer;
    NewCode: Code[20];
begin
    for Attempt := 1 to 10 do begin
        if LocationCode = '' then
            NewCode := RetailTestDataMgt.GetUniqueIdentifier()
        else
            NewCode := LocationCode;
        
        // Check if code already exists
        if not RetailLocation.Get(NewCode) then begin
            // Unique code found - create and return
            CreateRetailLocation(NewCode);
            exit(NewCode);
        end;
        
        // Code exists - try again after delay
        if Attempt < 10 then
            Sleep(100);  // ← Wait 100ms before retry
    end;
    
    Error('Failed to generate unique location code after 10 attempts');
end;
```

**Pattern**: **Retry loop with Sleep(100ms)** when unique codes are required.

______________________________________________________________________

#### 4. ASSERTERROR and Insert() Behavior ⚠️

**THE PROBLEM**: BC doesn't automatically enforce PK uniqueness without validation code.

```al
// ❌ WRONG - Testing BC framework behavior (PK uniqueness)
[Test]
procedure TestRetailPostingGroupDuplicateCodeNotAllowed()
var
    PostingGroup1: Record "Retail Posting Group-RetBET";
    PostingGroup2: Record "Retail Posting Group-RetBET";
begin
    PostingGroup1.Code := 'TEST';
    PostingGroup1.Insert(true);
    
    // Expecting BC to prevent duplicate PK
    PostingGroup2.Code := 'TEST';
    asserterror PostingGroup2.Insert(true);  // ❌ FAIL - No error raised!
end;
```

**Why this is WRONG**:

- PK uniqueness is BC framework's responsibility, not application's
- Testing this = Testing Microsoft's code (violates test philosophy)
- BC enforces PK uniqueness automatically at SQL level
- **Invalid test** - Should be removed, not fixed

**Key Insights**:

- `Insert(false)` = Bypasses ALL validation (including PK checks)
- `Insert(true)` = Runs OnInsert trigger (app must implement PK check)
- **BC SQL Server enforces PK uniqueness automatically**
- **Don't test framework behavior** - Test YOUR validation logic only

**✅ CORRECT - Test YOUR application validation**:

```al
[Test]
procedure TestRetailLocationRequiresPostingGroup()
begin
    // Testing YOUR validation rule - CORRECT
    RetailLocation.Init();
    RetailLocation.Code := 'TEST';
    // YOUR code should enforce this rule
    asserterror RetailLocation.Insert(true);
    Assert.ExpectedError('General Business Posting Group must have a value');
end;
```

**Pattern**: **Test application logic, not framework behavior** (PK uniqueness, standard BC processes).

______________________________________________________________________

#### 5. Test Helper Parameter Usage ⚠️

**THE PROBLEM**: Test helpers accept parameters but don't use them.

```al
// ❌ WRONG - Parameter accepted but never used
procedure CreateRetailInvoice(CustomerNo: Code[20]): Code[20]
var
    RetailHeader: Record "Retail Header-RetBET";
begin
    RetailHeader.Init();
    RetailHeader."Document Type" := RetailHeader."Document Type"::Invoice;
    RetailHeader.Insert(true);  // ← CustomerNo parameter IGNORED!
    exit(RetailHeader."No.");
end;

// Test expects customer to be set
[Test]
procedure TestInvoiceHasCustomer()
var
    InvoiceNo: Code[20];
    CustomerNo: Code[20];
begin
    CustomerNo := CreateTestCustomer();
    InvoiceNo := CreateRetailInvoice(CustomerNo);  // ← Thinks customer is set
    
    RetailHeader.Get(RetailHeader."Document Type"::Invoice, InvoiceNo);
    Assert.AreEqual(CustomerNo, RetailHeader."Customer No.", 'Customer should be set');  // ❌ FAIL
end;
```

**Why it fails**:

- Helper accepts `CustomerNo` parameter but doesn't assign it
- Test expects customer to be set
- Creates confusion and invalid test expectations

**✅ CORRECT - Use all parameters**:

```al
// ✅ CORRECT - Parameter used correctly
procedure CreateRetailInvoice(CustomerNo: Code[20]): Code[20]
var
    RetailHeader: Record "Retail Header-RetBET";
begin
    RetailHeader.Init();
    RetailHeader."Document Type" := RetailHeader."Document Type"::Invoice;
    RetailHeader."Customer No." := CustomerNo;  // ← Use the parameter!
    RetailHeader.Insert(true);
    exit(RetailHeader."No.");
end;
```

**Pattern**: **Test helpers MUST use all parameters** - If parameter is accepted, it MUST be used.

______________________________________________________________________

#### 6. Understanding System Design Before Testing ⚠️

**THE PROBLEM**: Testing based on assumptions without understanding actual design.

**Example: Retail vs Sales Order Posting**

```al
// ❌ WRONG - Invalid test expectation
[Test]
procedure TestPostRetailInvoiceUpdatesCustomerLedger()
begin
    // Retail Invoice posted
    PostRetailInvoice(InvoiceNo);
    
    // Expecting Customer Ledger Entry (WRONG ASSUMPTION!)
    CustLedgerEntry.SetRange("Document Type", CustLedgerEntry."Document Type"::Invoice);
    CustLedgerEntry.SetRange("Document No.", PostedInvoiceNo);
    Assert.IsTrue(CustLedgerEntry.FindFirst(), 'Customer Ledger Entry should exist');  // ❌ FAIL
end;
```

**Why this is WRONG**:

- **Retail Invoice ≠ Sales Invoice**
- Retail posting uses: `Account Type = "Retail"` (NOT Customer!)
- Retail posting creates: **Retail Ledger Entry** (NOT Customer Ledger Entry!)
- Test expects behavior that contradicts system design

**Retail Posting Logic**:

```al
// Retail posts to RETAIL account, not Customer account
GenJnlLine."Account Type" := GenJnlLine."Account Type"::"Retail";
GenJnlLine."Account No." := RetailHeader."Retail Location Code";
// Creates Retail Ledger Entry, NOT Customer Ledger Entry
```

**✅ CORRECT - Test actual design**:

```al
[Test]
procedure TestPostRetailInvoiceCreatesRetailLedgerEntry()
begin
    // Retail Invoice posted
    PostRetailInvoice(InvoiceNo);
    
    // Expecting RETAIL Ledger Entry (CORRECT!)
    RetailLedgerEntry.SetRange("Document Type", RetailLedgerEntry."Document Type"::Invoice);
    RetailLedgerEntry.SetRange("Document No.", PostedInvoiceNo);
    Assert.IsTrue(RetailLedgerEntry.FindFirst(), 'Retail Ledger Entry should exist');  // ✅ Pass
end;
```

**Key Learnings**:

1. **Understand the design** before writing tests
1. **Don't assume** standard BC patterns apply to custom apps
1. **Retail is NOT Sales** - Different posting logic
1. **Check actual code** to verify what posting creates
1. **"Customer No." field** may be informational only (not used in posting)

**Pattern**: **Analyze system design before testing** - Understand what code actually does, not what you assume it does.

______________________________________________________________________

#### 7. Document Type Support ⚠️

**THE PROBLEM**: Using enum doesn't mean all values are implemented.

```al
// ❌ WRONG - Testing unsupported document type
[Test]
procedure TestDocumentTypesCreation()
begin
    InvoiceNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::Invoice);      // ✅ Supported
    CreditMemoNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::"Credit Memo");  // ✅ Supported
    QuoteNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::Quote);          // ✅ Supported
    OrderNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::Order);          // ❌ NOT supported!
end;
```

**Why it fails**:

- Retail reuses `"Sales Document Type"` enum for convenience
- **Doesn't mean all values are implemented**
- Retail supports: Invoice, Credit Memo, Quote, Blanket Order
- Retail **does NOT support**: Order, Return Order

**Check implementation**:

```al
procedure GetNoSeriesCode(): Code[20]
begin
    case "Document Type" of
        "Document Type"::Invoice:       NoSeriesCode := RetailSetup."Invoice Nos.";
        "Document Type"::"Credit Memo": NoSeriesCode := RetailSetup."Credit Memo Nos.";
        "Document Type"::"Blanket Order": NoSeriesCode := RetailSetup."Blanket Order Nos.";
        "Document Type"::Quote:         NoSeriesCode := RetailSetup."Quote Nos.";
        // Order is NOT in the case statement = NOT SUPPORTED
    end;
end;
```

**✅ CORRECT - Test only supported types**:

```al
[Test]
procedure TestDocumentTypesCreation()
begin
    // Test ONLY the 4 actually supported types
    InvoiceNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::Invoice);
    CreditMemoNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::"Credit Memo");
    QuoteNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::Quote);
    BlanketOrderNo := CreateRetailDocument(CustomerNo, RetailHeader."Document Type"::"Blanket Order");
    // Order NOT tested because it's NOT implemented
end;
```

**Pattern**: **Verify enum value support** - Check actual implementation, don't assume all enum values are supported.

______________________________________________________________________

### 📋 AL Testing Checklist

Before writing/keeping a test:

- [ ] **Test isolation**: Delete existing data before creating new
- [ ] **Filter management**: Reset() before setting new filter criteria
- [ ] **Unique codes**: Use retry + Sleep() for unique identifiers
- [ ] **Framework vs App**: Not testing BC PK uniqueness or framework features
- [ ] **Helper parameters**: All parameters are actually used
- [ ] **Design understanding**: Verified what code actually does (not assumptions)
- [ ] **Enum support**: Checked which enum values are actually implemented
- [ ] **Test philosophy**: Testing YOUR code, not Microsoft's

______________________________________________________________________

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

## BC 27+ Modern AL Patterns

This section contains comprehensive patterns for Business Central 27+ development, extracted from the knowledge base.

### Error Handling Patterns

#### Pattern 1: ErrorInfo with Labels (BC 27+ REQUIRED)

**⚠️ CRITICAL: Always use ErrorInfo with Labels for all error messages**

**Complete Example:**

```al
// Example: ErrorInfo pattern (replace placeholder object names with actual BC objects)
local procedure RaiseDocumentConflictError(SalesHeader: Record "Sales Header")
var
    ErrorInfo: ErrorInfo;
    TitleLbl: Label 'Document Number Conflict', Comment = 'Title for the error message when there is a posting document number conflict.';
    MessageLbl: Label 'Cannot post because document ID %1 is already assigned.', Comment = '%1 = Document Number';
    DetailedLbl: Label 'The posting number is already in use. This typically occurs when: 1) The document was already posted, 2) Another document used this number, or 3) The number series needs updating.', Comment = 'Detailed explanation of common reasons why a posting number conflict occurs.';
    ViewDocLbl: Label 'View Document', Comment = 'Caption of the navigation action that opens the document causing the conflict.';
begin
    ErrorInfo.Title := TitleLbl;
    ErrorInfo.Message := StrSubstNo(MessageLbl, SalesHeader."Posting No.");
    ErrorInfo.DetailedMessage := DetailedLbl;
    ErrorInfo.RecordId := SalesHeader.RecordId;
    // ErrorInfo.PageNo := Page::"Sales Order";  // Optional - replace with actual page name
    ErrorInfo.FieldNo := SalesHeader.FieldNo("Posting No.");
    ErrorInfo.AddNavigationAction(ViewDocLbl);
    ErrorInfo.Collectible := true;
    Error(ErrorInfo);
end;
```

**ErrorInfo Properties:**

| Property          | Required    | Description                    |
| ----------------- | ----------- | ------------------------------ |
| `Title`           | **Yes**     | Short error title (3-5 words)  |
| `Message`         | **Yes**     | Primary error message          |
| `DetailedMessage` | Recommended | Extended troubleshooting steps |
| `RecordId`        | Recommended | Links to specific record       |
| `PageNo`          | Recommended | Page to open on click          |
| `FieldNo`         | Optional    | Specific field causing error   |
| `Collectible`     | Optional    | Allow batch validation         |

**Benefits:**

- ✅ Structured error information
- ✅ Clickable navigation to related records
- ✅ Custom actions (buttons in error dialog)
- ✅ Collectible errors for batch validation
- ✅ Better user experience

**Reference**: See `docs/articles/AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md`

#### Pattern 2: Error Collection (Batch Validation)

**Use ErrorBehavior.Collect for batch validation scenarios:**

```al
[ErrorBehavior(ErrorBehavior::Collect)]
local procedure ValidateAllLines(var RetailHeader: Record "Retail Header")
var
    RetailLine: Record "Retail Line";
    ErrorInfo: ErrorInfo;
begin
    RetailLine.SetRange("Document No.", RetailHeader."No.");
    if RetailLine.FindSet() then
        repeat
            if not ValidateLine(RetailLine, ErrorInfo) then
                Error(ErrorInfo);  // Collected automatically by ErrorBehavior
        until RetailLine.Next() = 0;
    
    // After validation, show all collected errors (if any)
    if HasCollectedErrors() then
        Error('');  // Display all collected errors
end;

local procedure ValidateLine(var Line: Record "Retail Line"; var ErrorInfo: ErrorInfo): Boolean
var
    TitleLbl: Label 'Invalid Quantity', Comment = 'Title for error shown when quantity is invalid.';
    MessageLbl: Label 'Line %1: Quantity must be positive.', Comment = '%1 = Line No.';
begin
    if Line.Quantity <= 0 then begin
        ErrorInfo.Title := TitleLbl;
        ErrorInfo.Message := StrSubstNo(MessageLbl, Line."Line No.");
        ErrorInfo.RecordId := Line.RecordId;
        ErrorInfo.Collectible := true;
        exit(false);
    end;
    exit(true);
end;
```

**When to Use Error Collection:**

- ✅ Batch validation (validate all lines before posting)
- ✅ Multi-record validation (validate multiple documents)
- ✅ Form validation (show all field errors at once)

**When NOT to Use:**

- ❌ Single critical check (already posted)
- ❌ Pre-posting validation (one failure stops all)
- ❌ Configuration missing (critical setup)

**Reference**: See `docs/articles/AL_ERROR_COLLECTION_PATTERN.md`

### Performance Patterns

#### Pattern 3: SetLoadFields / SetBaseLoadFields

**Load only necessary fields to improve performance:**

```al
// ✅ CORRECT - Load only fields you need
procedure GetCustomerName(CustomerNo: Code[20]): Text[100]
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Name);  // Load only Name field
    if Customer.Get(CustomerNo) then
        exit(Customer.Name);
end;

// ✅ CORRECT - Load only PK for existence check
procedure CustomerExists(CustomerNo: Code[20]): Boolean
var
    Customer: Record Customer;
begin
    Customer.SetBaseLoadFields();  // Load only primary key
    exit(Customer.Get(CustomerNo));
end;

// ❌ WRONG - Loads all ~50 fields (slow!)
procedure GetCustomerName_Unoptimized(CustomerNo: Code[20]): Text[100]
var
    Customer: Record Customer;
begin
    if Customer.Get(CustomerNo) then  // All fields loaded
        exit(Customer.Name);
end;
```

**Key Behaviors:**

1. **Both methods OVERWRITE previous selections** - Last call wins!
1. **Only affects database reads** - Get(), Find(), FindSet(), Next()
1. **System fields always loaded** - PK, SystemId, audit fields
1. **Reset with no parameters** - `SetLoadFields()` loads all fields again

**Performance Impact:**

- Without optimization: ~50 fields = 200KB per record
- With SetBaseLoadFields: ~2 fields (PK only) = 8KB (🚀 **25x faster**)
- With SetLoadFields(5 fields): ~5 fields = 20KB (🚀 **10x faster**)

**When to Use:**

- ✅ Existence checks → `SetBaseLoadFields()`
- ✅ Reading specific fields → `SetLoadFields(Field1, Field2)`
- ✅ Large tables with many fields (Customer, Item, G/L Entry)
- ✅ Loops processing many records

**Reference**: See `docs/articles/AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md`

### Transaction Patterns

#### Pattern 4: Codeunit.Run() Commit Behavior

**🔴 CRITICAL: Codeunit.Run() IMPLICITLY COMMITS the transaction!**

**From Microsoft Documentation:**

> "The transaction that the codeunit contains is always committed due to the Boolean return value."

```al
// ❌ WRONG - Implicit commit, cannot rollback
if PostingCodeunit.Run(SalesHeader) then
    Message('Posted')
else
    Error('Failed');  // Too late - already committed!

// ✅ CORRECT - Use SuppressCommit to control commits
procedure ExecutePosting(var Header: Record "My Header"; PreviewMode: Boolean)
var
    PostingCodeunit: Codeunit "My Posting Codeunit";
begin
    ValidateHeader(Header);
    
    // STEP 1: Commit BEFORE calling Run() (MS requirement)
    if not PreviewMode then
        Commit();
    
    // STEP 2: Set SuppressCommit to prevent commit at END
    PostingCodeunit.SetSuppressCommit(true);
    
    // STEP 3: Run() - starts NEW transaction
    if not PostingCodeunit.Run(Header) then
        Error(GetLastErrorText());
    
    // STEP 4: Continue with remaining work
    PostGLEntries(Header);
    
    // STEP 5: Final commit (controlled by caller)
    // Note: PreviewMode parameter controls whether to commit
    if not PreviewMode then
        Commit();
end;
```

**Why This Matters:**

1. **Transaction control loss** - Cannot rollback after Run()
1. **ReadIsolation test failures** - Commits break test isolation
1. **Multi-phase posting breaks** - Phase 1 committed, Phase 2 fails

**Alternatives to Codeunit.Run():**

- ✅ **Direct procedure call** - Full transaction control
- ✅ **Interface implementations** - Modern, testable
- ✅ **Event subscribers** - Extensibility points

**Reference**: See `docs/articles/AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md`

#### Pattern 5: ReadIsolation (BC 27+ Concurrency)

**Use ReadIsolation for better concurrency and performance:**

```al
// ✅ CORRECT - ReadIsolation for read-only operations
[ReadIsolation(IsolationLevel::ReadUncommitted)]
procedure GetItemPrice(ItemNo: Code[20]): Decimal
var
    Item: Record Item;
begin
    Item.SetLoadFields("Unit Price");
    if Item.Get(ItemNo) then
        exit(Item."Unit Price");
end;
```

**Isolation Levels:**

| Level             | Use Case                                    | Locks      |
| ----------------- | ------------------------------------------- | ---------- |
| `ReadUncommitted` | Read-only queries, reports                  | None       |
| `ReadCommitted`   | Default AL behavior                         | Read locks |
| `RepeatableRead`  | Ensure data doesn't change during operation | Full locks |

**Benefits:**

- ✅ Better concurrency (no read locks)
- ✅ Improved performance
- ✅ Reduced deadlocks

**When to Use:**

- ✅ Read-only reports
- ✅ List pages (no editing)
- ✅ Dashboard queries
- ✅ Statistics calculations

**When NOT to Use:**

- ❌ Operations that modify data
- ❌ Financial calculations requiring consistency
- ❌ Posting procedures

**Reference**: See `docs/articles/AL_READISOLATION_PATTERN.md`

### Compilation & Deployment

#### Pattern 6: AL Package Cache Structure

**Understanding the AL package cache structure:**

**Cache Location:**

- **Windows**: `%UserProfile%\.alpackages\`
- **Contains**: Downloaded symbol files (.app) for dependencies

**Structure:**

```
.alpackages/
├── Microsoft_Base Application_27.0.0.0.app
├── Microsoft_System Application_27.0.0.0.app
└── YourPublisher_YourExtension_1.0.0.0.app
```

**Key Points:**

1. **Automatic download** - VS Code AL extension downloads dependencies
1. **Shared across projects** - Same cache for all extensions
1. **Version-specific** - Different versions cached separately
1. **Clean when needed** - Delete cache to force re-download

**Troubleshooting:**

- **Missing symbols** → Delete cache, reload VS Code
- **Wrong version** → Check app.json dependencies
- **Compile errors** → Verify dependency versions match

**Reference**: See `docs/articles/AL_PACKAGE_CACHE_STRUCTURE.md`

______________________________________________________________________

## AL Compiler Usage (Command Line & CI/CD)

### Overview

The AL compiler (`alc.exe`) is a critical tool for validating AL code before deployment. This section covers local compilation, CI/CD integration, and best practices.

**CRITICAL**: Always compile AL code before committing to catch errors early.

### Compiler Setup (Local Development Only)

**The AL compiler is NOT included in the repository** because:

- **Large file size** (~300MB) - not suitable for version control
- **Platform-specific** - Windows-only executable
- Each developer downloads and configures locally

#### How to Get the AL Compiler

1. **Install AL Language Extension** in Visual Studio Code:

   - Open VS Code
   - Go to Extensions (Ctrl+Shift+X)
   - Search for "AL Language" (Publisher: Microsoft)
   - Click "Install"

1. **Locate the Compiler** after installation:

   - Windows: `%USERPROFILE%\.vscode\extensions\ms-dynamics-smb.al-*\bin\alc.exe`
   - Example: `C:\Users\YourName\.vscode\extensions\ms-dynamics-smb.al-16.3.2065053\bin\alc.exe`

1. **Add to PATH** (recommended for convenience):

   ```powershell
   # Option A: Add permanently via Environment Variables
   # Windows Settings → System → About → Advanced System Settings → Environment Variables
   # Add: C:\Users\YourName\.vscode\extensions\ms-dynamics-smb.al-VERSION\bin

   # Option B: Add temporarily for current session
   $env:Path += ";C:\Users\YourName\.vscode\extensions\ms-dynamics-smb.al-16.3.2065053\bin"
   ```

**⚠️ IMPORTANT**:

- ❌ Do NOT commit the compiler to the repository
- ❌ Do NOT commit GitHub Copilot files to the repository
- ✅ Each developer sets up their own local compiler
- ✅ Add `copilot-win32-x64/` to `.gitignore` if it exists

### Basic Compilation Command

**Standard compilation:**

```powershell
# Navigate to AL project directory
cd 'C:\Path\To\Project Name\App Name'

# Compile the project (assuming alc.exe is in PATH)
alc.exe /project:. /packagecachepath:.alpackages

# If NOT in PATH, use full path:
& "C:\Users\YourName\.vscode\extensions\ms-dynamics-smb.al-16.3.2065053\bin\alc.exe" /project:. /packagecachepath:.alpackages
```

**Common Options:**

```powershell
# Show all available options
alc.exe /?

# Compile with error log
alc.exe /project:. /packagecachepath:.alpackages /errorlog:errors.txt

# Compile with specific output file
alc.exe /project:. /packagecachepath:.alpackages /out:MyApp.app

# Compile treating warnings as errors
alc.exe /project:. /packagecachepath:.alpackages /warnaserror+

# Compile with custom ruleset
alc.exe /project:. /packagecachepath:.alpackages /ruleset:custom-rules.json

# Parallel compilation (faster on multi-core)
alc.exe /project:. /packagecachepath:.alpackages /parallel+
```

### Compilation Workflow

**1. Before Making Changes:**

```powershell
# Establish baseline - ensure project compiles cleanly
cd 'C:\Path\To\Project Name\App Name'
alc.exe /project:. /packagecachepath:.alpackages
```

**2. After Making Changes:**

```powershell
# Compile to check for errors
alc.exe /project:. /packagecachepath:.alpackages 2>&1

# If errors found, review output and fix them
# Error format: file(line,col): error CODE: message
```

**3. Common Error Codes:**

- **AL0305**: Object name exceeds 30 characters
- **AL0185**: Missing codeunit/object reference
- **AL0132**: Field/method does not exist
- **AL0126**: Wrong number of method arguments
- **AL0135**: Missing required parameter
- **AL0118**: Name does not exist in context

### Interpreting Compiler Output

**Success:**

```
Microsoft (R) AL Compiler version 16.3.31.33499
Copyright (C) Microsoft Corporation. All rights reserved

Compilation started for project 'Your Project' containing '9' files at '10:39:56.677'.

Compilation ended at '10:39:59.828'.
```

**Failure:**

```
Compilation started for project 'Your Project' containing '9' files at '10:39:56.677'.

test\MyFile.Codeunit.al(205,22): error AL0185: Codeunit 'MyCodeunit' is missing
test\MyFile.Codeunit.al(1,16): error AL0305: Object name exceeds 30 characters

Compilation ended at '10:39:59.828'.
```

**Exit Codes:**

- `0` = Success (no errors)
- `1` = Compilation failed (errors found)

### Pre-Commit Checklist

**ALWAYS run compiler before committing:**

```powershell
# Quick compilation check script
$env:Path += ";C:\Users\YOURNAME\.vscode\extensions\ms-dynamics-smb.al-16.3.2065053\bin"
cd 'C:\Path\To\Project Name\App Name'

Write-Host "=== Compiling AL Project ===" -ForegroundColor Cyan
alc.exe /project:. /packagecachepath:.alpackages 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ Compilation successful! Safe to commit." -ForegroundColor Green
} else {
    Write-Host "`n❌ Compilation failed! Fix errors before committing." -ForegroundColor Red
}
```

### Troubleshooting Compilation Issues

**Problem**: "error AL1049: A project without a manifest must have the /out option specified"

- **Solution**: Ensure you're in the project directory (where `app.json` is located)

**Problem**: Missing dependencies/symbols

- **Solution**: Check `.alpackages` folder exists and contains required symbol files
- Download symbols if needed from BC Docker container or BC Server

**Problem**: Slow compilation

- **Solution**: Use `/parallel+` option for faster multi-threaded compilation

**Problem**: Too many warnings cluttering output

- **Solution**: Use `/errorsonlyinconsole` to show only errors in console

### Best Practices

1. **Compile before committing** - Always ensure code compiles without errors
1. **Use parallel compilation** - Add `/parallel+` for faster builds on multi-core systems
1. **Log errors to file** - Use `/errorlog:errors.txt` for complex issues
1. **Enable all analyzers** - Catch issues early with CodeCop, AppSourceCop, UICop
1. **Treat warnings as errors in CI/CD** - Use `/warnaserror+` in automated pipelines
1. **Keep symbol packages updated** - Ensure `.alpackages` contains latest symbols

### Using AL Compiler in GitHub Actions (CI/CD)

**CRITICAL**: For CI/CD pipelines, you must download the compiler during workflow execution.

#### Recommended Approach: Use BCContainerHelper

**Option 1: Use BCContainerHelper PowerShell Module (RECOMMENDED)**

This is the official Microsoft-supported way to get BC tools including the compiler.

**Pros:**

- ✅ Official Microsoft solution
- ✅ No licensing concerns
- ✅ Automatically gets correct BC version
- ✅ Supports all BC versions and platforms

**Cons:**

- ❌ Requires download on every run (~2-3 minutes first time)
- ❌ Needs internet access
- ✅ Can be cached to speed up subsequent runs

**Example GitHub Actions Workflow:**

```yaml
name: AL Compilation Check

on:
  push:
    branches: [ main, develop, feature/** ]
  pull_request:
    branches: [ main, develop ]

jobs:
  compile:
    name: Compile AL Project
    runs-on: windows-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Setup BCContainerHelper
        shell: pwsh
        run: |
          Install-Module BCContainerHelper -Force -AllowClobber
          Import-Module BCContainerHelper
      
      - name: Download AL Compiler
        shell: pwsh
        run: |
          # Download compiler from BC artifacts
          $artifactUrl = Get-BCArtifactUrl -type Sandbox -country w1 -select Latest
          Download-Artifacts -artifactUrl $artifactUrl -includePlatform
          
          # Extract and add to PATH
          $compilerPath = "C:\bcartifacts\sandbox\platform\compiler"
          Write-Host "Compiler location: $compilerPath"
          echo "$compilerPath" >> $env:GITHUB_PATH
      
      - name: Compile Project
        shell: pwsh
        run: |
          cd 'Your App Name'
          
          Write-Host "=== Compiling AL Project ===" -ForegroundColor Cyan
          alc.exe /project:. /packagecachepath:.alpackages /warnaserror+ 2>&1
          
          if ($LASTEXITCODE -ne 0) {
            Write-Host "❌ Compilation failed!" -ForegroundColor Red
            exit 1
          }
          Write-Host "✅ Compilation successful!" -ForegroundColor Green
      
      - name: Upload compilation errors (if any)
        if: failure()
        uses: actions/upload-artifact@v4
        with:
          name: compilation-errors
          path: |
            Your App Name/errors.txt
          if-no-files-found: ignore
```

#### Advanced: Compile with Error Logging

```yaml
      - name: Compile with error logging
        shell: pwsh
        run: |
          cd 'Your App Name'
          
          # Compile and capture output
          alc.exe /project:. /packagecachepath:.alpackages /errorlog:errors.txt /warnaserror+ 2>&1 | Tee-Object -Variable output
          
          # Check exit code
          if ($LASTEXITCODE -ne 0) {
            Write-Host "❌ Compilation failed with errors:" -ForegroundColor Red
            if (Test-Path errors.txt) {
              Get-Content errors.txt
            }
            exit 1
          }
```

#### Multi-Project Compilation Workflow

```yaml
name: Compile All AL Projects

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  compile:
    name: Compile AL Projects
    runs-on: windows-latest
    
    strategy:
      fail-fast: false
      matrix:
        project:
          - name: Main App
            path: Your App Name
          - name: Test App
            path: Your App Name.Test
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Compile ${{ matrix.project.name }}
        shell: pwsh
        run: |
          cd '${{ matrix.project.path }}'
          
          Write-Host "=== Compiling ${{ matrix.project.name }} ===" -ForegroundColor Cyan
          alc.exe /project:. /packagecachepath:.alpackages /parallel+ /warnaserror+ 2>&1
          
          if ($LASTEXITCODE -ne 0) {
            Write-Host "❌ ${{ matrix.project.name }} compilation failed!" -ForegroundColor Red
            exit 1
          }
          Write-Host "✅ ${{ matrix.project.name }} compiled successfully!" -ForegroundColor Green
```

#### Best Practices for CI/CD Compilation

1. **Run on every PR and push** - Catch compilation errors early
1. **Fail fast** - Stop workflow immediately on compilation failure
1. **Use parallel compilation** - Add `/parallel+` for faster CI builds
1. **Treat warnings as errors** - Use `/warnaserror+` to enforce quality
1. **Cache .alpackages** - Speed up builds by caching symbol packages
1. **Matrix builds** - Compile multiple projects in parallel
1. **Save artifacts** - Upload error logs and .app files for debugging

#### Caching Symbol Packages (Optional Optimization)

```yaml
      - name: Cache AL packages
        uses: actions/cache@v4
        with:
          path: |
            Your App Name/.alpackages
            Your App Name.Test/.alpackages
          key: ${{ runner.os }}-alpackages-${{ hashFiles('**/app.json') }}
          restore-keys: |
            ${{ runner.os }}-alpackages-
```

### Important Considerations

**Local Development:**

- ✅ Compiler is installed locally via AL Language extension
- ✅ Each developer has their own compiler setup
- ❌ Do NOT commit compiler binaries to repository (~300MB)

**Licensing:**

- AL compiler is included with AL Language extension for VS Code (free)
- Licensed for use with Business Central development
- No redistribution needed - developers install extension themselves

**Security:**

- Pin workflow actions to specific versions (e.g., `actions/checkout@v4`)
- Use GitHub's code scanning for security vulnerabilities
- Keep AL Language extension updated for latest security patches

______________________________________________________________________

## 🤖 GitHub Copilot CLI Setup (Optional but Recommended)
