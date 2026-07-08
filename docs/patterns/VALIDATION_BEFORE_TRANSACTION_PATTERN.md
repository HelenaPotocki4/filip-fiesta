# Validation Before Transaction Pattern

**Category**: 🎯 Pattern\
**Date Added**: 2026-02-07\
**Last Updated**: 2026-02-07\
**Tags**: Database, Transactions, Validation, Architecture, Performance, Best Practices, Multi-Language\
**Applies To**: Any system with database transactions (SQL, NoSQL, ORM frameworks)\
**Version**: 1.0\
**Pattern Type**: Architectural Principle (CRITICAL!)

______________________________________________________________________

## 📋 Summary

Fundamental architectural principle: Always perform ALL validation BEFORE starting any database transaction. Prevents expensive rollbacks, improves performance, and ensures data integrity across all programming languages and database systems.

______________________________________________________________________

## 🎯 Problem Statement

Starting database transactions before validation completes causes expensive rollbacks when validation fails. This wastes resources, degrades performance, and can cause locking issues. Validation must occur before transaction boundaries.

______________________________________________________________________

## Overview

**MANDATORY RULE**: Always perform ALL validation BEFORE starting any database transaction.

This is a **fundamental architectural principle** that applies to ANY system that modifies persistent data.

______________________________________________________________________

## The Problem

**Anti-Pattern** (What NOT to do):

```
START TRANSACTION
  ↓
Validate data
  ↓
If invalid → ROLLBACK TRANSACTION (expensive!)
  ↓
Insert/Update/Delete
  ↓
COMMIT TRANSACTION
```

**Why This Is Bad**:

- 🔴 **Performance**: Rolling back transactions is expensive
- 🔴 **Resource locks**: Transaction holds locks during validation
- 🔴 **Partial commits**: Risk of data corruption if rollback fails
- 🔴 **Complexity**: Error handling more complex
- 🔴 **User experience**: Slower feedback on errors

______________________________________________________________________

## The Solution

**Correct Pattern**:

```
VALIDATE (no database changes)
  ↓
If invalid → FAIL IMMEDIATELY (no transaction started!)
  ↓
If valid → START TRANSACTION
  ↓
Insert/Update/Delete
  ↓
COMMIT TRANSACTION
```

**Why This Works**:

- ✅ **Fast failure**: Errors caught before any work done
- ✅ **No rollback needed**: Transaction only starts if validation passes
- ✅ **No locks held**: Validation doesn't lock resources
- ✅ **Simple error handling**: Clean error paths
- ✅ **Better UX**: Immediate feedback

______________________________________________________________________

## Language-Specific Examples

### AL Language (Business Central)

```al
procedure PostRetailTransaction(RetailHeader: Record "Retail Header")
var
    RetailLine: Record "Retail Line";
    AmountNegativeErr: Label 'Amount cannot be negative', Comment = 'Error when amount is negative';
begin
    // ===== PHASE 1: VALIDATION =====
    // Do ALL validation before touching the database
    
    // Mandatory fields
    RetailHeader.TestField("Customer No.");
    RetailHeader.TestField("Posting Date");
    
    // Business rules
    if RetailHeader.Amount < 0 then
        Error(AmountNegativeErr);  // Use Label for user-facing text
    
    // Validate all lines
    RetailLine.SetRange("Document No.", RetailHeader."No.");
    if RetailLine.FindSet() then
        repeat
            TestRetailLine(RetailLine);  // Validation only
        until RetailLine.Next() = 0;
    
    // ===== PHASE 2: TRANSACTION =====
    // All validation passed, safe to modify database
    // Note: In AL, transaction starts on first database write
    
    // Now perform work (transaction starts here automatically)
    InsertPostedHeader(RetailHeader);
    PostLines(RetailHeader);
    PostToGL(RetailHeader);
    
    // Commit at end (single atomic posting)
    Commit;
end;
```

### Python (SQLAlchemy)

```python
def post_document(session, document_id):
    # ===== PHASE 1: VALIDATION =====
    # NO database changes yet!
    
    document = session.query(Document).get(document_id)
    
    # Mandatory fields
    if not document.customer_id:
        raise ValidationError("Customer required")
    if not document.posting_date:
        raise ValidationError("Posting date required")
    
    # Business rules
    if document.amount < 0:
        raise ValidationError("Amount cannot be negative")
    
    # Validate all lines
    for line in document.lines:
        if line.quantity == 0:
            raise ValidationError(f"Line {line.id}: Quantity cannot be zero")
        if not line.product_id:
            raise ValidationError(f"Line {line.id}: Product required")
    
    # ===== PHASE 2: TRANSACTION =====
    # All validation passed, safe to modify database
    
    try:
        # Create posted documents
        posted_header = PostedDocument(...)
        session.add(posted_header)
        
        # Create posted lines
        for line in document.lines:
            posted_line = PostedLine(...)
            session.add(posted_line)
        
        # Commit transaction
        session.commit()
    except Exception as e:
        session.rollback()
        raise
```

### C# (Entity Framework)

```csharp
public async Task PostDocument(int documentId)
{
    // ===== PHASE 1: VALIDATION =====
    // NO database changes yet!
    
    var document = await _context.Documents
        .Include(d => d.Lines)
        .FirstOrDefaultAsync(d => d.Id == documentId);
    
    // Mandatory fields
    if (document.CustomerId == 0)
        throw new ValidationException("Customer required");
    if (document.PostingDate == null)
        throw new ValidationException("Posting date required");
    
    // Business rules
    if (document.Amount < 0)
        throw new ValidationException("Amount cannot be negative");
    
    // Validate all lines
    foreach (var line in document.Lines)
    {
        if (line.Quantity == 0)
            throw new ValidationException($"Line {line.Id}: Quantity cannot be zero");
        if (string.IsNullOrEmpty(line.ProductId))
            throw new ValidationException($"Line {line.Id}: Product required");
    }
    
    // ===== PHASE 2: TRANSACTION =====
    // All validation passed, safe to modify database
    
    using var transaction = await _context.Database.BeginTransactionAsync();
    try
    {
        // Create posted documents
        var postedHeader = new PostedDocument { ... };
        _context.PostedDocuments.Add(postedHeader);
        
        // Create posted lines
        foreach (var line in document.Lines)
        {
            var postedLine = new PostedLine { ... };
            _context.PostedLines.Add(postedLine);
        }
        
        await _context.SaveChangesAsync();
        await transaction.CommitAsync();
    }
    catch
    {
        await transaction.RollbackAsync();
        throw;
    }
}
```

### Java (Spring/JPA)

```java
public void postDocument(Long documentId) {
    // ===== PHASE 1: VALIDATION =====
    // NO database changes yet! (no transaction started)
    
    Document document = documentRepository.findById(documentId)
        .orElseThrow(() -> new NotFoundException("Document not found"));
    
    // Mandatory fields
    if (document.getCustomerId() == null)
        throw new ValidationException("Customer required");
    if (document.getPostingDate() == null)
        throw new ValidationException("Posting date required");
    
    // Business rules
    if (document.getAmount().compareTo(BigDecimal.ZERO) < 0)
        throw new ValidationException("Amount cannot be negative");
    
    // Validate all lines
    for (DocumentLine line : document.getLines()) {
        if (line.getQuantity() == 0)
            throw new ValidationException(
                String.format("Line %d: Quantity cannot be zero", line.getId()));
        if (line.getProductId() == null)
            throw new ValidationException(
                String.format("Line %d: Product required", line.getId()));
    }
    
    // ===== PHASE 2: TRANSACTION =====
    // All validation passed, NOW start transaction for database writes
    performTransactionalPosting(document);
}

@Transactional
private void performTransactionalPosting(Document document) {
    // Transaction starts here (annotation on this method only)
    
    // Create posted documents
    PostedDocument postedHeader = new PostedDocument();
    // ... set properties
    postedDocumentRepository.save(postedHeader);
    
    // Create posted lines
    for (DocumentLine line : document.getLines()) {
        PostedLine postedLine = new PostedLine();
        // ... set properties
        postedLineRepository.save(postedLine);
    }
}
```

______________________________________________________________________

## Validation Checklist

**BEFORE starting any transaction, verify:**

### Data Completeness

- [ ] All mandatory fields present?
- [ ] No null/empty values where required?
- [ ] All related records exist?

### Business Rules

- [ ] Amounts within allowed ranges?
- [ ] Dates valid (not in past/future if restricted)?
- [ ] Status transitions allowed?
- [ ] Quantities sufficient (e.g., stock levels)?

### Security

- [ ] User has permission to perform operation?
- [ ] Data access authorized?
- [ ] Rate limits not exceeded?

### Constraints

- [ ] Unique constraints satisfied?
- [ ] Foreign key references valid?
- [ ] Check constraints met?

### Calculations

- [ ] Totals correct?
- [ ] Discounts/taxes calculated properly?
- [ ] Rounding applied correctly?

**Only AFTER all checks pass → Start transaction!**

______________________________________________________________________

## Common Mistakes

### ❌ Mistake 1: Validation Inside Transaction

```python
# WRONG - Validation after transaction started
session.begin()
if document.amount < 0:  # ← Too late!
    session.rollback()  # Expensive!
    raise ValidationError("Amount negative")
session.commit()
```

**Fix**:

```python
# CORRECT - Validation before transaction
if document.amount < 0:  # ← Immediate failure
    raise ValidationError("Amount negative")

session.begin()  # Transaction only if valid
# ... do work ...
session.commit()
```

### ❌ Mistake 2: Partial Validation

```java
// WRONG - Some validation before, some after
if (document.getCustomerId() == null)
    throw new ValidationException("Customer required");

@Transactional
public void process() {
    // Transaction started
    if (document.getAmount() < 0)  // ← Should be BEFORE transaction!
        throw new ValidationException("Amount negative");
}
```

**Fix**:

```java
// CORRECT - ALL validation before transaction
if (document.getCustomerId() == null)
    throw new ValidationException("Customer required");
if (document.getAmount() < 0)  // ← BEFORE transaction
    throw new ValidationException("Amount negative");

@Transactional
public void process() {
    // NOW safe to start transaction
}
```

### ❌ Mistake 3: Validation in Database Trigger

```sql
-- WRONG - Validation in trigger (after INSERT started)
CREATE TRIGGER validate_amount BEFORE INSERT ON documents
BEGIN
    IF NEW.amount < 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Amount negative';
    END IF;
END;
```

**Fix**:

```python
# CORRECT - Validation in application BEFORE INSERT
if document.amount < 0:
    raise ValidationError("Amount negative")

# NOW safe to insert
session.add(document)
session.commit()
```

______________________________________________________________________

## Performance Benefits

**Scenario**: Processing 1000 documents, 10% fail validation

### Anti-Pattern (Validation in Transaction):

- 1000 transactions started
- 100 rollbacks (expensive!)
- Average time: ~5 seconds

### Correct Pattern (Validation Before Transaction):

- 900 transactions started (100 failed early)
- 0 rollbacks
- Average time: ~2 seconds

**Result**: **60% faster** with validation-first pattern!

______________________________________________________________________

## When to Use Transactions

**Use transactions for**:

- ✅ Multiple related inserts (header + lines)
- ✅ Update + Insert combinations
- ✅ Multi-table operations that must be atomic
- ✅ Financial operations (debits + credits)

**DON'T use transactions for**:

- ❌ Single-record inserts (atomic by default)
- ❌ Read-only operations
- ❌ Validation logic
- ❌ API calls to external systems

______________________________________________________________________

## Testing the Pattern

**Test Case 1**: Validation Failure (Should NOT touch database)

```python
def test_validation_failure_no_transaction():
    # Arrange
    document = Document(amount=-100)  # Invalid
    
    # Act
    with pytest.raises(ValidationError):
        post_document(document)
    
    # Assert - NO database changes should occur
    assert session.query(PostedDocument).count() == 0  # ✅ No records inserted
```

**Test Case 2**: Validation Success (Transaction should occur)

```python
def test_validation_success_transaction():
    # Arrange
    document = Document(amount=100, customer_id=1)  # Valid
    
    # Act
    post_document(document)
    
    # Assert - Database changes committed
    assert session.query(PostedDocument).count() == 1  # ✅ Record inserted
```

**Test Case 3**: Rollback on Transaction Error (Not validation error)

```python
def test_transaction_error_rollback():
    # Arrange
    document = Document(amount=100, customer_id=1)  # Valid
    
    # Simulate database error during transaction
    with patch('session.commit', side_effect=DatabaseError):
        with pytest.raises(DatabaseError):
            post_document(document)
    
    # Assert - Changes rolled back
    assert session.query(PostedDocument).count() == 0  # ✅ Rollback succeeded
```

______________________________________________________________________

## Summary

**The Golden Rule**:

> **Validate EVERYTHING before starting ANY transaction.**

**Quick Checklist**:

1. ✅ Validate ALL business rules (no DB changes)
1. ✅ If validation fails → Raise error immediately
1. ✅ If validation passes → Start transaction
1. ✅ Perform work (insert/update/delete)
1. ✅ Commit transaction
1. ✅ Handle transaction errors (rollback if needed)

**Benefits**:

- ⚡ Faster (no rollback overhead)
- 🔒 Safer (no partial commits)
- 🎯 Simpler (clean error paths)
- 💰 Cheaper (fewer locks held)
- 😊 Better UX (immediate feedback)

**Remember**: Transactions are for **modifying data**, not **validating data**!

______________________________________________________________________

**For language-specific transaction management, see**:

- AL Language: `Commit` statement
- Python: `session.begin()` / `session.commit()`
- C#: `DbContext.Database.BeginTransaction()`
- Java: `@Transactional` annotation
