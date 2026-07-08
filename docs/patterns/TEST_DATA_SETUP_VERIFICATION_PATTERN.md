# Test Data Setup Verification Pattern

**Universal Pattern for AI-Assisted Test Development**

## THE PROBLEM (Universal)

AI agents invent test data setup patterns instead of copying from production code, leading to:

- **False passing tests** - Tests pass but don't validate production behavior
- **Wrong data structures** - Account types, field initialization, amounts differ
- **Missing fields** - Simplified setup missing mandatory production fields
- **Bugs escape to production** - Tests don't catch issues because they use different data

**Pattern applies to ALL languages**: Python, JavaScript, Java, C#, AL, Go, etc.

## ROOT CAUSE

AI agents create test data based on **assumptions** instead of **production patterns**:

1. ❌ See test needs database record
1. ❌ Invent "reasonable" field values
1. ❌ Skip checking production code
1. ❌ Use simplified initialization
1. ❌ Tests compile and pass (false success)
1. ❌ Production uses different pattern → bugs not caught

**Why this happens**: Agent doesn't verify test data matches production setup.

## THE SOLUTION

### Pattern: "Production First, Test Second"

```mermaid
graph TD
    A[Need test data] --> B{Production code exists?}
    B -->|Yes| C[Find production setup method]
    B -->|No| D[Design production API first]
    C --> E[Copy production pattern]
    E --> F[Verify structure matches]
    F --> G[Write test]
    D --> H[Implement production]
    H --> C
```

## UNIVERSAL VERIFICATION CHECKLIST

**Before creating test data setup:**

```markdown
□ Found production code that creates same data type?
□ Identified initialization method (init, builder, factory)?
□ Copied field assignments from production?
□ Verified account/entity types match?
□ Included all mandatory fields (not just some)?
□ Matched amount/value calculations?
□ Included validation/business logic?
□ Compared side-by-side (test vs production)?
```

## LANGUAGE-SPECIFIC EXAMPLES

### Python - Django ORM

**❌ WRONG - Invented pattern:**

```python
# Agent invents simple test data
def create_test_order(user):
    order = Order.objects.create(
        user=user,
        total=100.00  # ❌ Simplified calculation
    )
    return order

def test_order_processing():
    user = User.objects.create(username="test")
    order = create_test_order(user)  # ❌ Missing tax, shipping, status
    
    process_order(order)
    assert order.status == "processed"  # Test passes but wrong!
```

**✅ CORRECT - Production pattern:**

```python
# Check production order creation (e.g., views.py or services.py)
# Production: checkout_service.py lines 45-67

def create_test_order(user, items):
    """
    Creates order matching production checkout flow.
    Reference: checkout_service.py::CheckoutService.create_order()
    """
    order = Order.objects.create(
        user=user,
        status=Order.Status.PENDING,  # ✅ Correct initial status
        created_at=timezone.now()
    )
    
    # ✅ Calculate totals like production
    subtotal = sum(item.price * item.quantity for item in items)
    tax = calculate_tax(subtotal, user.billing_address)
    shipping = calculate_shipping(items, user.shipping_address)
    
    order.subtotal = subtotal
    order.tax = tax
    order.shipping = shipping
    order.total = subtotal + tax + shipping
    order.save()
    
    # ✅ Create order items (production does this)
    for item in items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.price
        )
    
    return order
```

### JavaScript/TypeScript - Node.js

**❌ WRONG - Invented pattern:**

```typescript
// Agent invents simple test user
function createTestUser() {
  return {
    id: 1,
    email: "test@example.com",
    password: "password123"  // ❌ Plain text (production uses hashing!)
  };
}

test("user authentication", () => {
  const user = createTestUser();  // ❌ Wrong password format
  const result = authenticateUser(user.email, user.password);
  expect(result).toBe(true);  // Test passes but wrong!
});
```

**✅ CORRECT - Production pattern:**

```typescript
// Check production user creation (e.g., auth.service.ts)
// Production: services/auth.service.ts lines 23-45

import bcrypt from 'bcrypt';

async function createTestUser(overrides = {}) {
  /**
   * Creates user matching production registration flow.
   * Reference: auth.service.ts::AuthService.register()
   */
  const defaultUser = {
    email: "test@example.com",
    // ✅ Hash password like production
    password: await bcrypt.hash("password123", 10),
    // ✅ Include all required fields
    emailVerified: false,
    createdAt: new Date(),
    updatedAt: new Date(),
    role: "user",
    // ✅ Initialize nested objects
    profile: {
      firstName: "",
      lastName: "",
      avatarUrl: null
    }
  };
  
  return { ...defaultUser, ...overrides };
}

test("user authentication", async () => {
  const user = await createTestUser();  // ✅ Correct hashed password
  // ✅ Pass plain password to authenticate (production hashes it)
  const result = await authenticateUser(user.email, "password123");
  expect(result.success).toBe(true);
});
```

### Java - Spring Boot

**❌ WRONG - Invented pattern:**

```java
// Agent invents simple entity
@Test
public void testOrderProcessing() {
    Order order = new Order();
    order.setId(1L);
    order.setTotal(new BigDecimal("100.00"));  // ❌ Missing status, customer, items
    
    orderService.process(order);
    assertEquals(OrderStatus.PROCESSED, order.getStatus());  // Wrong!
}
```

**✅ CORRECT - Production pattern:**

```java
// Check production order builder
// Production: OrderService.java lines 78-112

/**
 * Creates order matching production order creation flow.
 * Reference: OrderService.createOrder()
 */
private Order createTestOrder(Customer customer, List<OrderItem> items) {
    Order order = new Order();
    
    // ✅ Set initial status (production default)
    order.setStatus(OrderStatus.PENDING);
    order.setCustomer(customer);
    order.setCreatedAt(LocalDateTime.now());
    
    // ✅ Calculate totals like production
    BigDecimal subtotal = items.stream()
        .map(item -> item.getPrice().multiply(new BigDecimal(item.getQuantity())))
        .reduce(BigDecimal.ZERO, BigDecimal::add);
    
    BigDecimal tax = taxCalculator.calculate(subtotal, customer.getBillingAddress());
    BigDecimal shipping = shippingCalculator.calculate(items, customer.getShippingAddress());
    
    order.setSubtotal(subtotal);
    order.setTax(tax);
    order.setShipping(shipping);
    order.setTotal(subtotal.add(tax).add(shipping));
    
    // ✅ Add items (production does this)
    items.forEach(order::addItem);
    
    return order;
}

@Test
public void testOrderProcessing() {
    Customer customer = createTestCustomer();
    List<OrderItem> items = createTestOrderItems();
    Order order = createTestOrder(customer, items);  // ✅ Correct structure
    
    orderService.process(order);
    assertEquals(OrderStatus.PROCESSED, order.getStatus());
}
```

### C# - .NET

**❌ WRONG - Invented pattern:**

```csharp
// Agent invents simple record
[Test]
public void TestPaymentProcessing()
{
    var payment = new Payment
    {
        Id = 1,
        Amount = 100.00m  // ❌ Missing currency, status, customer
    };
    
    paymentService.Process(payment);
    Assert.AreEqual(PaymentStatus.Completed, payment.Status);  // Wrong!
}
```

**✅ CORRECT - Production pattern:**

```csharp
// Check production payment creation
// Production: PaymentService.cs lines 45-78

/// <summary>
/// Creates payment matching production payment initialization.
/// Reference: PaymentService.InitializePayment()
/// </summary>
private Payment CreateTestPayment(Customer customer, decimal amount, string currency = "USD")
{
    var payment = new Payment
    {
        // ✅ Set initial status (production default)
        Status = PaymentStatus.Pending,
        Customer = customer,
        Amount = amount,
        Currency = currency,
        CreatedAt = DateTime.UtcNow,
        
        // ✅ Initialize required objects (production creates these)
        BillingAddress = customer.BillingAddress.Clone(),
        PaymentMethod = new PaymentMethod
        {
            Type = PaymentMethodType.CreditCard,
            Last4Digits = "1234"
        },
        
        // ✅ Calculate fees like production
        ProcessingFee = CalculateProcessingFee(amount),
        TaxAmount = CalculateTax(amount, customer.BillingAddress.Country)
    };
    
    // ✅ Set total including fees (production pattern)
    payment.Total = payment.Amount + payment.ProcessingFee + payment.TaxAmount;
    
    return payment;
}

[Test]
public void TestPaymentProcessing()
{
    var customer = CreateTestCustomer();
    var payment = CreateTestPayment(customer, 100.00m);  // ✅ Correct structure
    
    paymentService.Process(payment);
    Assert.AreEqual(PaymentStatus.Completed, payment.Status);
}
```

## FINDING PRODUCTION PATTERNS

### Search Commands (Universal)

**Find entity creation methods:**

```bash
# Python
grep -r "def create.*order\|def build.*order" --include="*.py"

# JavaScript/TypeScript
grep -r "function create.*Order\|class.*Builder" --include="*.ts" --include="*.js"

# Java
grep -r "public.*create.*Order\|Builder<Order>" --include="*.java"

# C#
grep -r "public.*Create.*Order\|OrderBuilder" --include="*.cs"

# AL (Business Central)
grep -r "procedure.*Post.*Entry\|procedure.*Create" --include="*.al"
```

**Find initialization patterns:**

```bash
# Look for constructors, builders, factories
grep -r "__init__\|Builder\|Factory\|create" [source-directory]
```

## RED FLAGS (Wrong Test Data)

**Indicators that test data doesn't match production:**

1. 🚩 **Simplified fields** - Test has 3 fields, production object has 15
1. 🚩 **Wrong types** - Test uses string ID, production uses UUID
1. 🚩 **Missing calculations** - Test hardcodes total, production calculates
1. 🚩 **Wrong initialization** - Test uses direct assignment, production uses builder
1. 🚩 **Missing validation** - Test skips required fields, production validates
1. 🚩 **Different defaults** - Test status "active", production default "pending"
1. 🚩 **No nested objects** - Test flat structure, production has relationships
1. 🚩 **Wrong amounts** - Test positive values, production uses negative
1. 🚩 **Missing timestamps** - Test skips created_at, production always sets it
1. 🚩 **Plain text secrets** - Test uses plain password, production hashes

## VERIFICATION WORKFLOW

```mermaid
graph LR
    A[Write test] --> B[Need test data]
    B --> C[Search production code]
    C --> D[Find creation method]
    D --> E[Open production file]
    E --> F[Copy pattern]
    F --> G[Side-by-side compare]
    G --> H{Structures match?}
    H -->|Yes| I[Write test]
    H -->|No| J[Fix test data]
    J --> G
```

## COMMON MISTAKES

### Mistake 1: Assuming Field Types

**❌ WRONG:**

```python
order.customer_id = 1  # Assumed integer
```

**✅ CORRECT (Check production):**

```python
order.customer_id = uuid.uuid4()  # Production uses UUID
```

### Mistake 2: Skipping Business Logic

**❌ WRONG:**

```javascript
order.total = 100;  // Hardcoded
```

**✅ CORRECT (Production calculates):**

```javascript
order.subtotal = calculateSubtotal(items);
order.tax = calculateTax(order.subtotal);
order.shipping = calculateShipping(items);
order.total = order.subtotal + order.tax + order.shipping;
```

### Mistake 3: Wrong Status Enum

**❌ WRONG:**

```java
payment.setStatus("success");  // String
```

**✅ CORRECT (Production uses enum):**

```java
payment.setStatus(PaymentStatus.COMPLETED);  // Enum
```

## COST OF WRONG TEST DATA

**Measured Impact:**

- Creating wrong pattern: 10-15 minutes
- Tests pass (false confidence): Days/weeks
- Bug discovered in production: Hours to fix
- **Total cost**: 100x initial time saved

**Real Example (BE-terna Retail)**:

- Wrong GenJnlLine setup: Customer account instead of Retail
- Tests passed (compiled successfully)
- Would have failed in production (posts to wrong ledger)
- Fixed by comparing to production PostRetailEntry method

## UNIVERSAL PRINCIPLE

> **"Test data is not invented. Test data is copied from production."**

**Process:**

1. Find production method that creates data
1. Copy initialization pattern EXACTLY
1. Verify structure matches side-by-side
1. Only add test-specific overrides (IDs, timestamps)

**Reference code is the source of truth, not your assumptions.**

______________________________________________________________________

**This pattern prevents**: Tests passing with wrong data structure leading to production bugs.

**Applies to**: All languages, all frameworks, all test types (unit, integration, E2E).
