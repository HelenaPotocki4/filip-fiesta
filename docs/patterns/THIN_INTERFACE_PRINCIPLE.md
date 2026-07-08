# Thin Interface Principle - Agnostic Pattern

**Pattern Type**: Architecture / Interface Design\
**Source**: BE-terna Retail Teachable Moment #17 (Feb 15, 2026)\
**Applies To**: All languages with interfaces (C#, Java, TypeScript, Python protocols, etc.)

______________________________________________________________________

## 🎯 THE PRINCIPLE

**Interfaces should have ONE responsibility. Do not mix concerns.**

**Core Rule**: If interface method does X, it should ONLY do X. Not X + validation. Not X + error handling. Not X + logging. Just X.

______________________________________________________________________

## ❌ ANTI-PATTERN: Rich Interface (Mixing Concerns)

```csharp
// C# example
interface IOrderProcessor {
    bool ProcessOrder(Order order);  // ❌ Validation + Processing + Error handling
}

class OrderProcessor : IOrderProcessor {
    public bool ProcessOrder(Order order) {
        // ❌ MIXING CONCERNS:
        if (!ValidateOrder(order)) return false;  // Validation
        if (!CheckInventory(order)) return false; // Business logic
        if (!PostToDatabase(order)) return false; // Processing
        LogSuccess(order);  // Logging
        return true;  // Error handling via Boolean
    }
}

// Orchestrator
var processor = new OrderProcessor();
if (!processor.ProcessOrder(order)) {  // ❌ Can't tell WHY it failed
    // What failed? Validation? Inventory? Database?
}
```

**Problems**:

1. **Redundant validation** - If orchestrator already validated, why validate again?
1. **Unclear failures** - Boolean return doesn't say WHAT failed
1. **Hidden concerns** - Validation, logging, error handling buried in implementation
1. **Hard to test** - Must mock validation, inventory, database, logging
1. **Partners bypass** - Can implement without validation (inconsistent)

______________________________________________________________________

## ✅ CORRECT PATTERN: Thin Interface (Single Responsibility)

```csharp
// C# example
interface IOrderProcessor {
    void ProcessOrder(Order order);  // ✅ ONLY processes, nothing else
}

class OrderProcessor : IOrderProcessor {
    public void ProcessOrder(Order order) {
        // ✅ THIN: Just processes!
        PostToDatabase(order);
        // Throws exception on failure (platform standard)
    }
}

// Orchestrator controls ALL concerns
class OrderOrchestrator {
    private IOrderValidator _validator;
    private IOrderProcessor _processor;
    private IErrorHandler _errorHandler;
    
    public void ProcessOrder(Order order) {
        // 1. Validation (ONCE)
        if (!_validator.Validate(order)) return;
        
        // 2. Error collection wrapper
        var errors = CollectErrors(() => _processor.ProcessOrder(order));
        
        // 3. Error handling
        if (errors.Any()) {
            _errorHandler.Handle(errors);
        }
        
        // 4. Logging (after success)
        _logger.Log($"Order {order.Id} processed");
    }
    
    private List<Error> CollectErrors(Action action) {
        // Platform-specific error collection (try-catch, ErrorBehavior, etc.)
        try {
            action();
            return new List<Error>();
        } catch (Exception ex) {
            return new List<Error> { new Error(ex) };
        }
    }
}
```

**Benefits**:

1. ✅ **Single validation** - Orchestrator validates ONCE
1. ✅ **Clear failures** - Exceptions describe exact failure
1. ✅ **Separated concerns** - Validation, processing, error handling, logging separate
1. ✅ **Easy to test** - Mock only what you need
1. ✅ **Consistent** - All implementers follow same pattern (orchestrator enforces)
1. ✅ **Faster** - No redundant IFs ("any other IF's slow processes")

______________________________________________________________________

## 🔍 WHEN TO USE THIN INTERFACES

**Use thin interfaces when**:

- ✅ Orchestrator can handle concerns (validation, error handling, logging)
- ✅ Multiple implementations exist (need consistency)
- ✅ Platform has robust error handling (exceptions, ErrorInfo, etc.)
- ✅ Performance matters (avoid redundant IFs)
- ✅ Partners will implement (enforce pattern)

**Don't use thin interfaces when**:

- ❌ Interface has complex state management (needs validation internally)
- ❌ No orchestrator (interface used directly everywhere)
- ❌ Platform lacks error handling (must return Boolean)
- ❌ Performance irrelevant (validation overhead OK)

______________________________________________________________________

## 🎯 REAL-WORLD EXAMPLE: BC27 PostInventory

**Before (Rich Interface - WRONG)**:

```al
// Business Central AL
procedure PostInventory(Context): Boolean
begin
    // ❌ Validates inside poster (redundant)
    if not ValidateForPosting(Context) then
        exit(false);
    
    // Actual posting
    PostItemJournalLine(Context);
    
    exit(true);  // ❌ Boolean return when Microsoft throws errors
end;
```

**After (Thin Interface - CORRECT)**:

```al
// Business Central AL
procedure PostInventory(Context)  // ✅ Void, not Boolean
begin
    // ✅ NO validation! Just posts!
    PostItemJournalLine(Context);
    // ✅ Microsoft throws errors naturally
end;

// Orchestrator
[ErrorBehavior(ErrorBehavior::Collect)]
local procedure CollectPostInventory(Context) Errors: List of [ErrorInfo]
begin
    InventoryPoster.PostInventory(Context);  // ✅ Wrapped!
    if HasCollectedErrors() then begin
        Errors := GetCollectedErrors();
        ClearCollectedErrors();
    end;
end;
```

**Result**:

- Removed 132 lines of redundant validation
- Changed 3 Boolean returns to void
- Added ErrorBehavior wrapper
- 60-70% faster (no redundant IFs)

______________________________________________________________________

## 📋 DECISION CHECKLIST

Before creating interface method, ask:

```
□ Does this method do ONE thing or multiple things?
  - ONE thing → ✅ Thin interface
  - Multiple things → ❌ Split into separate interfaces

□ Is validation part of method responsibility?
  - NO (orchestrator validates) → ✅ Thin interface
  - YES (must validate internally) → ❌ Rich interface

□ Does method return Boolean for errors?
  - NO (throws exceptions) → ✅ Thin interface
  - YES (returns Boolean) → ⚠️ Consider exceptions instead

□ Can orchestrator handle concerns (validation, errors, logging)?
  - YES → ✅ Thin interface
  - NO → ❌ Rich interface (or refactor orchestrator)

□ Will multiple partners implement this interface?
  - YES → ✅ Thin interface (enforce consistency)
  - NO → ⚠️ Either is OK

□ Is performance critical?
  - YES → ✅ Thin interface (avoid redundant IFs)
  - NO → Either is OK
```

______________________________________________________________________

## 🎓 KEY TAKEAWAYS

1. **One Responsibility** - Interface method does ONE thing, not many
1. **Orchestrator Controls** - Validation, error handling, logging at orchestrator level
1. **Trust Platform** - Let platform handle errors (exceptions, ErrorInfo)
1. **No Redundancy** - Validate once, not every layer
1. **Enforce Consistency** - Orchestrator pattern applies to ALL implementers
1. **Performance** - Avoid extra IFs ("any other IF's slow processes")

**The Golden Rule:**

> "If you've already validated, don't validate again. Trust what you've done."

______________________________________________________________________

**See Also**:

- Error Collection Wrapper Pattern (how to wrap thin interfaces)
- Trust Platform Standards (when to trust vs when to validate)
- Separation of Concerns (general principle)
