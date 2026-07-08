# Universal Reusable Patterns Guide

**For extensible architectures and complex workflows**

**Referenced From**: `.github/copilot-instructions.md` - Universal Reusable Patterns section

______________________________________________________________________

## 📋 Overview

This guide contains **universal software patterns** extracted from real-world projects. These patterns are **language-agnostic** and can be applied across Java, C#, TypeScript, Python, Go, Kotlin, Swift, Rust, AL Language, and more.

**Purpose**:

- Provide proven, reusable architectural patterns
- Enable rapid pattern discovery during development
- Guide extensibility decisions with concrete examples
- Maintain project knowledge across implementations

**Pattern Quality Criteria** (only patterns meeting ALL criteria are included):

- ✅ **Universal**: Applies to 3+ languages
- ✅ **Proven**: Used in real production code
- ✅ **Reusable**: Solves recurring problem
- ✅ **Well-documented**: Code + explanation + examples
- ✅ **Practical**: Not just academic theory

______________________________________________________________________

## 🗂️ Table of Contents

1. [Quick Reference](#quick-reference)
1. [Pattern 1: Interface Composition](#pattern-1-interface-composition)
1. [Pattern Extraction Process](#pattern-extraction-process)
1. [Future Patterns](#future-patterns)
1. [Related Resources](#related-resources)

______________________________________________________________________

## Quick Reference

**When to use which pattern** (one-minute lookup)

### Interface Composition Pattern

**Problem**: Multi-phase workflow, need partner customization\
**Solution**: One class implements multiple interfaces\
**Languages**: All (Java, C#, TypeScript, Python, Go, Kotlin, Swift, Rust, AL Language)\
**Complexity**: LOW → MEDIUM\
**When**: Workflow phases, extensible strategies, plugin systems\
**Not When**: Unrelated interfaces, simple workflows, no customization needed\
**Example**: Document posting (validate → post → finalize)

**Quick Code Pattern**:

```
// Define phase interfaces
interface IValidator { validate(): boolean; }
interface IProcessor { process(): boolean; }
interface IFinalizer { finalize(): boolean; }

// Strategy implements ALL
class StandardStrategy implements IValidator, IProcessor, IFinalizer {
    validate() { /* ... */ }
    process() { /* ... */ }
    finalize() { /* ... */ }
}

// Orchestrator uses strategy
strategy = registry.get("Standard");
if (strategy.validate() && strategy.process()) {
    strategy.finalize();
}
```

### Pattern Selection Flowchart

```
Need extensible system?
  ↓ Yes
Multiple distinct phases?
  ↓ Yes
Partners customize phases?
  ↓ Yes
→ Interface Composition Pattern

Need data transformation?
  ↓ Yes
Pipeline of steps?
  ↓ Yes
→ [Future: Pipeline Pattern]

Need event handling?
  ↓ Yes
Multiple subscribers?
  ↓ Yes
→ [Future: Observer/Publisher Pattern]

Need object creation flexibility?
  ↓ Yes
Complex construction logic?
  ↓ Yes
→ [Future: Factory/Builder Pattern]
```

______________________________________________________________________

## Pattern 1: Interface Composition

**Extracted From**: BE-terna Retail BC 27 modernization (Phase 3.3)\
**Language Agnostic**: Java, C#, TypeScript, Go, Python, Kotlin, Swift, Rust, AL Language\
**Last Updated**: February 3, 2026

### Core Principle

**One class can implement multiple interfaces to create unified strategies.**

This enables:

- ✅ Complete workflow control in one place
- ✅ Partner/plugin extensibility
- ✅ Clean architecture
- ✅ Testable in isolation

### The Pattern (Language-Agnostic)

#### Problem

You have a multi-phase workflow (e.g., document processing):

1. Validation
1. Data processing
1. Business logic execution
1. Persistence
1. Notification

**Challenge**: Let partners customize ANY piece independently.

#### Solution: Strategy Pattern + Multiple Interfaces

```
┌─────────────────────────────────────────┐
│         Orchestrator                    │
│  (workflow coordinator)                 │
└─────────────────────────────────────────┘
           ↓ (gets strategy from config)
┌─────────────────────────────────────────┐
│      Strategy Registry/Enum             │
│  "Standard" → StandardStrategy          │
│  "Custom"   → CustomStrategy            │
└─────────────────────────────────────────┘
           ↓ (casts to all interfaces)
┌─────────────────────────────────────────┐
│    StandardStrategy implements:         │
│    - IValidator                         │
│    - IProcessor                         │
│    - IBusinessLogic                     │
│    - IPersister                         │
│    - INotifier                          │
│                                         │
│    (all logic in ONE class ~2500 lines) │
└─────────────────────────────────────────┘
```

### Implementation Examples

#### Java

```java
// Step 1: Define interfaces
public interface Validator {
    boolean validate(Context ctx);
}

public interface Processor {
    boolean process(Context ctx);
}

public interface BusinessLogic {
    boolean execute(Context ctx);
}

// Step 2: Strategy implements ALL interfaces
public class StandardStrategy implements 
    Validator, 
    Processor, 
    BusinessLogic {
    
    @Override
    public boolean validate(Context ctx) {
        // Validation logic
        return true;
    }
    
    @Override
    public boolean process(Context ctx) {
        // Processing logic
        return true;
    }
    
    @Override
    public boolean execute(Context ctx) {
        // Business logic
        return true;
    }
}

// Step 3: Registry for strategy selection
public enum StrategyType {
    STANDARD,
    CUSTOM
}

public class StrategyRegistry {
    private static final Map<StrategyType, Object> strategies = new HashMap<>();
    
    static {
        strategies.put(StrategyType.STANDARD, new StandardStrategy());
        strategies.put(StrategyType.CUSTOM, new CustomStrategy());
    }
    
    public static Object getStrategy(StrategyType type) {
        return strategies.get(type);
    }
}

// Step 4: Orchestrator uses strategy
public class DocumentOrchestrator {
    public void processDocument(Document doc, StrategyType strategyType) {
        Object strategy = StrategyRegistry.getStrategy(strategyType);
        
        Context ctx = new Context(doc);
        
        if (((Validator) strategy).validate(ctx)) {
            ((Processor) strategy).process(ctx);
            ((BusinessLogic) strategy).execute(ctx);
        }
    }
}
```

#### C\#

```csharp
// Step 1: Define interfaces
public interface IValidator
{
    bool Validate(Context ctx);
}

public interface IProcessor
{
    bool Process(Context ctx);
}

public interface IBusinessLogic
{
    bool Execute(Context ctx);
}

// Step 2: Strategy implements ALL interfaces
public class StandardStrategy : IValidator, IProcessor, IBusinessLogic
{
    public bool Validate(Context ctx)
    {
        // Validation logic
        return true;
    }
    
    public bool Process(Context ctx)
    {
        // Processing logic
        return true;
    }
    
    public bool Execute(Context ctx)
    {
        // Business logic
        return true;
    }
}

// Step 3: Registry for strategy selection
public enum StrategyType
{
    Standard,
    Custom
}

public static class StrategyRegistry
{
    private static readonly Dictionary<StrategyType, object> Strategies = new()
    {
        { StrategyType.Standard, new StandardStrategy() },
        { StrategyType.Custom, new CustomStrategy() }
    };
    
    public static object GetStrategy(StrategyType type)
    {
        return Strategies[type];
    }
}

// Step 4: Orchestrator uses strategy
public class DocumentOrchestrator
{
    public void ProcessDocument(Document doc, StrategyType strategyType)
    {
        var strategy = StrategyRegistry.GetStrategy(strategyType);
        var ctx = new Context(doc);
        
        if (((IValidator)strategy).Validate(ctx))
        {
            ((IProcessor)strategy).Process(ctx);
            ((IBusinessLogic)strategy).Execute(ctx);
        }
    }
}
```

#### TypeScript

```typescript
// Step 1: Define interfaces
interface IValidator {
    validate(ctx: Context): boolean;
}

interface IProcessor {
    process(ctx: Context): boolean;
}

interface IBusinessLogic {
    execute(ctx: Context): boolean;
}

// Step 2: Strategy implements ALL interfaces
class StandardStrategy implements IValidator, IProcessor, IBusinessLogic {
    validate(ctx: Context): boolean {
        // Validation logic
        return true;
    }
    
    process(ctx: Context): boolean {
        // Processing logic
        return true;
    }
    
    execute(ctx: Context): boolean {
        // Business logic
        return true;
    }
}

// Step 3: Registry for strategy selection
enum StrategyType {
    Standard = "Standard",
    Custom = "Custom"
}

class StrategyRegistry {
    private static strategies: Map<StrategyType, any> = new Map([
        [StrategyType.Standard, new StandardStrategy()],
        [StrategyType.Custom, new CustomStrategy()]
    ]);
    
    static getStrategy(type: StrategyType): any {
        return this.strategies.get(type);
    }
}

// Step 4: Orchestrator uses strategy
class DocumentOrchestrator {
    processDocument(doc: Document, strategyType: StrategyType): void {
        const strategy = StrategyRegistry.getStrategy(strategyType);
        const ctx = new Context(doc);
        
        if ((strategy as IValidator).validate(ctx)) {
            (strategy as IProcessor).process(ctx);
            (strategy as IBusinessLogic).execute(ctx);
        }
    }
}
```

#### Python

```python
from typing import Protocol
from abc import ABC, abstractmethod

# Step 1: Define interfaces (using Protocol for structural typing)
class Validator(Protocol):
    def validate(self, ctx: Context) -> bool:
        ...

class Processor(Protocol):
    def process(self, ctx: Context) -> bool:
        ...

class BusinessLogic(Protocol):
    def execute(self, ctx: Context) -> bool:
        ...

# Step 2: Strategy implements ALL interfaces
class StandardStrategy:
    """Implements Validator, Processor, BusinessLogic protocols"""
    
    def validate(self, ctx: Context) -> bool:
        # Validation logic
        return True
    
    def process(self, ctx: Context) -> bool:
        # Processing logic
        return True
    
    def execute(self, ctx: Context) -> bool:
        # Business logic
        return True

# Step 3: Registry for strategy selection
from enum import Enum

class StrategyType(Enum):
    STANDARD = "standard"
    CUSTOM = "custom"

class StrategyRegistry:
    _strategies = {
        StrategyType.STANDARD: StandardStrategy(),
        StrategyType.CUSTOM: CustomStrategy()
    }
    
    @classmethod
    def get_strategy(cls, strategy_type: StrategyType):
        return cls._strategies[strategy_type]

# Step 4: Orchestrator uses strategy
class DocumentOrchestrator:
    def process_document(self, doc: Document, strategy_type: StrategyType) -> None:
        strategy = StrategyRegistry.get_strategy(strategy_type)
        ctx = Context(doc)
        
        if strategy.validate(ctx):
            strategy.process(ctx)
            strategy.execute(ctx)
```

#### AL Language (Business Central)

```al
// Step 1: Define interfaces
interface "IDocument Validator"
{
    procedure ValidateDocument(var DocumentHeader: Record "Document Header"): Boolean;
}

interface "IDocument Processor"
{
    procedure ProcessDocument(var DocumentHeader: Record "Document Header"): Boolean;
}

interface "IDocument Finalizer"
{
    procedure FinalizeDocument(var DocumentHeader: Record "Document Header"): Boolean;
}

// Step 2: Strategy implements ALL interfaces
codeunit 50100 "Standard Document Strategy" implements 
    "IDocument Validator",
    "IDocument Processor", 
    "IDocument Finalizer"
{
    procedure ValidateDocument(var DocumentHeader: Record "Document Header"): Boolean
    begin
        // Validation logic
        exit(true);
    end;
    
    procedure ProcessDocument(var DocumentHeader: Record "Document Header"): Boolean
    begin
        // Processing logic
        exit(true);
    end;
    
    procedure FinalizeDocument(var DocumentHeader: Record "Document Header"): Boolean
    begin
        // Finalization logic
        exit(true);
    end;
}

// Step 3: Enum for strategy selection
enum 50100 "Document Strategy Type"
{
    Extensible = true;
    
    value(0; Standard)
    {
        Implementation = "IDocument Validator" = "Standard Document Strategy",
                         "IDocument Processor" = "Standard Document Strategy",
                         "IDocument Finalizer" = "Standard Document Strategy";
    }
    
    value(1; Custom)
    {
        Implementation = "IDocument Validator" = "Custom Document Strategy",
                         "IDocument Processor" = "Custom Document Strategy",
                         "IDocument Finalizer" = "Custom Document Strategy";
    }
}

// Step 4: Orchestrator uses strategy
codeunit 50101 "Document Orchestrator"
{
    procedure ProcessDocument(var DocumentHeader: Record "Document Header"; StrategyType: Enum "Document Strategy Type")
    var
        Validator: Interface "IDocument Validator";
        Processor: Interface "IDocument Processor";
        Finalizer: Interface "IDocument Finalizer";
    begin
        Validator := StrategyType;
        Processor := StrategyType;
        Finalizer := StrategyType;
        
        if Validator.ValidateDocument(DocumentHeader) then begin
            Processor.ProcessDocument(DocumentHeader);
            Finalizer.FinalizeDocument(DocumentHeader);
        end;
    end;
}
```

### When to Use Interface Composition

✅ **Use when:**

- Multi-phase workflow (3+ distinct steps)
- Partners/plugins need to customize phases
- Want single configuration point (strategy selection)
- Need testability and isolation
- Clear workflow boundaries
- Moderate to high complexity justified

❌ **Don't use when:**

- Simple single-step process
- No customization needed
- Unrelated behaviors grouped together
- Over-engineering simple problem
- Performance-critical tight loops

### Benefits

1. **Unified Configuration**: One setting controls entire workflow
1. **Complete Control**: Partners override all or some phases
1. **Testability**: Each interface tested independently
1. **Discoverability**: IDE shows all phases in one class
1. **Type Safety**: Compiler ensures all phases implemented
1. **Flexibility**: Mix default and custom phases via Composite pattern

### Trade-offs

**Pros:**

- Clean separation of concerns
- Easy to add new strategies
- Type-safe and compile-time checked
- Simple orchestration code

**Cons:**

- Large strategy classes (can be 1000+ lines)
- Multiple interface casts in orchestrator
- Requires understanding of pattern
- May be overkill for simple workflows

### Composite Pattern for Partial Overrides

**Advanced**: Partners can override just one phase using Composite pattern:

```java
public class PartialCustomStrategy implements Validator, Processor, BusinessLogic {
    private final StandardStrategy standard = new StandardStrategy();
    
    @Override
    public boolean validate(Context ctx) {
        // Custom validation
        return ctx.isValid();
    }
    
    @Override
    public boolean process(Context ctx) {
        // Delegate to standard
        return standard.process(ctx);
    }
    
    @Override
    public boolean execute(Context ctx) {
        // Delegate to standard
        return standard.execute(ctx);
    }
}
```

### Real-World Example: Document Posting

**Scenario**: Sales invoice posting in retail system

**Phases**:

1. `IValidator` - Validate customer, inventory, prices
1. `ICalculator` - Calculate totals, discounts, taxes
1. `IPoster` - Post to general ledger
1. `IInventoryManager` - Update stock levels
1. `INotifier` - Send confirmations

**Strategy Classes**:

- `StandardSalesStrategy` - Default behavior
- `WholesaleSalesStrategy` - B2B discounts, different GL accounts
- `ConsignmentSalesStrategy` - Special inventory handling
- `InternationalSalesStrategy` - Currency conversion, customs

**Configuration**:

```al
Customer.Get('CUST001');
StrategyType := Customer."Sales Strategy"; // Standard/Wholesale/Consignment/International
InvoiceOrchestrator.PostInvoice(Invoice, StrategyType);
```

______________________________________________________________________

## Pattern Extraction Process

**How to extract new patterns from your projects**

### Extraction Workflow

1. **Encounter pattern** in real project (e.g., BC 27 posting interfaces)
1. **Document specifics** (language-specific version with project details)
1. **Generalize pattern** (remove project-specific elements)
1. **Validate universality** (ensure applies to 3+ languages)
1. **Extract to this guide** (add section with examples)
1. **Reference from copilot instructions**

### Pattern Quality Checklist

Before adding a pattern to this guide, verify it meets ALL criteria:

- [ ] **Universal**: Can be implemented in Java, C#, TypeScript, Python, and 2+ other languages
- [ ] **Proven**: Used in at least one real production codebase
- [ ] **Reusable**: Solves problem encountered in multiple projects
- [ ] **Well-documented**: Includes problem, solution, examples, when to use/not use
- [ ] **Practical**: Provides real value, not just academic interest
- [ ] **Maintains balance**: Doesn't add excessive complexity for simple problems

### What NOT to Extract

❌ **Don't extract**:

- Language-specific tricks (not universal)
- One-off solutions (not recurring)
- Trivial patterns (not worth documenting)
- Academic patterns without real-world validation
- Patterns that are just "standard practice" in all languages

### Maintenance

- **Update when improved**: New insights from other projects
- **Version patterns**: Note "Last Updated" and "Extracted From"
- **Keep examples fresh**: Update to modern language versions
- **Deprecate if superseded**: Mark obsolete patterns clearly

______________________________________________________________________

## Future Patterns

**Candidates for extraction** (add when proven in 2-3+ projects):

### Error Handling with Context Pattern

**Problem**: Need rich error information with context\
**Solution**: ErrorInfo/Result pattern with structured errors\
**Status**: Consider extracting from BC 27 ErrorInfo pattern

### RBAC Permission Checking Pattern

**Problem**: Consistent permission validation across operations\
**Solution**: Universal permission check pattern at method entry\
**Status**: Consider extracting from SECURITY_GUIDE.md

### Testing Patterns (AAA Structure)

**Problem**: Consistent test structure and mock strategies\
**Solution**: Arrange-Act-Assert with universal mock patterns\
**Status**: Consider extracting from TEST_FRAMEWORK_LEARNINGS.md

### Localization Pattern

**Problem**: Multi-language support across platforms\
**Solution**: tr() functions, Labels, resource files\
**Status**: Consider extracting from LOCALIZATION_GUIDE.md

### Audit Logging Pattern

**Problem**: Track changes with before/after snapshots\
**Solution**: Universal audit logging with structured data\
**Status**: Needs validation in multiple projects

______________________________________________________________________

## Related Resources

### This Guide's Relationship to Other Patterns

**This guide is NOT**:

- A copy of Gang of Four design patterns
- A replacement for domain-specific guides
- Language-specific best practices

**This guide IS**:

- Your personal pattern library from real projects
- Language-agnostic (works across all major languages)
- Focused on architectural/structural patterns
- Proven in production codebases

### Connection to Other Guides

- **Architecture Guide** (`docs/domains/ARCHITECTURE_GUIDE.md`): General architecture patterns (Layered, Clean, MVC, etc.)
- **Domain Guides** (`docs/domains/`): Domain-specific patterns (security, testing, localization)
- **Language Guides** (`docs/languages/`): Language-specific idioms and best practices

### Pattern Sources

**Inspiration from**:

- Gang of Four (Design Patterns)
- Martin Fowler (Refactoring, Patterns of Enterprise Application Architecture)
- Microsoft Architecture Patterns
- Your own project experiences!

### How Copilot Uses This Guide

**Pattern Discovery Flow**:

1. Developer describes problem (e.g., "extensible workflow")
1. Copilot matches keywords to pattern (e.g., "workflow + extensibility" → Interface Composition)
1. Copilot suggests this guide with specific section link
1. Developer reads full pattern documentation
1. Copilot implements using pattern structure

**Proactive Suggestions**: Copilot references patterns during architecture discussions, code reviews, and design decisions.

______________________________________________________________________

## Common Questions

**Q: When should I use Interface Composition vs simple inheritance?**\
A: Use Interface Composition when you need:

- Partners to customize multiple independent phases
- Clean separation of concerns
- Ability to test phases in isolation
- Single configuration point for strategy selection

Use simple inheritance when:

- You only need to override one behavior
- There's a clear "is-a" relationship
- No need for mixing behaviors

**Q: Can I mix patterns?**\
A: Yes! Patterns often work together:

- Interface Composition + Factory (for strategy creation)
- Interface Composition + Composite (for partial overrides)
- Observer + Interface Composition (for event-driven phases)

**Q: How do I know which pattern to use?**\
A: Follow the Quick Reference flowchart at the top of this guide, or:

1. Identify your core problem (workflow? object creation? event handling?)
1. Check pattern "When to use" criteria
1. Read full pattern documentation
1. Discuss with team/Copilot

______________________________________________________________________

## Anti-Patterns to Avoid

❌ **Don't** force patterns where they don't fit\
❌ **Don't** over-engineer simple problems\
❌ **Don't** use patterns without understanding them\
❌ **Don't** mix too many patterns (keep it simple)\
❌ **Don't** create "God objects" that do everything

✅ **Do** start simple, add patterns when needed\
✅ **Do** understand the trade-offs\
✅ **Do** document why you chose a pattern\
✅ **Do** refactor towards patterns as code evolves\
✅ **Do** validate patterns solve real problems

______________________________________________________________________

**Last Updated**: February 3, 2026\
**Pattern Count**: 1 (Interface Composition)\
**Next Pattern**: TBD based on next project learnings

**Maintainers**: Add patterns when discovered, validate before adding, keep examples fresh.
