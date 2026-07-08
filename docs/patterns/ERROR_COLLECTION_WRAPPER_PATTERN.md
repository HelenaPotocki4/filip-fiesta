# Error Collection Wrapper Pattern - Agnostic Pattern

**Pattern Type**: Error Handling / Architecture\
**Source**: BE-terna Retail Teachable Moment #17 (Feb 15, 2026)\
**Applies To**: Any language with error collection mechanism (C# AggregateException, Java CompletionException, BC ErrorBehavior, etc.)

______________________________________________________________________

## 🎯 THE PATTERN

**Orchestrator wraps interface calls with error collection, not implementers.**

**Core Rule**: Interface throws errors naturally. Orchestrator catches/collects them. Orchestrator decides what to do.

______________________________________________________________________

## 🔍 THE PROBLEM

**Without Wrapper Pattern** (Inconsistent Error Handling):

```csharp
// C# example
interface IOrderProcessor {
    bool ProcessOrder(Order order);  // ❌ Each implementer handles errors differently
}

// Implementation 1: Returns false on error
class StandardProcessor : IOrderProcessor {
    public bool ProcessOrder(Order order) {
        try {
            Database.Save(order);
            return true;
        } catch {
            return false;  // ❌ Loses error details
        }
    }
}

// Implementation 2: Throws exception
class PremiumProcessor : IOrderProcessor {
    public bool ProcessOrder(Order order) {
        Database.Save(order);  // ❌ Throws on error
        return true;
    }
}

// Implementation 3: Logs and returns false
class LoggingProcessor : IOrderProcessor {
    public bool ProcessOrder(Order order) {
        try {
            Database.Save(order);
            return true;
        } catch (Exception ex) {
            Logger.Log(ex);  // ❌ Logs internally
            return false;
        }
    }
}

// Orchestrator can't handle consistently
if (!processor.ProcessOrder(order)) {
    // What failed? How? Different for each implementation!
}
```

**Problems**:

1. **Inconsistent error handling** - Each implementer does it differently
1. **Lost error details** - Boolean return loses exception info
1. **Can't collect multiple errors** - First error stops execution
1. **Partners bypass pattern** - Can implement without error collection
1. **Hard to change** - Error handling logic in every implementation

______________________________________________________________________

## ✅ CORRECT PATTERN: Orchestrator Wraps with Error Collection

### **Step 1: Thin Interface (Throws Naturally)**

```csharp
// C# example
interface IOrderProcessor {
    void ProcessOrder(Order order);  // ✅ Void, throws on error
}

class StandardProcessor : IOrderProcessor {
    public void ProcessOrder(Order order) {
        Database.Save(order);  // ✅ Throws DatabaseException naturally
        // NO error handling here!
    }
}
```

### **Step 2: Orchestrator Error Collection Wrapper**

```csharp
// Orchestrator controls ALL error handling
class OrderOrchestrator {
    private IOrderProcessor _processor;
    private IErrorHandler _errorHandler;
    
    public void ProcessOrder(Order order) {
        // Wrap interface call with error collection
        var errors = CollectErrors(() => _processor.ProcessOrder(order));
        
        // Handle collected errors
        if (errors.Any()) {
            _errorHandler.Handle(errors, ErrorHandlingOptions.ShowAndRollback);
        }
    }
    
    // Reusable error collection wrapper
    private List<ErrorInfo> CollectErrors(Action action) {
        var errors = new List<ErrorInfo>();
        
        try {
            action();  // Call interface method
        } catch (Exception ex) {
            errors.Add(new ErrorInfo {
                Message = ex.Message,
                Exception = ex,
                Timestamp = DateTime.UtcNow
            });
        }
        
        return errors;
    }
}
```

**Benefits**:

1. ✅ **Consistent error handling** - ALL implementers wrapped same way
1. ✅ **Preserves error details** - Full exception info captured
1. ✅ **Multiple errors** - Can collect errors from multiple operations
1. ✅ **Partners can't bypass** - Orchestrator wraps automatically
1. ✅ **Easy to change** - Error handling logic in ONE place

______________________________________________________________________

## 🎯 PLATFORM-SPECIFIC EXAMPLES

### **Business Central AL (ErrorBehavior Attribute)**

```al
// Interface (thin, throws naturally)
interface "IRetailInventoryPoster" {
    procedure PostInventory(var Context: Codeunit "Posting Context");  // Void, not Boolean
}

// Implementation (throws naturally)
codeunit "Inventory Poster" implements "IRetailInventoryPoster" {
    procedure PostInventory(var Context: Codeunit "Posting Context")
    begin
        ItemJnlPostLine.RunWithCheck(ItemJnlLine);  // Microsoft throws errors
    end;
}

// Orchestrator with ErrorBehavior wrapper
codeunit "Standard Posting" {
    var InventoryPoster: Interface "IRetailInventoryPoster";
    
    local procedure ProcessSingleLine(var Context: Codeunit "Posting Context")
    var
        Errors: List of [ErrorInfo];
    begin
        // Wrap interface call with error collection
        Errors := CollectPostInventory(Context);
        
        // Handle collected errors
        if Errors.Count > 0 then
            ErrorHandler.Handle(Errors, ErrorHandlingOptions::"Show Notification");
    end;
    
    // Error collection wrapper (reusable for all interfaces)
    [ErrorBehavior(ErrorBehavior::Collect)]
    local procedure CollectPostInventory(var Context: Codeunit "Posting Context") Errors: List of [ErrorInfo]
    begin
        InventoryPoster.PostInventory(Context);  // Throws naturally
        
        if HasCollectedErrors() then begin
            Errors := GetCollectedErrors();
            ClearCollectedErrors();  // Don't throw when exiting
        end;
    end;
}
```

### **C# (AggregateException)**

```csharp
public class OrderOrchestrator {
    private IOrderProcessor _processor;
    
    public void ProcessOrders(List<Order> orders) {
        var errors = new List<Exception>();
        
        foreach (var order in orders) {
            try {
                _processor.ProcessOrder(order);  // Throws naturally
            } catch (Exception ex) {
                errors.Add(ex);  // Collect, don't throw yet
            }
        }
        
        if (errors.Any()) {
            throw new AggregateException("Multiple orders failed", errors);
        }
    }
}
```

### **TypeScript (Promise.allSettled)**

```typescript
class OrderOrchestrator {
    constructor(private processor: IOrderProcessor) {}
    
    async processOrders(orders: Order[]): Promise<void> {
        // Wrap all interface calls
        const results = await Promise.allSettled(
            orders.map(order => this.processor.processOrder(order))
        );
        
        // Collect errors
        const errors = results
            .filter(r => r.status === 'rejected')
            .map(r => (r as PromiseRejectedResult).reason);
        
        // Handle collected errors
        if (errors.length > 0) {
            this.errorHandler.handle(errors);
        }
    }
}
```

______________________________________________________________________

## 🎯 ERROR HANDLER OPTIONS

**Orchestrator decides what to do with collected errors:**

```csharp
enum ErrorHandlingOptions {
    ThrowImmediately,      // Show error page, stop immediately
    CollectSilently,       // Continue, return errors to caller
    ShowNotification,      // Show message, continue
    ShowAndRollback,       // Show message, rollback transaction
    LogOnly                // Write to log, continue
}

class ErrorHandler {
    public void Handle(List<ErrorInfo> errors, ErrorHandlingOptions option) {
        switch (option) {
            case ErrorHandlingOptions.ThrowImmediately:
                throw new AggregateException(errors.Select(e => e.Exception));
            
            case ErrorHandlingOptions.CollectSilently:
                // Do nothing, caller handles
                break;
            
            case ErrorHandlingOptions.ShowNotification:
                ShowNotification(errors);
                break;
            
            case ErrorHandlingOptions.ShowAndRollback:
                ShowNotification(errors);
                RollbackTransaction();
                break;
            
            case ErrorHandlingOptions.LogOnly:
                Logger.Log(errors);
                break;
        }
    }
}
```

______________________________________________________________________

## 🎯 REUSABLE GENERIC WRAPPER (Advanced)

```csharp
// Generic error collection for ANY interface
public class ErrorCollectionOrchestrator {
    private IErrorHandler _errorHandler;
    
    // Wrap single action
    public List<ErrorInfo> CollectErrors(Action action) {
        var errors = new List<ErrorInfo>();
        try {
            action();
        } catch (Exception ex) {
            errors.Add(new ErrorInfo(ex));
        }
        return errors;
    }
    
    // Wrap multiple actions (collect ALL errors)
    public List<ErrorInfo> CollectErrors(params Action[] actions) {
        var errors = new List<ErrorInfo>();
        
        foreach (var action in actions) {
            try {
                action();
            } catch (Exception ex) {
                errors.Add(new ErrorInfo(ex));
                // Continue to collect more errors!
            }
        }
        
        return errors;
    }
    
    // Wrap and handle in one call
    public void ExecuteWithErrorHandling(Action action, ErrorHandlingOptions option) {
        var errors = CollectErrors(action);
        
        if (errors.Any()) {
            _errorHandler.Handle(errors, option);
        }
    }
}

// Usage
orchestrator.ExecuteWithErrorHandling(
    () => processor.ProcessOrder(order),
    ErrorHandlingOptions.ShowAndRollback
);
```

______________________________________________________________________

## 📋 IMPLEMENTATION CHECKLIST

```
When implementing error collection wrapper:

□ Interface method returns void (or throws exceptions)?
  ✅ YES → Can wrap
  ❌ NO → Change to void first

□ Wrapper uses platform error collection mechanism?
  - C#: try-catch with List<Exception>
  - BC AL: [ErrorBehavior(ErrorBehavior::Collect)]
  - TypeScript: Promise.allSettled
  - Java: CompletionException
  ✅ YES → Good
  ❌ NO → Research platform mechanism

□ Wrapper clears collected errors after retrieving?
  ✅ YES → Prevents throw on exit
  ❌ NO → Add ClearCollectedErrors()

□ Orchestrator decides error handling (not implementer)?
  ✅ YES → Correct pattern
  ❌ NO → Move decision to orchestrator

□ Error handling options configurable?
  ✅ YES → Flexible
  ❌ NO → Consider adding options

□ Pattern applies to ALL interface calls (not just one)?
  ✅ YES → Consistent
  ❌ NO → Extend to all
```

______________________________________________________________________

## 🎓 KEY TAKEAWAYS

1. **Orchestrator Wraps** - Not implementers
1. **Consistent Pattern** - ALL interface calls wrapped same way
1. **Preserve Details** - Full exception info captured
1. **Collect Multiple** - Don't stop at first error
1. **Configurable Handling** - Orchestrator decides (throw, log, show, rollback)
1. **Partners Can't Bypass** - Wrapper enforced automatically

**The Golden Rule:**

> "Interface throws naturally. Orchestrator catches gracefully."

______________________________________________________________________

**See Also**:

- Thin Interface Principle (interfaces shouldn't handle errors)
- Trust Platform Standards (let platform throw errors)
- Transaction Rollback Pattern (how to rollback on errors)
