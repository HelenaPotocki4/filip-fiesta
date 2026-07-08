# Trust Platform Standards - Agnostic Pattern

**Doc Type**: Knowledge

**Pattern Type**: Architecture Philosophy / Decision Making\
**Source**: BE-terna Retail Teachable Moment #17 (Feb 15, 2026)\
**Applies To**: All platforms with robust standard libraries (Microsoft, Java, .NET, Python, etc.)

______________________________________________________________________

## 🎯 THE PRINCIPLE

**Trust platform standards to catch errors. Don't add defensive validation "just in case."**

**Core Rule**: If platform has robust error handling, TRUST IT. Don't second-guess with defensive IFs.

______________________________________________________________________

## 🤔 THE DILEMMA: When to Trust vs When to Validate?

Every developer faces this:

```python
# Python example
def process_order(order):
    # Question: Should I validate BEFORE calling platform code?
    
    # Option A: Defensive validation (DON'T TRUST)
    if not order.customer_id:
        raise ValueError("Customer ID required")
    if not order.items:
        raise ValueError("Order must have items")
    if order.total < 0:
        raise ValueError("Total cannot be negative")
    
    # Then call platform
    database.save(order)  # Platform would catch these anyway!
    
    # Option B: Trust platform (BE BOLD)
    database.save(order)  # Platform validates and throws clear errors
```

**The question**: Which option is better?

______________________________________________________________________

## ❌ ANTI-PATTERN: Defensive Validation Everywhere

```csharp
// C# example - Don't trust anything!
public void ProcessOrder(Order order) {
    // ❌ Defensive validation (duplicates platform checks)
    if (order == null) 
        throw new ArgumentNullException(nameof(order));
    if (string.IsNullOrEmpty(order.CustomerId)) 
        throw new ArgumentException("Customer ID required");
    if (order.Items == null || !order.Items.Any()) 
        throw new ArgumentException("Order must have items");
    if (order.Total < 0) 
        throw new ArgumentException("Total cannot be negative");
    if (!Guid.TryParse(order.CustomerId, out var customerId))
        throw new ArgumentException("Invalid customer ID format");
    
    // Then call platform standard code
    DbContext.Orders.Add(order);  // ← Platform ALSO checks all these!
    DbContext.SaveChanges();
}
```

**Problems**:

1. **Redundant** - Platform already checks all this
1. **Slower** - Extra IFs ("any other IF's slow processes")
1. **Outdated** - If platform adds new checks, your code doesn't match
1. **False security** - Illusion of safety, but platform is what matters
1. **Harder to maintain** - Two places to update validation logic

______________________________________________________________________

## ✅ CORRECT PATTERN: Trust Platform Standards

```csharp
// C# example - Trust Entity Framework
public void ProcessOrder(Order order) {
    // ✅ NO defensive validation! Trust platform!
    DbContext.Orders.Add(order);  // Platform validates:
                                   // - Not null
                                   // - Required fields
                                   // - Data types
                                   // - Foreign keys
                                   // - Constraints
    DbContext.SaveChanges();       // Throws DbUpdateException with details
}
```

**Benefits**:

1. ✅ **Simpler** - Less code, fewer bugs
1. ✅ **Faster** - No redundant IFs
1. ✅ **Up-to-date** - Platform changes automatically apply
1. ✅ **Clearer** - Platform errors are descriptive
1. ✅ **Maintainable** - One source of truth (platform)

______________________________________________________________________

## 🎯 DECISION FRAMEWORK: When to Trust vs When to Validate?

### **TRUST Platform When:**

✅ **Platform has robust validation**

- Microsoft SQL Server: Constraints, foreign keys, data types
- Entity Framework: Data annotations, fluent validation
- Business Central: Table validation, field triggers
- Java: Bean Validation (JSR-303)
- Python Django: Model validators

✅ **Platform errors are descriptive**

- "Customer ID 'ABC' does not exist" (clear)
- "Foreign key constraint violated" (clear)
- NOT: "Error code 500" (useless)

✅ **Performance matters**

- High-volume operations
- User said: "Any other IF's slow processes"

✅ **Platform is your source of truth**

- Database constraints define valid data
- Not your application code

✅ **You're calling standard platform APIs**

- Microsoft codeunits (ItemJnlPostLine, GenJnlPostLine)
- .NET Framework methods (SaveChanges, ExecuteNonQuery)
- Java standard library (Collections.sort, Stream.collect)

### **VALIDATE Yourself When:**

❌ **Platform has weak validation**

- REST API with no validation
- Legacy system with minimal checks
- Third-party library with poor error handling

❌ **Platform errors are cryptic**

- "Error 42" (what does that mean?)
- "Operation failed" (why?)
- No error details at all

❌ **Business logic validation**

- "Order total must be >$100 for free shipping" (business rule, not platform constraint)
- "Customer must have billing address in same country" (complex rule)

❌ **User experience**

- Want to show ALL errors at once (collect before platform call)
- Platform stops at first error (not user-friendly)

❌ **Cross-system validation**

- "Customer exists in CRM" (external system)
- "Inventory available in warehouse" (separate database)

______________________________________________________________________

## 🎯 REAL-WORLD EXAMPLES

### **Example 1: Business Central Posting (BE-terna Retail)**

**Before (Defensive - WRONG)**:

```al
procedure PostInventory(Context)
begin
    // ❌ Defensive validation
    if not ValidateItemExists(Context) then exit(false);
    if not ValidateInventoryPostingGroup(Context) then exit(false);
    if not ValidateGeneralPostingSetup(Context) then exit(false);
    // 132 lines of validation!
    
    // Then call Microsoft standard
    ItemJnlPostLine.RunWithCheck(ItemJnlLine);  // ← Microsoft checks ALL this!
end;
```

**After (Trust Microsoft - CORRECT)**:

```al
procedure PostInventory(Context)
begin
    // ✅ NO validation! Trust Microsoft!
    ItemJnlPostLine.RunWithCheck(ItemJnlLine);  // Microsoft validates:
                                                  // - Item exists
                                                  // - Posting groups exist
                                                  // - Gen. posting setup exists
                                                  // - Inventory sufficient
                                                  // - All constraints
                                                  // Throws descriptive error if fails
end;
```

**User's Quote**:

> "We use standard Microsoft posting. If we missed something, they will catch it."
> "Any other IF's slow processes."
> "Microsoft handles all problems we missed, we should test them before as much as we can, but be bold about it."

**Result**: Removed 132 lines, 60-70% faster

______________________________________________________________________

### **Example 2: Entity Framework (C#)**

**Defensive (DON'T DO THIS)**:

```csharp
public void CreateCustomer(Customer customer) {
    // ❌ Defensive validation
    if (customer.Email == null || !IsValidEmail(customer.Email))
        throw new ArgumentException("Invalid email");
    if (DbContext.Customers.Any(c => c.Email == customer.Email))
        throw new ArgumentException("Email already exists");
    if (customer.Country == null)
        throw new ArgumentException("Country required");
    
    DbContext.Customers.Add(customer);
    DbContext.SaveChanges();  // ← EF checks all this via annotations!
}
```

**Trust EF (DO THIS)**:

```csharp
[Table("Customers")]
public class Customer {
    [Key]
    public int Id { get; set; }
    
    [Required, EmailAddress, MaxLength(100)]
    [Index(IsUnique = true)]
    public string Email { get; set; }
    
    [Required, MaxLength(50)]
    public string Country { get; set; }
}

public void CreateCustomer(Customer customer) {
    // ✅ NO validation! Trust EF!
    DbContext.Customers.Add(customer);
    DbContext.SaveChanges();  // Throws DbUpdateException with details:
                               // - "Email is required"
                               // - "Email format invalid"
                               // - "Email already exists" (unique constraint)
                               // - "Country is required"
}
```

______________________________________________________________________

### **Example 3: When NOT to Trust (REST API)**

```typescript
// External REST API with poor validation
async function createUser(user: User) {
    // ❌ DON'T trust this API (returns "Error 500" with no details)
    
    // ✅ Validate BEFORE calling API (better UX)
    if (!user.email || !isValidEmail(user.email)) {
        throw new Error("Valid email required");
    }
    if (!user.name || user.name.length < 2) {
        throw new Error("Name must be at least 2 characters");
    }
    
    // Then call API (will fail cryptically if we missed something)
    const response = await fetch('/api/users', {
        method: 'POST',
        body: JSON.stringify(user)
    });
    
    if (!response.ok) {
        // API returns "Error 500" with no details 😞
        throw new Error("User creation failed");
    }
}
```

**Why validate here?**

- API has weak validation (returns generic errors)
- Better UX to catch errors early with clear messages
- API errors are cryptic ("Error 500" doesn't help user)

______________________________________________________________________

## 📋 DECISION CHECKLIST

```text
Before adding validation BEFORE platform call:

□ Does platform have robust validation?
  ✅ YES → TRUST IT (don't duplicate)
  ❌ NO → Validate yourself

□ Are platform errors descriptive and user-friendly?
  ✅ YES → TRUST IT (don't wrap)
  ❌ NO → Add clear error messages

□ Is this business logic or data integrity?
  - Business logic → Validate yourself
  - Data integrity → TRUST platform

□ Does platform already check this constraint?
  ✅ YES → REMOVE your validation (redundant)
  ❌ NO → Keep your validation

□ Is performance critical?
  ✅ YES → TRUST platform (avoid extra IFs)
  ❌ NO → Either is OK

□ Is platform your source of truth?
  ✅ YES → TRUST IT
  ❌ NO → Validate yourself

□ Would you say "I don't trust Microsoft/Java/Python"?
  ❌ NO → Then trust it!
  ✅ YES → Maybe validate (but reconsider platform choice)
```

______________________________________________________________________

## 🎓 PHILOSOPHICAL GUIDANCE

### **Be Bold, Not Defensive**

**Defensive mindset** (leads to over-validation):

- "What if the platform misses this?"
- "Better safe than sorry"
- "I'll add a check just in case"
- **Result**: Slow, redundant code

**Bold mindset** (leads to trusting platform):

- "Platform is robust, it will catch this"
- "If I missed something, platform will tell me"
- "Let platform do its job"
- **Result**: Fast, maintainable code

### **Test, Don't Guard**

Instead of:

```csharp
// ❌ Defensive guards everywhere
if (order != null && order.Total > 0 && order.Customer != null) {
    ProcessOrder(order);
}
```

Do this:

```csharp
// ✅ Trust platform, test edge cases
ProcessOrder(order);  // Platform validates

// In tests:
[Test]
public void ProcessOrder_WithNullOrder_ThrowsException() {
    Assert.Throws<ArgumentNullException>(() => ProcessOrder(null));
}

[Test]
public void ProcessOrder_WithNegativeTotal_ThrowsException() {
    Assert.Throws<DbUpdateException>(() => ProcessOrder(new Order { Total = -100 }));
}
```

______________________________________________________________________

## ⚠️ EXCEPTIONS TO THE RULE

**Do validate BEFORE platform when:**

1. **User Experience** - Want to show ALL errors at once
1. **Performance** - Validation cheaper than platform call
1. **External Systems** - Cross-system checks (CRM, API, etc.)
1. **Business Rules** - Complex logic platform can't enforce
1. **Weak Platform** - Platform validation is poor

**But NEVER duplicate platform validation!**

______________________________________________________________________

## 🎓 KEY TAKEAWAYS

1. **Trust Robust Platforms** - Microsoft, Java, .NET have excellent validation
1. **Avoid Redundant IFs** - Performance matters ("any other IF's slow processes")
1. **Platform is Source of Truth** - Database constraints, data annotations
1. **Descriptive Errors** - Platform errors are often clearer than yours
1. **Be Bold** - Don't second-guess platform standards
1. **Test Edge Cases** - Write tests instead of defensive guards
1. **Validate Business Logic** - But trust platform for data integrity

**The Golden Rule:**

> "If platform validates it robustly, don't validate it again. Be bold."

**User's Wisdom**:

> "We use standard Microsoft posting. If we missed something, they will catch it."
> "Microsoft handles all problems we missed, we should test them before as much as we can, but be bold about it, because, any other IF's, slow processes."

______________________________________________________________________

**See Also**:

- Thin Interface Principle (don't mix validation with processing)
- Error Collection Wrapper Pattern (how to handle platform errors)
- Testing Philosophy (test edge cases instead of defensive guards)
