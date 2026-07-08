# Testing Guide

**Domain**: Testing & Quality Assurance\
**Last Updated**: February 4, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides comprehensive testing patterns, best practices, and requirements for all development projects, regardless of programming language or framework. It presents essential testing patterns and principles for ALL programming languages.

**Target Audience**: GitHub Copilot AI agents implementing features and writing tests

**Related Guides**:

- **Language-Specific Testing**: See `docs/languages/` for language-specific test frameworks
- **AL Testing**: See `AL_LANGUAGE_GUIDE.md` for AL-specific testing patterns
- **Universal Testing**: See `docs/specs/archive/TEST_FRAMEWORK_LEARNINGS_ARCHIVED_2026-03-17.md` for language-agnostic patterns

______________________________________________________________________

## 🎯 Testing Philosophy

### Test YOUR Code, Not the Framework

**CRITICAL RULE**: Only test functionality YOU wrote, not the underlying framework.

**Examples**:

- ✅ Test: Your business logic calculates discount correctly
- ❌ Don't test: Framework's ORM saves to database correctly
- ✅ Test: Your API endpoint returns expected response
- ❌ Don't test: Framework's HTTP routing works
- ✅ Test: Your validation logic rejects invalid input
- ❌ Don't test: Framework's validation library works

**Why**: Testing the framework wastes time, creates brittle tests, and provides false confidence.

______________________________________________________________________

## 📊 Testing Pyramid

**Recommended Distribution**:

- **70% Unit Tests** - Business logic, calculations, transformations
- **20% Integration Tests** - Component interactions, database operations
- **10% End-to-End Tests** - Full user journeys, critical paths

**Why**: Unit tests are fast, reliable, and easy to maintain. E2E tests are slow and fragile.

______________________________________________________________________

## ✅ Test Coverage Goals

| Component               | Target Coverage | Priority |
| ----------------------- | --------------- | -------- |
| Business Logic/Services | 100%            | High     |
| Database Operations     | 95%             | High     |
| Utilities/Helpers       | 100%            | Medium   |
| Presentation Layer      | 60%             | Medium   |
| Configuration           | 50%             | Low      |

**Focus on value**: Cover critical paths and complex logic first.

______________________________________________________________________

## 🧪 Test Structure - AAA Pattern

**Every test should follow**: Arrange → Act → Assert

```
// Example structure (pseudo-code)
test "should_calculate_discount_correctly":
    // Arrange - Set up test data
    price = 100
    discount_percent = 20
    calculator = new DiscountCalculator()
    
    // Act - Execute the operation
    result = calculator.apply_discount(price, discount_percent)
    
    // Assert - Verify the result
    assert result == 80
```

**Benefits**:

- ✅ Clear test structure
- ✅ Easy to understand
- ✅ Easy to maintain

______________________________________________________________________

## 🎭 Critical Test Scenarios (Always Test These)

### 1. Happy Path (Success Scenarios)

```
test "should_create_order_successfully":
    // Valid inputs, expected behavior
    order = create_order(valid_customer, valid_items)
    assert order.status == "Created"
    assert order.total > 0
```

### 2. Error Scenarios (Exceptions, Invalid Input)

```
test "should_reject_negative_price":
    assert_throws(ValidationError):
        create_product(name="Widget", price=-10)
```

### 3. Edge Cases (Empty, Null, Boundary Values)

```
test "should_handle_empty_cart":
    cart = new ShoppingCart()
    assert cart.total == 0
    assert cart.item_count == 0

test "should_handle_max_quantity":
    cart = new ShoppingCart()
    cart.add_item(item, quantity=999999)
    assert cart.total == item.price * 999999
```

### 4. Concurrent Operations (Race Conditions)

```
test "should_handle_concurrent_updates":
    // Two users updating same record simultaneously
    user1_updates_record(record_id, data1)
    user2_updates_record(record_id, data2)
    // Verify: Last write wins OR optimistic locking error
```

### 5. Transaction Rollback

```
test "should_rollback_on_error":
    initial_count = count_records()
    
    assert_throws(Error):
        // Operation that should fail
        create_invalid_record()
    
    // Verify: Database unchanged
    assert count_records() == initial_count
```

______________________________________________________________________

## 🚫 Common Testing Anti-Patterns

### ❌ Testing Implementation Details

```
// BAD - Testing how it works
test "should_call_database_three_times":
    mock_db = mock(Database)
    service.process_order(order)
    assert mock_db.call_count == 3  // Brittle!

// GOOD - Testing what it does
test "should_create_order_with_items":
    order = service.process_order(order_data)
    assert order.exists_in_database()
    assert order.items.count == 2
```

### ❌ Multiple Assertions Testing Different Things

```
// BAD - Test does too much
test "should_do_everything":
    assert user.name == "John"
    assert order.total == 100
    assert email_sent == true
    // Which assertion failed? Why did it fail?

// GOOD - One concept per test
test "should_set_user_name_correctly":
    assert user.name == "John"

test "should_calculate_order_total":
    assert order.total == 100
```

### ❌ Tests Depending on Other Tests

```
// BAD - Test order matters
test "1_create_user":
    user = create_user("john")
    global_user = user  // State leak!

test "2_update_user":
    global_user.update(email="john@example.com")  // Depends on test 1!

// GOOD - Each test independent
test "should_create_user":
    user = create_user("john")
    assert user.name == "john"

test "should_update_user":
    user = create_user("john")  // Create own data
    user.update(email="john@example.com")
    assert user.email == "john@example.com"
```

______________________________________________________________________

## 🏗️ Test Data Management

### Principle: Tests Must Work on Empty Database

**Why**: Production-like conditions, no hidden dependencies

**Pattern**: Create ALL required data in test setup

```
test "should_post_order":
    // Arrange - Create complete test environment
    customer = create_test_customer()
    product = create_test_product()
    location = create_test_location()
    posting_setup = create_test_posting_setup()
    
    // Act
    order = create_order(customer, product, location)
    result = post_order(order)
    
    // Assert
    assert result.success
```

### Test Data Patterns

**1. Factories**

```
class TestDataFactory:
    def create_customer(name="Test Customer"):
        return Customer(
            name=name,
            email=f"{name.lower()}@test.com",
            status="Active"
        )
```

**2. Builders**

```
order = OrderBuilder()
    .with_customer(customer)
    .with_item(item, quantity=2)
    .with_discount(10)
    .build()
```

**3. Fixtures (Use Sparingly)**

```
@fixture
def sample_customer():
    return create_customer("John Doe")

test "should_process_order"(sample_customer):
    order = create_order(sample_customer)
```

______________________________________________________________________

## 🔄 Test Isolation

**CRITICAL**: Each test must be independent

**Why**: Tests that depend on each other are fragile and hard to debug

**How**:

1. **No shared mutable state** between tests
1. **Clean up after each test** (or use transaction rollback)
1. **Create own test data** (don't rely on other tests)
1. **Tests pass in ANY order**

**Pattern**:

```
class TestSuite:
    def setup():
        // Run BEFORE each test
        this.db = create_test_database()
        this.clear_all_data()
    
    def teardown():
        // Run AFTER each test
        this.db.rollback()
        this.clear_cache()
    
    test "should_create_user":
        // Isolated - creates own data
        user = create_user("test")
        assert user.exists()
```

______________________________________________________________________

## 🎯 Mocking & Test Doubles

**When to Mock**:

- ✅ External services (APIs, payment gateways)
- ✅ Slow operations (file I/O, network calls)
- ✅ Non-deterministic operations (random, date/time)
- ✅ Side effects you can't verify (email, SMS)

**When NOT to Mock**:

- ❌ Database operations (use test database)
- ❌ Your own business logic (defeats purpose)
- ❌ Simple value objects
- ❌ Framework features (trust the framework)

**Example**:

```
test "should_send_welcome_email":
    // Mock external email service
    mock_email = mock(EmailService)
    user_service = UserService(email_service=mock_email)
    
    user_service.register_user("john@example.com")
    
    assert mock_email.send_called_once()
    assert mock_email.recipient == "john@example.com"
```

______________________________________________________________________

## 📋 Test Naming Conventions

**Pattern**: `should_[expected_behavior]_when_[condition]`

**Examples**:

- ✅ `should_calculate_total_when_items_added`
- ✅ `should_throw_error_when_price_negative`
- ✅ `should_return_empty_list_when_no_results`

**Benefits**:

- Test name documents expected behavior
- Easy to understand what failed
- Self-documenting test suite

______________________________________________________________________

## 🚀 Performance Testing Considerations

**When to Performance Test**:

- ✅ Critical path operations (checkout, payment)
- ✅ Batch operations (imports, exports)
- ✅ Database queries (N+1 problems)
- ✅ API endpoints (response time)

**How**:

```
test "should_handle_large_dataset_efficiently":
    // Arrange
    items = create_items(count=10000)
    start_time = now()
    
    // Act
    result = process_items(items)
    duration = now() - start_time
    
    // Assert
    assert duration < 5_seconds
    assert result.count == 10000
```

______________________________________________________________________

## 🎯 Integration Testing Patterns

**Database Integration Tests**:

```
test "should_persist_customer_to_database":
    customer = create_customer("John")
    repository.save(customer)
    
    // Query database directly
    retrieved = repository.find_by_id(customer.id)
    assert retrieved.name == "John"
```

**API Integration Tests**:

```
test "should_create_customer_via_api":
    response = http_post("/api/customers", {
        name: "John",
        email: "john@example.com"
    })
    
    assert response.status == 201
    assert response.body.name == "John"
    
    // Verify in database
    customer = find_customer(response.body.id)
    assert customer.exists()
```

______________________________________________________________________

## 🔧 Test Maintenance

**Keep Tests Clean**:

- ✅ Refactor test code like production code
- ✅ Extract common setup to helper functions
- ✅ Remove obsolete tests
- ✅ Update tests when requirements change

**When Tests Fail**:

1. **Don't ignore** - Fix or remove
1. **Investigate why** - Bug or outdated test?
1. **Update or fix** - Keep tests green
1. **Never commit broken tests**

______________________________________________________________________

## 📚 Language-Specific Testing Frameworks

See language-specific guides for framework details:

- **Python**: pytest, unittest
- **JavaScript/TypeScript**: Jest, Mocha, Jasmine
- **Java**: JUnit, TestNG
- **C#**: NUnit, xUnit, MSTest
- **AL Language**: AL Test Tool (see AL_TESTING_PATTERNS.md)
- **Ruby**: RSpec, Minitest
- **Go**: testing package
- **PHP**: PHPUnit

______________________________________________________________________

## ✅ Testing Checklist

Before committing:

- [ ] All tests pass locally
- [ ] New code has tests (meets coverage goals)
- [ ] Tests follow AAA pattern
- [ ] Tests are isolated (pass in any order)
- [ ] Tests work on empty database
- [ ] No flaky tests (non-deterministic failures)
- [ ] Test names are descriptive
- [ ] No testing anti-patterns used

______________________________________________________________________

## Navigation

**↑ Back to**: [Main Copilot Instructions](../../.github/copilot-instructions.md)\
**→ See also**: [Domain Guides README](./README.md)\
**→ See also**: [Language Guides](../languages/) (AL, Python, C#, Java, TypeScript)\
**→ See also**: [Test Framework Learnings](../specs/archive/TEST_FRAMEWORK_LEARNINGS_ARCHIVED_2026-03-17.md)

______________________________________________________________________

**Last Updated**: February 4, 2026\
**Maintained by**: GitHub Copilot Optimization Initiative
