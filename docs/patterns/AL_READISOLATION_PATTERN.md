# AL Language: ReadIsolation Pattern (BC27+ Modernization)

**Applies To**: Business Central Runtime 11.0+ (BC27 and later)\
**Replaces**: `LockTable()` method (deprecated)\
**Documentation**: [Microsoft ReadIsolation Method](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-readisolation-method)

______________________________________________________________________

## 🎯 Quick Summary

**Problem**: `LockTable()` is deprecated in BC Runtime 11.0+ and affects the entire transaction for a table.

**Solution**: Use `ReadIsolation` property which applies per record instance with localized, explicit control.

**Benefits**:

- ✅ Better performance (fewer locks)
- ✅ Clearer intent (explicit per operation)
- ✅ BC27 compliance
- ✅ Reduced unintended side effects

______________________________________________________________________

## ❌ Old Pattern (Deprecated)

```al
// ❌ WRONG - Affects entire transaction for this table
procedure PostDocument()
var
    RetailLine: Record "Retail Line-RetBET";
begin
    RetailLine.LockTable();  // Locks ALL subsequent reads in transaction
    // ... posting logic
end;
```

**Why This Is Bad**:

- Locks persist for **entire transaction** scope
- Affects **all subsequent reads** of that table
- Unintended side effects on unrelated code
- Deprecated in BC Runtime 11.0+
- No control over isolation level

______________________________________________________________________

## ✅ New Pattern (BC27)

```al
// ✅ CORRECT - Localized, explicit control
procedure PostDocument()
var
    RetailLine: Record "Retail Line-RetBET";
begin
    RetailLine.ReadIsolation := IsolationLevel::UpdLock;  // Only this instance
    // ... posting logic
end;
```

**Why This Is Better**:

- Applies only to **this record instance**
- **Explicit isolation level** choice
- Clearer intent (self-documenting code)
- BC27 compliant
- No unintended side effects

______________________________________________________________________
