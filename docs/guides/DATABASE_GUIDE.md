# Database Design & Patterns Guide

**Domain**: Database Design, Schema, ORM Patterns\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides database design principles, schema patterns, and ORM best practices for building robust data models.

**Target Audience**: GitHub Copilot AI agents designing database schemas and data access layers

**Related Guides**:

- **Architecture**: See `ARCHITECTURE_GUIDE.md` for overall system architecture patterns
- **AL Language**: See `AL_LANGUAGE_GUIDE.md` for BC table design patterns
- **Security**: See `SECURITY_GUIDE.md` for data security patterns

**Key Principles**:

- Normalization for transactional data
- Denormalization for historical accuracy
- Proper foreign key relationships
- Soft deletes for audit trails
- Transaction management
- Migration strategies

______________________________________________________________________

## Database Schema

<!-- TODO: Replace with your actual database schema or domain entities -->

### Generic Schema Guidelines

**Core Principles:**

1. **Normalization**: Avoid data redundancy (use 3NF for transactional data)
1. **Denormalization**: Strategically denormalize for performance (audit trails, reports)
1. **Referential Integrity**: Use foreign keys with appropriate ON DELETE behavior
1. **Indexing**: Index columns used in WHERE, JOIN, ORDER BY clauses
1. **Timestamps**: Always include created_at, updated_at for auditing
1. **Soft Deletes**: Consider is_deleted flag instead of hard deletes
1. **UUID vs Auto-Increment**: Choose based on distribution strategy

### Example Entity Relationships

<!-- TODO: Define your domain entities -->

**Generic User Management:**

```
users
  - id (PK)
  - username (unique)
  - email (unique)
  - password_hash
  - role_id (FK → roles)
  - is_active
  - created_at
  - updated_at

roles
  - id (PK)
  - name (unique)
  - description
  - permissions (JSON or separate table)
```

**Generic Business Entity:**

```
{{ENTITY_NAME}}
  - id (PK)
  - name
  - description
  - status (enum/varchar)
  - category_id (FK → categories)
  - created_by (FK → users)
  - created_at
  - updated_at
  - is_deleted (soft delete)
```

**Generic Audit Log:**

```
audit_logs
  - id (PK)
  - user_id (FK → users)
  - action (enum: create, update, delete, view)
  - entity_type (varchar)
  - entity_id (int)
  - old_value (JSON)
  - new_value (JSON)
  - ip_address
  - timestamp
```

### Example Database Model Definition

**Example for Python (SQLAlchemy):**

```python
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey('roles.id'))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    role = relationship('Role', back_populates='users')
```

**Example for C# (Entity Framework):**

```csharp
public class User
{
    public int Id { get; set; }
    
    [Required]
    [MaxLength(50)]
    public string Username { get; set; }
    
    [Required]
    [EmailAddress]
    [MaxLength(100)]
    public string Email { get; set; }
    
    [Required]
    [MaxLength(255)]
    public string PasswordHash { get; set; }
    
    public int RoleId { get; set; }
    public bool IsActive { get; set; } = true;
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public DateTime UpdatedAt { get; set; } = DateTime.UtcNow;
    
    // Navigation properties
    public virtual Role Role { get; set; }
}
```

**Example for AL Language:**

```al
table 50100 "User Table"
{
    DataClassification = CustomerContent;
    
    fields
    {
        field(1; "User ID"; Integer)
        {
            AutoIncrement = true;
            DataClassification = CustomerContent;
        }
        field(2; Username; Text[50])
        {
            DataClassification = CustomerContent;
        }
        field(3; Email; Text[100])
        {
            DataClassification = CustomerContent;
        }
        field(4; "Role ID"; Integer)
        {
            TableRelation = "Role Table";
            DataClassification = CustomerContent;
        }
        field(5; "Is Active"; Boolean)
        {
            InitValue = true;
            DataClassification = CustomerContent;
        }
        field(6; "Created At"; DateTime)
        {
            DataClassification = CustomerContent;
        }
        field(7; "Updated At"; DateTime)
        {
            DataClassification = CustomerContent;
        }
    }
    
    keys
    {
        key(PK; "User ID")
        {
            Clustered = true;
        }
        key(Username; Username)
        {
            Unique = true;
        }
    }
}
```

### Deletion Validation Patterns

**CRITICAL: Always validate before deletion**

Before deleting any entity, check for:

1. Foreign key references (dependent records)
1. Active transactions/operations
1. Historical data that should be preserved
1. User permissions

**Generic Deletion Validation Pattern:**

**Example for Python:**

```python
def can_delete_entity(entity_id: int) -> tuple[bool, str]:
    """Check if entity can be deleted."""
    # Check for dependent records
    dependent_count = session.query(DependentEntity).filter_by(
        entity_id=entity_id
    ).count()
    
    if dependent_count > 0:
        return False, f"Cannot delete: {dependent_count} dependent record(s) exist"
    
    # Check for active status
    entity = session.query(Entity).get(entity_id)
    if entity.status == 'active':
        return False, "Cannot delete entity with 'active' status"
    
    return True, "Entity can be deleted"

def delete_entity(entity_id: int, user_id: int) -> bool:
    """Delete entity with validation."""
    can_delete, message = can_delete_entity(entity_id)
    if not can_delete:
        raise BusinessLogicError(message)
    
    entity = session.query(Entity).get(entity_id)
    
    # Soft delete
    entity.is_deleted = True
    entity.deleted_by = user_id
    entity.deleted_at = datetime.now()
    session.commit()
    
    # OR hard delete
    # session.delete(entity)
    # session.commit()
    
    # Log deletion
    log_audit(user_id, 'delete', 'entity', entity_id)
    return True
```

**Example for C#:**

```csharp
public (bool CanDelete, string Message) CanDeleteEntity(int entityId)
{
    var dependentCount = _context.DependentEntities
        .Count(d => d.EntityId == entityId);
    
    if (dependentCount > 0)
    {
        return (false, $"Cannot delete: {dependentCount} dependent record(s) exist");
    }
    
    var entity = _context.Entities.Find(entityId);
    if (entity.Status == "Active")
    {
        return (false, "Cannot delete entity with 'Active' status");
    }
    
    return (true, "Entity can be deleted");
}

public bool DeleteEntity(int entityId, int userId)
{
    var (canDelete, message) = CanDeleteEntity(entityId);
    if (!canDelete)
    {
        throw new BusinessLogicException(message);
    }
    
    var entity = _context.Entities.Find(entityId);
    
    // Soft delete
    entity.IsDeleted = true;
    entity.DeletedBy = userId;
    entity.DeletedAt = DateTime.UtcNow;
    
    // OR hard delete
    // _context.Entities.Remove(entity);
    
    _context.SaveChanges();
    LogAudit(userId, "delete", "entity", entityId);
    return true;
}
```

______________________________________________________________________

## Datetime Comparison Best Practices

### The Problem

Inconsistent datetime comparison operators can cause subtle bugs, especially at boundary conditions. Items may expire 1 second early, or valid records may be excluded due to off-by-one errors.

### Generic Rules

**Universal Principles:**

1. **Active/valid items**: `start <= now AND end >= now` (inclusive on both ends)
1. **Expired check**: `end < now` (exclusive - expired AFTER this moment)
1. **Perpetual items**: `end IS NULL OR end >= now`
1. **Be consistent** across all queries in the same feature

### Why This Matters

**Example Scenario:**

- Promotion valid from 2026-01-01 00:00:00 to 2026-01-31 23:59:59
- Current time: 2026-01-31 23:59:59

**Wrong query** (`end > now`):

```sql
-- This EXCLUDES the promotion at 23:59:59 (expires 1 second early!)
WHERE end_date > '2026-01-31 23:59:59'
```

**Correct query** (`end >= now`):

```sql
-- This INCLUDES the promotion at 23:59:59 (expires after midnight)
WHERE end_date >= '2026-01-31 23:59:59'
```

### Multi-Language Examples

#### Python (SQLAlchemy)

```python
from datetime import datetime
from sqlalchemy import or_

# ❌ WRONG - Inconsistent operators
active_items = session.query(Item).filter(
    Item.start_date <= datetime.now(),
    Item.end_date > datetime.now()  # Inconsistent! (exclusive)
).all()

# ✅ CORRECT - Consistent operators (inclusive)
active_items = session.query(Item).filter(
    Item.start_date <= datetime.now(),
    Item.end_date >= datetime.now()  # Inclusive
).all()

# ✅ CORRECT - Expired check (exclusive)
expired_items = session.query(Item).filter(
    Item.end_date < datetime.now()  # Exclusive - expired AFTER this moment
).all()

# ✅ CORRECT - Handle perpetual items (NULL end date)
active_or_perpetual = session.query(Item).filter(
    Item.start_date <= datetime.now(),
    or_(Item.end_date.is_(None), Item.end_date >= datetime.now())
).all()
```

#### Raw SQL

```sql
-- ✅ CORRECT - Active items (inclusive on both ends)
SELECT * FROM items
WHERE start_date <= CURRENT_TIMESTAMP
  AND end_date >= CURRENT_TIMESTAMP;

-- ✅ CORRECT - Expired items (exclusive)
SELECT * FROM items
WHERE end_date < CURRENT_TIMESTAMP;

-- ✅ CORRECT - Perpetual items (NULL or future end date)
SELECT * FROM items
WHERE start_date <= CURRENT_TIMESTAMP
  AND (end_date IS NULL OR end_date >= CURRENT_TIMESTAMP);

-- ✅ CORRECT - Items starting in future
SELECT * FROM items
WHERE start_date > CURRENT_TIMESTAMP;
```

#### C# (Entity Framework)

```csharp
// ❌ WRONG - Inconsistent operators
var activeItems = context.Items
    .Where(i => i.StartDate <= DateTime.Now &&
                i.EndDate > DateTime.Now)  // Inconsistent!
    .ToList();

// ✅ CORRECT - Consistent operators
var activeItems = context.Items
    .Where(i => i.StartDate <= DateTime.Now &&
                i.EndDate >= DateTime.Now)  // Inclusive
    .ToList();

// ✅ CORRECT - Expired check
var expiredItems = context.Items
    .Where(i => i.EndDate < DateTime.Now)  // Exclusive
    .ToList();

// ✅ CORRECT - Perpetual items
var activeOrPerpetual = context.Items
    .Where(i => i.StartDate <= DateTime.Now &&
                (i.EndDate == null || i.EndDate >= DateTime.Now))
    .ToList();
```

#### TypeScript (TypeORM)

```typescript
// ❌ WRONG - Inconsistent operators
const activeItems = await repository.find({
    where: {
        startDate: LessThanOrEqual(new Date()),
        endDate: MoreThan(new Date())  // Inconsistent!
    }
});

// ✅ CORRECT - Consistent operators
const activeItems = await repository.find({
    where: {
        startDate: LessThanOrEqual(new Date()),
        endDate: MoreThanOrEqual(new Date())  // Inclusive
    }
});

// ✅ CORRECT - Expired check
const expiredItems = await repository.find({
    where: {
        endDate: LessThan(new Date())  // Exclusive
    }
});

// ✅ CORRECT - Perpetual items
const activeOrPerpetual = await repository.find({
    where: [
        {
            startDate: LessThanOrEqual(new Date()),
            endDate: IsNull()
        },
        {
            startDate: LessThanOrEqual(new Date()),
            endDate: MoreThanOrEqual(new Date())
        }
    ]
});
```

#### AL Language (Business Central)

```al
// ✅ CORRECT - Active records (inclusive)
Item.SetFilter("Start Date", '<=%1', Today);
Item.SetFilter("End Date", '>=%1|%2', Today, 0D); // >= today OR blank (0D = blank date)
if Item.FindSet() then
    repeat
        // Process active items
    until Item.Next() = 0;

// ✅ CORRECT - Expired records (exclusive)
Item.SetFilter("End Date", '<%1&<>%2', Today, 0D); // < today AND not blank
if Item.FindSet() then
    repeat
        // Process expired items
    until Item.Next() = 0;

// ✅ CORRECT - Future records
Item.SetFilter("Start Date", '>%1', Today);
if Item.FindSet() then
    repeat
        // Process future items
    until Item.Next() = 0;
```

### Testing Datetime Boundaries

**Critical test cases:**

```python
# Test at exact boundary moments
def test_datetime_boundaries():
    # Setup: Item valid from 2026-01-01 to 2026-01-31 23:59:59
    item = Item(
        start_date=datetime(2026, 1, 1, 0, 0, 0),
        end_date=datetime(2026, 1, 31, 23, 59, 59)
    )
    
    # Test 1: Active at start time (should be included)
    with freeze_time("2026-01-01 00:00:00"):
        assert item.is_active()
    
    # Test 2: Active at end time (should be included)
    with freeze_time("2026-01-31 23:59:59"):
        assert item.is_active()
    
    # Test 3: Expired after end time (should be excluded)
    with freeze_time("2026-02-01 00:00:00"):
        assert not item.is_active()
        assert item.is_expired()
    
    # Test 4: Before start time (should be excluded)
    with freeze_time("2025-12-31 23:59:59"):
        assert not item.is_active()
        assert item.is_future()
```

### Datetime Comparison Checklist

- [ ] Active/valid items use `start <= now AND end >= now`
- [ ] Expired checks use `end < now` (exclusive)
- [ ] Perpetual items handle `end IS NULL` properly
- [ ] Consistent operators across all queries in feature
- [ ] Tests verify boundary conditions (start time, end time)
- [ ] NULL end dates handled correctly (perpetual/ongoing)
- [ ] Timezone awareness if needed (UTC vs local)

### How to Check

**During Code Review:**

```bash
# Search for datetime comparisons
grep -R --include='*.py' "end_date.*>" .
grep -R --include='*.cs' "EndDate.*>" .
grep -R --include='*.al' "End Date.*>" .

# Check for consistency
# All active queries should use >= for end date
# All expired queries should use < for end date
```

**During Testing:**

1. Test at exact start time
1. Test at exact end time
1. Test 1 second before start
1. Test 1 second after end
1. Test with NULL end date (if supported)
1. Compare results across different queries for consistency

______________________________________________________________________

## Validation Before Transaction Pattern

**🔴 CRITICAL ARCHITECTURAL PRINCIPLE**: Always perform ALL validation before entering the write transaction boundary (that is, before any INSERT/UPDATE/DELETE or other state-changing operation).

### The Problem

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

### The Solution

**Correct Pattern**:

```
VALIDATE (no database changes)
  ↓
If invalid → FAIL IMMEDIATELY (no writes performed / no write transaction started)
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

### Multi-Language Examples

#### Python (SQLAlchemy)

```python
def post_document(session, document_id):
    # ===== PHASE 1: VALIDATION =====
    # NO database changes yet! Read-only validation queries.
    # Note: SQLAlchemy may auto-start a transaction on first query,
    # but we don't write anything until validation passes.
    
    document = session.get(Document, document_id)
    if not document:
        raise ValidationError(f"Document {document_id} not found")
    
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
    
    # ===== PHASE 2: TRANSACTION =====
    # All validation passed, safe to modify database
    
    # Create new objects and write to database
    posted_doc = PostedDocument(
        customer_id=document.customer_id,
        amount=document.amount
    )
    session.add(posted_doc)
    session.flush()  # Ensure posted_doc.id is assigned
    
    for line in document.lines:
        posted_line = PostedLine(
            document_id=posted_doc.id,
            product_id=line.product_id,
            quantity=line.quantity
        )
        session.add(posted_line)
    
    # Use enum for status (not magic string)
    document.status = DocumentStatus.POSTED
    
    # Commit changes
    session.commit()
```

#### C# (Entity Framework)

```csharp
public void PostDocument(int documentId)
{
    // ===== PHASE 1: VALIDATION =====
    // NO database changes yet!
    
    var document = _context.Documents
        .Include(d => d.Lines)
        .FirstOrDefault(d => d.Id == documentId);
    
    if (document == null)
        throw new ValidationException($"Document {documentId} not found");
    
    // Mandatory fields
    if (document.CustomerId == null)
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
    }
    
    // ===== PHASE 2: TRANSACTION =====
    // All validation passed, safe to modify database
    
    using (var transaction = _context.Database.BeginTransaction())
    {
        try
        {
            var postedDoc = new PostedDocument
            {
                CustomerId = document.CustomerId,
                Amount = document.Amount
            };
            _context.PostedDocuments.Add(postedDoc);
            _context.SaveChanges();  // Persist to get generated ID
            
            foreach (var line in document.Lines)
            {
                var postedLine = new PostedLine
                {
                    DocumentId = postedDoc.Id,
                    ProductId = line.ProductId,
                    Quantity = line.Quantity
                };
                _context.PostedLines.Add(postedLine);
            }
            
            document.Status = DocumentStatus.Posted;
            _context.SaveChanges();
            transaction.Commit();
        }
        catch
        {
            transaction.Rollback();
            throw;
        }
    }
}
```

#### AL Language (Business Central)

```al
procedure PostSalesDocument(SalesHeader: Record "Sales Header")
var
    SalesLine: Record "Sales Line";
    AmountNegativeErr: Label 'Amount cannot be negative', Comment = 'Error when amount is negative';
begin
    // ===== PHASE 1: VALIDATION =====
    // Do ALL validation before touching the database
    
    // Mandatory fields
    SalesHeader.TestField("Sell-to Customer No.");
    SalesHeader.TestField("Posting Date");
    
    // Business rules
    if SalesHeader.Amount < 0 then
        Error(AmountNegativeErr);  // Use Label for user-facing text
    
    // Validate all lines
    SalesLine.SetRange("Document No.", SalesHeader."No.");
    if SalesLine.FindSet() then
        repeat
            TestSalesLine(SalesLine);  // Validation only
        until SalesLine.Next() = 0;
    
    // ===== PHASE 2: TRANSACTION =====
    // All validation passed, safe to modify database
    // Note: In AL, transaction starts on first database write
    
    InsertPostedHeader(SalesHeader);
    PostLines(SalesHeader);
    PostToGL(SalesHeader);
    
    Commit();  // Single atomic posting
end;
```

#### TypeScript (TypeORM)

```typescript
async function postDocument(documentId: number): Promise<void> {
    // ===== PHASE 1: VALIDATION =====
    // NO database changes yet!
    
    const document = await documentRepository.findOne({
        where: { id: documentId },
        relations: ['lines']
    });
    
    if (!document)
        throw new ValidationError(`Document ${documentId} not found`);
    
    // Mandatory fields
    if (!document.customerId)
        throw new ValidationError("Customer required");
    if (!document.postingDate)
        throw new ValidationError("Posting date required");
    
    // Business rules
    if (document.amount < 0)
        throw new ValidationError("Amount cannot be negative");
    
    // Validate all lines
    for (const line of document.lines) {
        if (line.quantity === 0)
            throw new ValidationError(`Line ${line.id}: Quantity cannot be zero`);
    }
    
    // ===== PHASE 2: TRANSACTION =====
    // All validation passed, safe to modify database
    
    await dataSource.transaction(async manager => {
        const postedDoc = manager.create(PostedDocument, {
            customerId: document.customerId,
            amount: document.amount
        });
        await manager.save(postedDoc);
        
        for (const line of document.lines) {
            const postedLine = manager.create(PostedLine, {
                documentId: postedDoc.id,
                productId: line.productId,
                quantity: line.quantity
            });
            await manager.save(postedLine);
        }
        
        document.status = DocumentStatus.Posted;
        await manager.save(document);
    });
}
```

### Validation Checklist

**Before starting transaction:**

- [ ] All mandatory fields present?
- [ ] Business rules satisfied?
- [ ] Referenced entities exist?
- [ ] No circular dependencies?
- [ ] User has permission?
- [ ] Quantities/amounts valid?
- [ ] Dates valid and in correct order?

**Only then:**

- [ ] Start transaction
- [ ] Perform database modifications
- [ ] Commit transaction

### Common Validation Types

1. **Mandatory Fields**: `TestField()`, null checks, empty string checks
1. **Business Rules**: Amount ranges, date ranges, status checks
1. **Data Integrity**: Foreign key existence, unique constraints
1. **Permissions**: User authorization, RBAC checks
1. **Consistency**: Cross-field validation, dependent field logic

**Reference**: See `docs/articles/VALIDATION_BEFORE_TRANSACTION_PATTERN.md` for complete pattern documentation.

______________________________________________________________________
