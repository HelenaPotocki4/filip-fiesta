# Modern Development Patterns Guide

**Last Updated**: 2026-02-10\
**Status**: Active Reference\
**Audience**: All developers working on multi-language projects

______________________________________________________________________

## Overview

This guide covers universal modern development patterns that apply across multiple programming languages. These patterns emphasize type safety, compile-time checking, code quality enforcement, and proper text management for localization.

**Key Principles**:

- Prefer compile-time checking over runtime patterns
- Use static analysis tools to enforce standards
- Externalize all user-facing text for localization
- Follow language-specific best practices while maintaining universal principles

______________________________________________________________________

## Table of Contents

1. [Type Safety & Extensibility](#type-safety--extensibility)
1. [Code Quality Analyzers](#code-quality-analyzers)
1. [Text Management & Localization](#text-management--localization)
1. [Related Resources](#related-resources)

______________________________________________________________________

## Type Safety & Extensibility

### Universal Principle

**Always prefer type-safe, compile-time checked patterns over runtime patterns.**

Modern languages provide powerful mechanisms for extensibility through interfaces, protocols, or similar constructs. These provide compile-time safety, better IDE support, and improved testability compared to runtime patterns like callbacks or events.

### Interfaces vs Runtime Dispatching

Modern languages support interfaces/protocols for extensibility. Here's how to implement them across different languages:

#### Python Example (Protocols - Python 3.8+)

```python
from typing import Protocol

# Define interface (Protocol)
class DataProcessor(Protocol):
    def process(self, data: dict) -> bool:
        ...
    
    def validate(self, data: dict) -> bool:
        ...

# Implementations
class StandardProcessor:
    def process(self, data: dict) -> bool:
        # Implementation
        return True
    
    def validate(self, data: dict) -> bool:
        return 'value' in data

class AdvancedProcessor:
    def process(self, data: dict) -> bool:
        # Advanced implementation
        return True
    
    def validate(self, data: dict) -> bool:
        return 'value' in data and 'priority' in data

# Type-safe usage
def process_data(processor: DataProcessor, data: dict) -> bool:
    if processor.validate(data):
        return processor.process(data)
    return False
```

#### C# Example (Interfaces)

```csharp
// Define interface
public interface IDataProcessor
{
    bool Process(Dictionary<string, object> data);
    bool Validate(Dictionary<string, object> data);
}

// Implementations
public class StandardProcessor : IDataProcessor
{
    public bool Process(Dictionary<string, object> data)
    {
        // Implementation
        return true;
    }
    
    public bool Validate(Dictionary<string, object> data)
    {
        return data.ContainsKey("value");
    }
}

public class AdvancedProcessor : IDataProcessor
{
    public bool Process(Dictionary<string, object> data)
    {
        // Advanced implementation
        return true;
    }
    
    public bool Validate(Dictionary<string, object> data)
    {
        return data.ContainsKey("value") && data.ContainsKey("priority");
    }
}

// Type-safe usage
public bool ProcessData(IDataProcessor processor, Dictionary<string, object> data)
{
    if (processor.Validate(data))
    {
        return processor.Process(data);
    }
    return false;
}
```

#### TypeScript Example (Interfaces)

```typescript
// Define interface
interface DataProcessor {
    process(data: Record<string, any>): boolean;
    validate(data: Record<string, any>): boolean;
}

// Implementations
class StandardProcessor implements DataProcessor {
    process(data: Record<string, any>): boolean {
        // Implementation
        return true;
    }
    
    validate(data: Record<string, any>): boolean {
        return 'value' in data;
    }
}

class AdvancedProcessor implements DataProcessor {
    process(data: Record<string, any>): boolean {
        // Advanced implementation
        return true;
    }
    
    validate(data: Record<string, any>): boolean {
        return 'value' in data && 'priority' in data;
    }
}

// Type-safe usage
function processData(processor: DataProcessor, data: Record<string, any>): boolean {
    if (processor.validate(data)) {
        return processor.process(data);
    }
    return false;
}
```

#### AL Language Example (Interfaces + Enums)

```al
// Define interface
interface "IData Processor"
{
    procedure ProcessData(var DataRecord: Record "Data Table"): Boolean;
    procedure ValidateData(var DataRecord: Record "Data Table"): Boolean;
}

// Implementations
codeunit 50101 "Standard Data Processor" implements "IData Processor"
{
    procedure ProcessData(var DataRecord: Record "Data Table"): Boolean
    begin
        DataRecord.Status := DataRecord.Status::Processed;
        DataRecord.Modify(true);
        exit(true);
    end;
    
    procedure ValidateData(var DataRecord: Record "Data Table"): Boolean
    begin
        exit(DataRecord."Data Value" <> '');
    end;
}

// Enum for extensibility (allows other extensions to add processors)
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

// Type-safe usage
procedure ProcessDataWithType(var DataRecord: Record "Data Table"; ProcessorType: Enum "Data Processor Type"): Boolean
var
    Processor: Interface "IData Processor";
begin
    Processor := ProcessorType;
    if Processor.ValidateData(DataRecord) then
        exit(Processor.ProcessData(DataRecord));
    exit(false);
end;
```

### Why Interfaces/Protocols are Better

✅ **Compile-time safety** - Catch errors during development\
✅ **IDE support** - Autocomplete, refactoring, find usages\
✅ **Testability** - Easy to mock/stub for testing\
✅ **Discoverability** - Easy to find all implementations\
✅ **Extensibility** - New implementations without modifying existing code\
✅ **Documentation** - Interface defines contract clearly

### When to Use Runtime Patterns (Events/Callbacks)

❌ For new extensibility points (use interfaces instead)\
✅ When integrating with legacy code that uses callbacks\
✅ When multiple independent listeners need same notification\
✅ For fire-and-forget notification patterns\
✅ When interface would create circular dependencies

______________________________________________________________________

## Code Quality Analyzers

### Overview

Modern development uses static analysis tools to enforce coding standards, detect potential bugs, and maintain code quality. Each language ecosystem has its own set of analyzers that should be configured and used consistently.

### Language-Specific Analyzers

#### Python

- **pylint** - Comprehensive Python linter for code quality
- **flake8** - Style guide enforcement (PEP 8 compliance)
- **mypy** - Static type checker for type hints
- **bandit** - Security issue scanner
- **black** - Opinionated code formatter

**Configuration Example (pyproject.toml)**:

```toml
[tool.pylint]
max-line-length = 100
disable = ["C0111", "C0103"]

[tool.mypy]
strict = true
warn_return_any = true

[tool.black]
line-length = 100
target-version = ['py310']
```

#### C#/.NET

- **Roslyn Analyzers** - Built-in code analyzers
- **StyleCop** - Style and consistency rules
- **FxCop/Code Analysis** - Best practices and security
- **SonarAnalyzer** - Code quality and security

**Configuration Example (.editorconfig)**:

```ini
[*.cs]
# Code style rules
dotnet_diagnostic.CA1001.severity = error
dotnet_diagnostic.CA2007.severity = warning

# Style preferences
csharp_prefer_braces = true:warning
csharp_prefer_simple_using_statement = true:suggestion
```

#### JavaScript/TypeScript

- **ESLint** - Pluggable linter for JavaScript/TypeScript
- **TSLint** - TypeScript-specific (deprecated, use ESLint)
- **Prettier** - Code formatter
- **SonarJS** - Code quality and bug detection

**Configuration Example (.eslintrc.json)**:

```json
{
  "extends": ["eslint:recommended", "plugin:@typescript-eslint/recommended"],
  "rules": {
    "no-unused-vars": "error",
    "@typescript-eslint/no-explicit-any": "warn",
    "prefer-const": "error"
  }
}
```

#### Java

- **Checkstyle** - Coding standards enforcement
- **PMD** - Code quality and potential bugs
- **SpotBugs** - Bug pattern detection
- **SonarQube** - Comprehensive analysis platform

**Configuration Example (checkstyle.xml)**:

```xml
<?xml version="1.0"?>
<!DOCTYPE module PUBLIC
    "-//Checkstyle//DTD Checkstyle Configuration 1.3//EN"
    "https://checkstyle.org/dtds/configuration_1_3.dtd">
<module name="Checker">
    <module name="TreeWalker">
        <module name="NeedBraces"/>
        <module name="EmptyBlock"/>
    </module>
</module>
```

#### AL Language

- **Compiler (AL prefix)** - Core language rules
- **CodeCop (CA prefix)** - Best practices
- **AppSourceCop (AS prefix)** - AppSource compliance
- **UICop (AW prefix)** - UI design rules
- **PerTenantExtensionCop (PTE prefix)** - Extension compatibility

**Configuration Example (settings.json)**:

```json
{
  "al.codeAnalyzers": [
    "${CodeCop}",
    "${UICop}",
    "${PerTenantExtensionCop}"
  ],
  "al.enableCodeAnalysis": true,
  "al.ruleSetPath": "./.vscode/ruleset.json"
}
```

**📚 See [AL Language Guide](../languages/AL_LANGUAGE_GUIDE.md) for complete AL analyzer reference**

### Best Practices for Analyzer Configuration

1. **Enable analyzers in CI/CD** - Fail builds on violations
1. **Configure consistently** - Same rules for all team members
1. **Start strict** - Easier to relax rules than to tighten later
1. **Document exceptions** - Explain any disabled rules
1. **Update regularly** - Keep analyzer versions current
1. **IDE integration** - Configure IDE to show violations in real-time

### Gradual Adoption Strategy

If adding analyzers to existing projects:

1. **Baseline current state** - Document existing violations
1. **Fix critical issues first** - Security and bugs
1. **Enable incrementally** - Add rules gradually
1. **Prevent new violations** - Fail CI on new issues
1. **Clean up legacy code** - Address old violations over time

______________________________________________________________________

## Text Management & Localization

### Universal Principle

**ALL user-facing text must be externalized for localization.**

This applies to every message, label, error text, or UI string that a user might see. Technical constants (API endpoints, error codes) should remain in code but be clearly marked as non-translatable.

### Common Mistakes

❌ **Hardcoding strings in code**: `Error("Document not found")`\
❌ **String concatenation**: `"Hello " + userName + "!"`\
❌ **Mixing code and UI text**: `if (status == "active")`

### Best Practices

✅ **Use localization system**: `tr("errors.document_not_found")`\
✅ **Parameterized messages**: `tr("greetings.hello", name=userName)`\
✅ **Enums for status**: `if (status == Status.ACTIVE)`\
✅ **Technical strings separate**: `API_ENDPOINT = "https://api.example.com"` (not translated)

### Language-Specific Implementation

#### Python Example (using babel)

```python
from flask_babel import gettext as _

# ❌ WRONG - Hardcoded
error_message = "Document not found"

# ✅ CORRECT - Localized
error_message = _("Document not found")
greeting = _("Hello %(name)s!", name=user_name)
```

#### C# Example (using ResourceManager)

```csharp
// ❌ WRONG - Hardcoded
string errorMessage = "Document not found";

// ✅ CORRECT - Localized
string errorMessage = Resources.DocumentNotFound;
string greeting = string.Format(Resources.HelloUser, userName);
```

#### JavaScript Example (using i18next)

```javascript
// ❌ WRONG - Hardcoded
const errorMessage = "Document not found";

// ✅ CORRECT - Localized
const errorMessage = i18n.t('errors.documentNotFound');
const greeting = i18n.t('greetings.hello', { name: userName });
```

#### AL Language Example (using Labels)

```al
// ❌ WRONG - Hardcoded (NEVER acceptable in AL)
Error('Document not found');
Message('Hello ' + UserName);

// ✅ CORRECT - Labels (MANDATORY in AL)
var
    DocumentNotFoundErr: Label 'Document not found';
    HelloUserMsg: Label 'Hello %1', Comment = '%1 = User Name';
begin
    Error(DocumentNotFoundErr);
    Message(HelloUserMsg, UserName);
end;
```

**📚 See [AL Language Guide](../languages/AL_LANGUAGE_GUIDE.md) for complete Labels pattern guide**

### Locked/Non-Translatable Text

Some text should NEVER be translated (technical identifiers, URLs, error codes):

#### AL Language

```al
var
    APIEndpointTxt: Label 'https://api.example.com/v1', Locked = true;
    ErrorCodeTxt: Label 'ERR_INVALID_JSON', Locked = true;
```

#### Python

```python
# Don't translate technical constants
API_ENDPOINT = "https://api.example.com/v1"  # Not using _()
ERROR_CODE_INVALID_JSON = "ERR_INVALID_JSON"  # Not using _()
```

#### C\#

```csharp
// Technical constants - not localized
public const string ApiEndpoint = "https://api.example.com/v1";
public const string ErrorCodeInvalidJson = "ERR_INVALID_JSON";
```

#### TypeScript

```typescript
// Technical constants - not localized
const API_ENDPOINT = "https://api.example.com/v1";
const ERROR_CODE_INVALID_JSON = "ERR_INVALID_JSON";
```

### Localization Checklist

- [ ] All user-visible strings use localization function
- [ ] No hardcoded strings in error messages
- [ ] No hardcoded strings in UI labels
- [ ] Parameterized messages for dynamic content
- [ ] Technical identifiers marked as locked/non-translatable
- [ ] Translation files exist for target languages
- [ ] Comments explain parameter placeholders
- [ ] Regional formatting for dates, numbers, currency

______________________________________________________________________

## Related Resources

### Domain Guides

- **[Localization Guide](LOCALIZATION_GUIDE.md)** - Complete i18n/l10n patterns
- **[Security Guide](SECURITY_GUIDE.md)** - Secure coding practices
- **[Testing Guide](TESTING_GUIDE.md)** - Testing patterns and best practices
- **[Architecture Guide](ARCHITECTURE_GUIDE.md)** - Software architecture patterns
- **[GitHub Actions Guide](GITHUB_ACTIONS_GUIDE.md)** - Workflow permissions and CI/CD patterns

### Language-Specific Guides

- **[AL Language Guide](../languages/AL_LANGUAGE_GUIDE.md)** - Business Central development
- **[Python Guide](../languages/PYTHON_GUIDE.md)** - Python-specific patterns
- **[C# Guide](../languages/CSHARP_GUIDE.md)** - C# and .NET patterns
- **[TypeScript Guide](../languages/TYPESCRIPT_GUIDE.md)** - TypeScript patterns

### Other References

- **[Reusable Patterns Guide](REUSABLE_PATTERNS_GUIDE.md)** - Universal patterns library
- **[Error Handling Guide](ERROR_HANDLING_GUIDE.md)** - Error handling patterns

______________________________________________________________________

## Enums for Constants

> Also referenced from `copilot-instructions.md` → Coding Standards & Best Practices

**ALWAYS use enums instead of string literals for status values and other fixed constants.**

**Generic Principle:**
Magic strings scattered in code are error-prone, not type-safe, and hard to refactor. Use enums or enum-like constructs in your language.

### Python Example

```python
from enum import Enum

class EntityStatus(Enum):
    DRAFT = 'draft'
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    ARCHIVED = 'archived'
    
    @classmethod
    def from_string(cls, value: str) -> 'EntityStatus':
        """Convert string to enum (case-insensitive)."""
        for status in cls:
            if status.value.lower() == value.lower():
                return status
        raise ValueError(f"Invalid status: {value}")

# ✅ CORRECT - Type-safe
entity.status = EntityStatus.ACTIVE.value

# ❌ WRONG - Magic string
entity.status = 'active'
```

### C# Example

```csharp
public enum EntityStatus
{
    Draft,
    Active,
    Inactive,
    Archived
}

// Extension method for string conversion
public static class EntityStatusExtensions
{
    public static EntityStatus ParseStatus(string value)
    {
        return Enum.Parse<EntityStatus>(value, ignoreCase: true);
    }
}

// ✅ CORRECT - Type-safe
entity.Status = EntityStatus.Active;

// ❌ WRONG - Magic string
entity.Status = "Active"; // Compile error if Status is enum type
```

### Java Example

```java
public enum EntityStatus {
    DRAFT("draft"),
    ACTIVE("active"),
    INACTIVE("inactive"),
    ARCHIVED("archived");
    
    private final String value;
    
    EntityStatus(String value) {
        this.value = value;
    }
    
    public String getValue() {
        return value;
    }
    
    public static EntityStatus fromString(String value) {
        for (EntityStatus status : values()) {
            if (status.value.equalsIgnoreCase(value)) {
                return status;
            }
        }
        throw new IllegalArgumentException("Invalid status: " + value);
    }
}

// ✅ CORRECT
entity.setStatus(EntityStatus.ACTIVE);
```

### AL Language Example

```al
enum 50100 "Entity Status"
{
    Extensible = true;
    
    value(0; Draft) { }
    value(1; Active) { }
    value(2; Inactive) { }
    value(3; Archived) { }
}

// Usage in table field
field(10; Status; Enum "Entity Status")
{
    DataClassification = CustomerContent;
}
```

### Benefits of Enums

- ✅ Type safety - Compiler/IDE catches typos
- ✅ Autocomplete - Easier development
- ✅ Validation - Automatic validation of values
- ✅ Documentation - Self-documenting code
- ✅ Refactoring - Change in one place
- ✅ No magic strings scattered in code

### When to Use Enums

- Status values (`'active'`, `'inactive'`, `'draft'`, etc.)
- Types (`'percentage'`, `'fixed_amount'`, etc.)
- Roles (`'admin'`, `'user'`, `'guest'`)
- Any fixed set of string/integer constants
