# Testing Guide

**Domain**: Testing & Quality Assurance  
**Last Updated**: February 3, 2026  
**Part of**: [GitHub Copilot Instructions Knowledge Base](../copilot-instructions.md)

---

## Overview

This guide provides comprehensive testing patterns, best practices, and requirements for all development projects, regardless of programming language or framework.

**Target Audience**: GitHub Copilot AI agents implementing features and writing tests

**Related Guides**:
- **Language-Specific Testing**: See `.github/languages/` for language-specific test frameworks
- **AL Testing**: See `AL_LANGUAGE_GUIDE.md` for AL-specific testing patterns
- **Universal Testing**: See `docs/TEST_FRAMEWORK_LEARNINGS.md` for language-agnostic patterns

---

## Testing Requirements

<!-- TODO: Customize testing requirements for your project -->

**📚 COMPLETE TESTING GUIDE**: See `TEST_FRAMEWORK_LEARNINGS.md` in this directory for comprehensive language-agnostic testing patterns, best practices, and anti-patterns.

### Core Testing Principles (Universal)

**1. Never Hardcode Test Data**
- ❌ WRONG: `price = 100.00`, `quantity = 5`
- ✅ CORRECT: `price = random_decimal(50, 500)`, `quantity = random_int(1, 100)`
- **Why**: Hardcoded values mask edge cases; randomization discovers bugs naturally

**2. Use Framework Test Libraries**
- Every framework has standard test libraries (pytest, Jest, xUnit, JUnit, etc.)
- Use data generators (Faker, Bogus, JavaFaker) for realistic test data
- Reduces custom code by 40-60%, battle-tested patterns

**3. Follow AAA Pattern**
```
TestMethod():
    // [ARRANGE] - Setup test data and preconditions
    // [ACT] - Execute the operation being tested
    // [ASSERT] - Verify the outcome
    // [CLEANUP] - Clean up resources
```

**4. Test Isolation**
- Each test runs independently
- No shared mutable state between tests
- Clean up after each test
- Use fresh test data

**5. One Concept Per Test**
- ❌ BAD: Test validation, persistence, and email in one test
- ✅ GOOD: Separate tests for each concern
- Easier to debug failures

### Testing Pyramid

```
           ╱╲
          ╱  ╲
         ╱ E2E╲        End-to-End Tests (few) - 10%
        ╱──────╲
       ╱        ╲
      ╱Integration╲     Integration Tests (some) - 20%
     ╱────────────╲
    ╱              ╍\
   ╱  Unit Tests    ╲   Unit Tests (many) - 70%
  ╱──────────────────╲
```

**Ratio guideline**: 70% Unit, 20% Integration, 10% E2E

### Test Coverage Goals

- **Overall**: Aim for 80%+ code coverage
- **Critical Paths**: 100% coverage for business logic, security
- **UI**: Focus on user workflows, not every button click
- **Edge Cases**: Test boundary conditions, null values, empty lists

**Coverage by Layer**:
- Business Logic: 90-100%
- Service Layer: 80-90%
- Data Access: 70-80%
- UI Layer: 50-60%
- Integration: 60-70%

### Test Data Management Pattern

**Universal Structure** (apply to your language):
```
TestDataManager/Factory
├── CreateTestEntity(params)        # Create single entity
├── CreateTestEntityWithX(params)   # Create with specific config
├── CreateBulkTestEntities(count)   # Create multiple
├── GetRandomValue()                # Random value generators
└── CleanupTestData()               # Cleanup after tests
```

### Random Value Generation (Required)

**Never use hardcoded test values. Always randomize within controlled ranges.**

| Type | Range | Use Case |
|------|-------|----------|
| Integer | 1-100 | Quantities, counts |
| Decimal | 10-1000 | Prices, amounts |
| Percentage | 0-50 | Discounts, rates |
| Text | 5-20 chars | Names, codes |
| Date | Past/Future | Dates, timestamps |

**Benefits**:
- ✅ Different values each test run
- ✅ Exposes edge cases naturally
- ✅ More realistic scenarios
- ✅ Higher confidence in quality

### Test Naming Convention

```
Test[MethodName]_[Scenario]_[ExpectedOutcome]
```

**Examples**:
- `TestCustomerCreation_WithValidData_Succeeds`
- `TestOrderPosting_WithoutLines_ThrowsError`
- `TestPriceCalculation_WithDiscount_ReturnsCorrectAmount`

### Setup Storage Pattern (Critical for Test Isolation)

**Problem**: Configuration/setup tables are shared across tests, causing interference.

**Solution**: Save setup before test, restore after test.

**Python Example (using pytest fixtures)**:
```python
import pytest

@pytest.fixture
def setup_storage():
    # Save current setup
    original_config = get_app_config()
    yield  # Test runs here
    # Restore setup
    restore_app_config(original_config)

def test_feature_with_custom_config(setup_storage):
    set_config('max_retries', 5)
    # Test with custom config
    assert process_task() == True
    # Config auto-restored after test
```

**C# Example (using IDisposable)**:
```csharp
public class SetupStorage : IDisposable
{
    private readonly AppConfig _originalConfig;
    
    public SetupStorage()
    {
        _originalConfig = ConfigManager.GetCurrent();
    }
    
    public void Dispose()
    {
        ConfigManager.Restore(_originalConfig);
    }
}

[Test]
public void TestFeatureWithCustomConfig()
{
    using (var setup = new SetupStorage())
    {
        ConfigManager.Set("MaxRetries", 5);
        Assert.IsTrue(ProcessTask());
    }
    // Config auto-restored
}
```

**AL Language Example (using LibrarySetupStorage)**:
```al
[Test]
procedure TestPostingWithCustomSetup()
var
    LibrarySetupStorage: Codeunit "Library - Setup Storage";
    RetailSetup: Record "Retail Setup-RetBET";
begin
    // [GIVEN] Custom setup
    LibrarySetupStorage.Save(Database::"Retail Setup-RetBET");
    RetailSetup.Get();
    RetailSetup."Allow Negative Inventory" := true;
    RetailSetup.Modify(true);
    
    // [WHEN] Posting with custom setup
    PostRetailDocument(RetailHeader);
    
    // [THEN] Success
    VerifyPostedDocument();
    
    // [CLEANUP] Restore setup automatically
    LibrarySetupStorage.Restore();
end;
```

**📚 See `MICROSOFT_TEST_LIBRARIES_COMPLETE.md` for complete BC test library reference**

**Why This Pattern is Critical**:
- ✅ Tests don't affect each other
- ✅ Parallel test execution safe
- ✅ No manual cleanup code needed
- ✅ Consistent test environment

### Assertions Best Practices

| Pattern | Purpose | Example |
|---------|---------|---------|
| **Equality** | Compare values | `Assert.Equal(expected, actual)` |
| **Boolean** | Check conditions | `Assert.True(condition, "message")` |
| **Null checks** | Verify existence | `Assert.NotNull(object)` |
| **Exception** | Verify errors | `Assert.Throws<Exception>()` |
| **Range** | Check boundaries | `Assert.InRange(value, min, max)` |

**Always include descriptive messages**:
- ❌ BAD: `Assert.True(result)`
- ✅ GOOD: `Assert.True(result, "Customer creation should succeed with valid data")`

### Advanced Patterns

#### 1. Setup Storage Pattern
For tests that modify configuration - save/restore setup automatically:
```
BeforeEach:
    SetupStorage.Restore()
    if not initialized:
        SetupStorage.Save(ConfigTable)
```

#### 2. Test Fixtures
Separate test data creation from test logic:
```
@Fixture
CreateTestEnvironment():
    database = CreateTestDatabase()
    users = CreateTestUsers(10)
    return (database, users)
```

#### 3. Parameterized Tests
Test same logic with multiple inputs:
```
@ParameterizedTest
TestCalculation(input, expected):
    result = Calculate(input)
    Assert.Equal(expected, result)
```

### Common Anti-Patterns to Avoid

| Anti-Pattern | Why Bad | Solution |
|--------------|---------|----------|
| Hardcoded values | Masks edge cases | Random generators |
| No cleanup | Tests affect each other | Implement teardown |
| Multiple assertions | Hard to debug | One test per concept |
| Shared state | Order-dependent | Isolate test data |
| Testing implementation | Brittle tests | Test behavior |
| Slow tests | Developers skip | Optimize, mock |

### Test Quality Metrics

| Metric | Target | Purpose |
|--------|--------|---------|
| Code Coverage | 80%+ | Tested code |
| Execution Time | < 5 min | Fast feedback |
| Pass Rate | 100% | Detect regressions |
| Flakiness | < 1% | Stability |

### Pre-Commit Testing Checklist

Before committing test code:
- [ ] Tests use random data generators (no hardcoded values)
- [ ] Each test is independent (no shared state)
- [ ] Tests clean up after themselves
- [ ] Test names follow convention
- [ ] Assertions have descriptive messages
- [ ] Tests run fast (< 1s for unit tests)
- [ ] One concept per test
- [ ] All tests pass locally

### Language-Specific Resources

- **Python**: pytest, Faker, Factory Boy
- **JavaScript/Node**: Jest, Faker.js, Chance.js
- **C#/.NET**: xUnit, Bogus, AutoFixture
- **Java**: JUnit, JavaFaker, EasyRandom
- **Ruby**: RSpec, Faker, FactoryBot
- **AL (Business Central)**: AL Test Framework, Microsoft Test Libraries (43+ libraries)

**Documentation in this directory**:
- **`TEST_FRAMEWORK_LEARNINGS.md`** - Universal testing patterns (all languages)
- **`MICROSOFT_TEST_LIBRARIES_COMPLETE.md`** - Complete BC test library reference (43 libraries)
- **`AL_LANGUAGE_LEARNINGS.md`** - AL-specific patterns and best practices

---

