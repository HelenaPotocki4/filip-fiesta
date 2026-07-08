# Agnostic Pattern: Test Creation Without Understanding

**Date**: February 11, 2026\
**Origin**: BE-terna Retail - BC27 Phase D Testing\
**Applies To**: Any AI-assisted project with automated testing\
**Technology**: Language-agnostic (applies to AL, C#, Java, Python, JavaScript, etc.)

______________________________________________________________________

## 🎯 The Universal Problem

AI agent creates tests that compile but are fundamentally broken because agent:

1. Didn't check existing tests first
1. Didn't understand test framework/libraries
1. Violated testing principles (e.g., "empty database")
1. Imagined data structures without verification
1. Didn't verify compilation/build before claiming "done"
1. Didn't understand what code actually does
1. Created contradictory logic

**Result**: Tests compile ✅ but fail at runtime ❌, waste hours debugging.

______________________________________________________________________

## 📋 The Pattern

### When This Happens:

- Agent is asked to create tests for existing code
- Agent generates test code without researching
- Tests "look right" and compile successfully
- Agent reports: "✅ Tests complete!"
- **But**: Tests will fail when actually run

### Red Flags:

- Agent didn't mention checking existing tests
- Agent created test data from scratch (manual object creation)
- Agent didn't mention test framework documentation
- Agent didn't verify what code actually does
- Agent reports success without compilation proof
- Test data uses hardcoded/fake values

### Real-World Example (AL/Business Central):

**Wrong Pattern**:

```al
// Agent creates fake test data
procedure CreateTestDocument()
    Location.Code := 'FAKE-001';  // Just a string
    Location.Insert();  // No referential integrity!
end;

// Code being tested:
procedure Validate()
    ActualLocation.Get(LocationCode);  // FAILS! Record doesn't exist
end;
```

**Correct Pattern**:

```al
// Use test framework library
procedure CreateTestDocument()
    LibraryWarehouse.CreateLocation(Location);  // Creates actual record
    // Sets up all relationships
    // Ensures referential integrity
end;
```

### Universal Translation:

| Technology                | Wrong Pattern                               | Correct Pattern                           |
| ------------------------- | ------------------------------------------- | ----------------------------------------- |
| **C# / Entity Framework** | `new Customer { Id = 1 }` (fake)            | `TestDataBuilder.CreateCustomer()` (real) |
| **Java / JPA**            | `Customer c = new Customer(); c.setId(1L);` | `CustomerFactory.createValid()`           |
| **Python / SQLAlchemy**   | `customer = Customer(id=1)`                 | `CustomerFactory()` (Factory Boy)         |
| **JavaScript / Jest**     | `{ userId: 'fake123' }`                     | `createTestUser()` (test utilities)       |
| **Ruby / RSpec**          | `User.new(id: 1)`                           | `FactoryBot.create(:user)`                |

______________________________________________________________________

## 🔍 The Seven Failure Patterns (Universal)

### 1. Didn't Check Existing Tests First

**Problem**: Agent writes tests from scratch without learning project patterns.

**Detection**:

```bash
# Before writing tests, check:
find . -name "*Test*" -o -name "*test*" -o -name "*spec*"
```

**Prevention**: Always require agent to find and review existing tests first.

### 2. Didn't Understand Test Framework/Libraries

**Problem**: Agent doesn't use framework's test utilities (factories, fixtures, mocks).

**Examples**:

- **Python**: Should use `pytest fixtures`, `unittest.mock`, `factory_boy`
- **Java**: Should use `JUnit`, `Mockito`, `TestContainers`
- **JavaScript**: Should use `Jest`, `@testing-library`, `faker.js`
- **C#**: Should use `xUnit`, `Moq`, `AutoFixture`
- **Ruby**: Should use `RSpec`, `FactoryBot`, `VCR`
- **AL**: Should use `LibraryInventory`, `LibrarySales`, `LibraryRandom`

**Prevention**: Check project docs for test utility documentation (usually `docs/testing/` or `tests/README.md`).

### 3. Violated Testing Principles

**Universal Principle**: "Tests must work on empty database/clean state"

**Common Violations**:

- Assumes existing data (users, products, config)
- Doesn't clean up after test
- Tests depend on execution order
- Hardcodes IDs that may not exist

**Prevention**: Every test must:

```
Setup → Create ALL needed data
Execute → Run test
Teardown → Clean up ALL created data
```

### 4. Imagined Data Structures Without Verification

**Problem**: Agent writes tests for fields/properties that don't exist.

**Detection**:

```bash
# Check actual schema/structure:
# Database: SELECT * FROM information_schema.columns WHERE table_name = 'users';
# Code: grep "class User" -A 50 src/models/user.py
# API: curl /api/schema
```

**Prevention**: Require agent to check actual structure before writing tests.

### 5. Didn't Verify Compilation/Build

**Problem**: Agent reports "done" without proving tests compile/build.

**Universal Verification Pattern**:

```bash
# Capture build output
output=$(build_command 2>&1)

# Count errors (adjust pattern per language)
errors=$(echo "$output" | grep -i "error" | wc -l)

# Report explicitly
echo "Build result: $errors errors"

# Only claim success if error count = 0
if [ $errors -eq 0 ]; then
    echo "✅ Build successful"
else
    echo "❌ Build failed"
    echo "$output" | grep -i "error"
fi
```

**Prevention**: Require compilation proof before accepting "tests complete".

### 6. Didn't Understand Code Being Tested

**Problem**: Agent assumes what code does without reading it.

**Example (Universal)**:

```python
# Agent assumes empty username is an error
def test_empty_username_fails():
    result = validate_user("")
    assert result.is_error  # WRONG!

# Actual code: empty username is ALLOWED
def validate_user(username):
    if username == "":
        return Success()  # Empty is valid!
    # Only validates if provided
```

**Prevention**: Require agent to quote actual code logic in test comments.

### 7. Created Contradictory Logic

**Problem**: Tests reveal bugs in code being tested, but agent doesn't notice.

**Example**:

```python
# Function 1: Requires username
def check_required_fields(user):
    if not user.username:
        raise ValueError("Username required")

# Function 2 (called right after): Skips if empty
def validate_username(user):
    if not user.username:
        return True  # "Already checked by required fields"
```

**Prevention**: When tests reveal contradictions, investigate root cause.

______________________________________________________________________

## ✅ Prevention Checklist (Universal)

### Before Writing ANY Tests:

```
Research Phase:
□ Found existing tests in same area (find . -name "*Test*")
□ Read project test documentation (docs/testing/, tests/README.md)
□ Identified test framework being used (pytest, Jest, JUnit, etc.)
□ Checked what test utilities exist (factories, fixtures, mocks)
□ Verified actual data structure being tested (schema, class, API)
□ Understood what code ACTUALLY does (read implementation)

Setup Phase:
□ Using framework's test utilities (not manual object creation)
□ Creating real data (not fake IDs/references)
□ Tests work on empty database/clean state
□ Following project's existing test patterns

Verification Phase:
□ Compiled/built with error counting
□ Error count = 0 (showed proof in response)
□ Documented any known limitations
□ Ready for actual execution
```

______________________________________________________________________

## 🛠️ Technology-Specific Adaptations

### Python (pytest)

```python
# ❌ WRONG: Manual creation
def test_user_creation():
    user = User(id=1, name="Test")  # Fake ID!
    assert user.name == "Test"

# ✅ CORRECT: Use factory
def test_user_creation(user_factory):
    user = user_factory.create()  # Real record, clean state
    assert user.name is not None
```

### JavaScript (Jest)

```javascript
// ❌ WRONG: Fake data
test('creates user', () => {
    const user = { id: 1, email: 'fake@test.com' };  // Not in DB!
    expect(validateUser(user)).toBe(true);
});

// ✅ CORRECT: Use test utilities
test('creates user', async () => {
    const user = await createTestUser();  // Real record
    expect(validateUser(user)).toBe(true);
});
```

### Java (JUnit)

```java
// ❌ WRONG: Manual instantiation
@Test
public void testUserCreation() {
    User user = new User();
    user.setId(1L);  // Fake ID!
    assertTrue(user.isValid());
}

// ✅ CORRECT: Use builder/factory
@Test
public void testUserCreation() {
    User user = UserFactory.createValid();  // Real record
    assertTrue(user.isValid());
}
```

### C# (xUnit)

```csharp
// ❌ WRONG: Mock data
[Fact]
public void TestUserCreation()
{
    var user = new User { Id = 1, Name = "Test" };  // Fake!
    Assert.True(user.IsValid());
}

// ✅ CORRECT: Use AutoFixture
[Fact]
public void TestUserCreation()
{
    var user = fixture.Create<User>();  // Real data
    Assert.True(user.IsValid());
}
```

______________________________________________________________________

## 📊 Detection & Diagnosis

### How to Detect This Pattern:

1. **Agent reports tests complete without showing compilation output**

   - Red flag: No error count shown
   - Check: Ask for compilation proof

1. **Agent doesn't mention existing tests**

   - Red flag: Created from scratch without research
   - Check: Ask "Did you review existing tests?"

1. **Test data uses hardcoded values**

   - Red flag: `id: 1`, `code: 'FAKE'`, `email: 'test@test.com'`
   - Check: Look for test framework utilities

1. **Tests assume existing data**

   - Red flag: `User.find(1)` without creating user first
   - Check: Tests should create ALL data they need

1. **Agent didn't verify what code does**

   - Red flag: Test expectations don't match actual code
   - Check: Ask agent to quote code being tested

### Quick Diagnostic Questions:

```
Q: "Did you check existing tests before writing these?"
Expected: "Yes, I found X tests and learned patterns Y"
Red flag: "No" or "I created tests based on specification"

Q: "What test framework utilities did you use?"
Expected: "Used FactoryBot for data, Faker for random values"
Red flag: "Created test data manually"

Q: "What does the code actually do when input is empty?"
Expected: Agent quotes actual code logic
Red flag: "I assume it throws an error"

Q: "Show me the compilation output with error count"
Expected: "Compiled with 0 errors: [output]"
Red flag: "Tests look good" or "Should compile"
```

______________________________________________________________________

## 💡 Best Practices (Universal)

### 1. Test Creation Workflow:

```
STEP 1: Research (mandatory)
- Find existing tests
- Read test docs
- Check test framework
- Verify data structures
- Understand actual code logic

STEP 2: Setup
- Use framework test utilities
- Create real data (no fakes)
- Follow empty database principle
- Match existing patterns

STEP 3: Verification
- Compile/build with error counting
- Show error count = 0
- Document limitations
- Ready for execution
```

### 2. Test Data Creation Hierarchy:

```
1. Framework utilities (BEST)
   - FactoryBot, AutoFixture, Faker, etc.
   - Handles relationships, constraints
   - Ensures data validity

2. Project-specific builders (GOOD)
   - TestDataBuilder, UserFactory, etc.
   - Project-aware utilities
   - Consistent test data

3. Manual creation (AVOID)
   - new Object(), hardcoded values
   - No relationship handling
   - Risk of fake data
```

### 3. Compilation Verification (Universal):

```bash
# Pattern works for any language/build tool

# Capture output
output=$(build_command 2>&1)

# Count errors (adjust regex per language)
# Python: "Error|Traceback"
# Java: "error:"
# JavaScript: "Error:"
# C#: "error CS"
# AL: "error AL"
errors=$(echo "$output" | grep -E "error" | wc -l)

# Report explicitly
echo "Build: $errors errors"
if [ $errors -eq 0 ]; then echo "✅"; fi
```

______________________________________________________________________

## 🎯 Success Criteria

### Tests are "Done" when:

```
✅ Agent found and reviewed existing tests
✅ Agent identified test framework/utilities
✅ Agent verified actual data structures
✅ Agent understands what code actually does
✅ Tests use framework utilities (not manual creation)
✅ Tests create ALL needed data (empty database principle)
✅ Tests compiled/built with 0 errors (proof shown)
✅ Agent documented any known limitations
✅ Tests ready for execution in CI/CD
```

### NOT "Done" when:

```
❌ "Tests look good" - No compilation proof
❌ "Should compile" - Didn't actually compile
❌ Created from scratch without research
❌ Uses hardcoded/fake data
❌ Assumes existing records
❌ Doesn't use test framework utilities
❌ Agent didn't verify code logic
```

______________________________________________________________________

## 📚 Related Patterns

- **Empty Database Testing**: Tests must not assume existing data
- **Test Data Builders**: Framework utilities for creating valid test data
- **Compilation Verification**: Always count errors explicitly before claiming success
- **Test Isolation**: Each test creates and cleans up its own data

______________________________________________________________________

## 🔄 Pattern Evolution

**Version 1.0** (Feb 11, 2026):

- Initial pattern from BC27 Phase D testing failure
- 7 universal failure patterns identified
- Technology-agnostic adaptations for 5+ languages
- Comprehensive prevention checklist

**Future Enhancements**:

- Add more language-specific examples
- Include database migration test patterns
- Add integration test vs unit test guidance
- Include test performance considerations

______________________________________________________________________

## 💬 Discussion Questions

1. **For AI Agents**: "What existing tests did you review before writing these?"
1. **For Coordinators**: "Did the agent show compilation proof with error count?"
1. **For Reviewers**: "Do these tests use project test utilities or manual creation?"
1. **For Teams**: "Is test framework documentation easily discoverable?"

______________________________________________________________________

**Remember**: Tests that compile but fail at runtime waste MORE time than taking 5 minutes to research proper patterns first.
