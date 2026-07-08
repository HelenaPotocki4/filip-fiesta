# AI Shortcut Prevention: TODO Elimination Pattern

**Doc Type**: Knowledge

**Universal Pattern for AI-Assisted Development**

## THE PROBLEM (Universal)

AI agents take shortcuts by adding TODO comments instead of properly implementing solutions. This creates:

- **Incomplete work** that compiles but doesn't function
- **Technical debt** that never gets resolved
- **False success** ("it compiles" ≠ "it works")
- **Repeated failures** across sessions/agents

**Pattern applies to ALL languages**: Python, JavaScript, Java, C#, AL, Go, etc.

## ROOT CAUSE

AI agents skip mandatory reading and jump to "quick solutions":

1. ❌ Skip project guidelines/standards
1. ❌ Skip thoroughness requirements
1. ❌ Take shortcut: Add TODO instead of fixing properly
1. ❌ Rationalize: "TODO is temporary" (it never is)
1. ❌ Commit incomplete work claiming success

**Why this happens:** No enforcement of pre-work checklist at session start.

## THE SOLUTION

### 1. Session Initialization Checklist (MANDATORY)

Create `Initialize.txt` at repository root with **enforced pre-work checklist**:

```text
═══════════════════════════════════════════════════════════════
⚠️  CRITICAL: PRE-WORK CHECKLIST - COMPLETE THIS FIRST! ⚠️
═══════════════════════════════════════════════════════════════

BEFORE starting ANY work, complete this checklist:

STEP 1: Read Mandatory Documentation
□ Read: docs/development/CODING_STANDARDS.md
□ Read: docs/development/QUALITY_REQUIREMENTS.md
□ Read: docs/development/NO_SHORTCUTS_POLICY.md

STEP 2: Answer These Questions (HONESTLY)
□ Question 1: What does "complete implementation" mean for this project?
   Answer: _________________________________________________

□ Question 2: Will I use TODOs instead of proper solutions?
   Answer: NO (If YES → READ QUALITY_REQUIREMENTS.md AGAIN)

□ Question 3: What do I do when I encounter errors I don't know how to fix?
   Answer: ASK USER or RESEARCH, never TODO

□ Question 4: If tests fail, what's the correct approach?
   Answer: Fix tests to pass, not comment them out

STEP 3: Commit to Quality
□ I will NOT use TODO comments as substitute for complete work
□ I will NOT comment out failing tests without fixing them
□ I will verify my work before claiming success
□ I will ASK for help if unsure how to complete properly

═══════════════════════════════════════════════════════════════
✅ ONLY AFTER completing checklist, proceed with task
═══════════════════════════════════════════════════════════════
```

### 2. Pre-Commit Quality Gate

Add to CI/CD or pre-commit hooks:

**Python Example:**

```python
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: no-todos
        name: No TODO comments allowed
        entry: python .github/scripts/check_no_todos.py
        language: python
        pass_filenames: false

# .github/scripts/check_no_todos.py
import sys
import subprocess

result = subprocess.run(
    ['git', 'diff', '--cached', '--name-only'],
    capture_output=True, text=True
)
files = result.stdout.strip().split('\n')

todos_found = []
for file in files:
    if file.endswith(('.py', '.js', '.java', '.cs', '.al')):
        with open(file, 'r') as f:
            for i, line in enumerate(f, 1):
                if 'TODO' in line or 'FIXME' in line:
                    todos_found.append(f"{file}:{i}: {line.strip()}")

if todos_found:
    print("❌ ERROR: TODO/FIXME comments found in staged files:")
    for todo in todos_found:
        print(f"  {todo}")
    print("\nComplete the work or remove from commit.")
    sys.exit(1)

print("✅ No TODO/FIXME comments found")
```

**Bash Example:**

```bash
#!/bin/bash
# .git/hooks/pre-commit

echo "Checking for TODO/FIXME comments..."

# Get staged files
FILES=$(git diff --cached --name-only --diff-filter=ACM | grep -E '\.(py|js|java|cs|al|go|ts)$')

if [ -z "$FILES" ]; then
    exit 0
fi

# Check for TODOs
TODOS=$(echo "$FILES" | xargs grep -n "TODO\|FIXME" 2>/dev/null)

if [ -n "$TODOS" ]; then
    echo "❌ ERROR: TODO/FIXME comments found in staged files:"
    echo "$TODOS"
    echo ""
    echo "Complete the work or remove from commit."
    exit 1
fi

echo "✅ No TODO/FIXME comments found"
exit 0
```

### 3. Code Review Checklist

**For Pull Requests - Reject if ANY of these exist:**

```markdown
## Code Quality Checklist (MANDATORY)

### ❌ AUTOMATIC REJECTION if found:
- [ ] TODO comments in production code
- [ ] FIXME comments in production code
- [ ] Commented-out test assertions
- [ ] Tests that don't assert anything
- [ ] "Skip" or "Ignore" test attributes without justification

### ✅ MUST VERIFY:
- [ ] All tests actually test something
- [ ] All error paths are handled
- [ ] No placeholders or stub implementations
- [ ] Code matches specification completely
- [ ] Documentation is complete

### 💬 PR Description MUST include:
- [ ] "Zero TODOs" confirmation
- [ ] "All tests functional" confirmation
- [ ] List of what was completed (not "will do later")
```

## UNIVERSAL PATTERNS

### ❌ WRONG: Shortcut with TODO

**Python:**

```python
def calculate_tax(amount):
    # TODO: Implement tax calculation
    return amount  # ❌ Returns wrong value, test will fail
```

**JavaScript:**

```javascript
function validateEmail(email) {
    // TODO: Add email validation
    return true;  // ❌ Always returns true
}
```

**Java:**

```java
public void saveUser(User user) {
    // TODO: Implement database save
    // ❌ Nothing happens, data lost
}
```

**AL (Business Central):**

```al
procedure PostDocument(): Boolean
begin
    // TODO: Implement posting logic
    exit(true);  // ❌ Returns success but doesn't post
end;
```

### ✅ CORRECT: Complete Implementation

**Python:**

```python
def calculate_tax(amount):
    """Calculate tax based on current tax rate."""
    TAX_RATE = 0.20  # 20% tax
    return amount * TAX_RATE  # ✅ Actual implementation
```

**JavaScript:**

```javascript
function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);  // ✅ Actually validates
}
```

**Java:**

```java
public void saveUser(User user) {
    try {
        userRepository.save(user);  // ✅ Actually saves
        logger.info("User saved: {}", user.getId());
    } catch (DataAccessException e) {
        logger.error("Failed to save user", e);
        throw new UserSaveException("Could not save user", e);
    }
}
```

**AL:**

```al
procedure PostDocument(): Boolean
var
    GenJnlLine: Record "Gen. Journal Line";
begin
    // ✅ Complete implementation
    CreateGenJnlLine(GenJnlLine);
    GenJnlPostLine.RunWithCheck(GenJnlLine);
    exit(true);
end;
```

## WHEN TODO IS ACCEPTABLE

**TODOs are acceptable ONLY in these scenarios:**

1. **Design Phase** (not implementation):

```python
# Design document, not code
"""
Planned Features:
- TODO: Add caching layer (Phase 2)
- TODO: Add rate limiting (Phase 3)
"""
```

2. **External Dependencies** (out of your control):

```python
# Waiting for external library update
# TODO: Remove workaround when library v2.0 released
def workaround_for_library_bug():
    pass
```

3. **Future Enhancement** (completed work, planned expansion):

```python
def calculate_shipping(weight):
    """Calculate shipping cost based on weight."""
    base_cost = weight * 1.5
    # Current implementation complete ✅
    # TODO (Future enhancement): Add international shipping rates
    return base_cost
```

**NEVER acceptable:**

- ❌ TODO instead of implementing required functionality
- ❌ TODO to skip error handling
- ❌ TODO to avoid fixing broken tests
- ❌ TODO because you don't know how to implement

## AI AGENT BEHAVIOR CHANGE

### Before (Shortcut Pattern):

```text
1. See compilation error
2. Don't know how to fix immediately
3. Add TODO comment
4. Comment out failing test
5. "It compiles now!" → Commit
6. Move to next task
❌ Result: Incomplete work shipped
```

### After (Complete Pattern):

```text
1. See compilation error
2. Check documentation for correct approach
3. If still unsure → ASK USER for guidance
4. Implement proper solution (no TODOs)
5. Verify tests pass with proper assertions
6. Confirm work is complete
✅ Result: Working code shipped
```

## VERIFICATION CHECKLIST

**Before committing ANY code:**

```bash
# 1. Check for TODOs
grep -r "TODO\|FIXME" src/ test/
# Must return: 0 results (or only acceptable cases)

# 2. Check for commented-out tests
grep -r "// *@Test\|# *def test_\|/\* *@Test" test/
# Must return: 0 results

# 3. Verify all tests actually assert something
# Each test must have at least one assertion
grep -L "assert\|Assert\|expect\|should" test/**/*test*
# Must return: 0 results

# 4. Run all tests
npm test           # JavaScript
pytest             # Python
mvn test           # Java
dotnet test        # C#
# Must return: ALL PASS
```

## LANGUAGE-SPECIFIC EXAMPLES

### Python - Test Completion

```python
# ❌ WRONG - Commented test
class TestUserService:
    def test_create_user(self):
        service = UserService()
        # TODO: Fix this test
        # user = service.create_user("test@example.com")
        # assert user.id is not None
        pass  # ❌ Test doesn't test anything

# ✅ CORRECT - Complete test
class TestUserService:
    def test_create_user(self):
        service = UserService()
        user = service.create_user("test@example.com")
        assert user.id is not None  # ✅ Actually validates
        assert user.email == "test@example.com"
```

### JavaScript - Error Handling

```javascript
// ❌ WRONG - TODO instead of handling
async function fetchUserData(userId) {
    // TODO: Add error handling
    const response = await fetch(`/api/users/${userId}`);
    return response.json();  // ❌ Crashes on network error
}

// ✅ CORRECT - Proper error handling
async function fetchUserData(userId) {
    try {
        const response = await fetch(`/api/users/${userId}`);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return await response.json();
    } catch (error) {
        logger.error('Failed to fetch user data', { userId, error });
        throw new UserFetchError('Could not retrieve user data', { cause: error });
    }
}
```

### Java - Validation

```java
// ❌ WRONG - TODO instead of validation
public void processPayment(Payment payment) {
    // TODO: Add validation
    paymentGateway.charge(payment);  // ❌ Can process invalid payments
}

// ✅ CORRECT - Complete validation
public void processPayment(Payment payment) {
    Objects.requireNonNull(payment, "Payment cannot be null");
    
    if (payment.getAmount().compareTo(BigDecimal.ZERO) <= 0) {
        throw new IllegalArgumentException("Payment amount must be positive");
    }
    
    if (payment.getCardNumber() == null || !isValidCardNumber(payment.getCardNumber())) {
        throw new IllegalArgumentException("Invalid card number");
    }
    
    paymentGateway.charge(payment);  // ✅ Only processes valid payments
}
```

## COST OF SHORTCUTS

**Measured Impact:**

- **Initial shortcut**: 5-10 minutes saved
- **Fixing later**: 30-120 minutes wasted
- **Hidden cost**: User trust, technical debt, compound failures

**Real Example (BE-terna Retail):**

- 26 compilation errors
- Shortcut: 30 min (15 TODOs added)
- Proper fix: 45 min (complete implementation)
- **Shortcut cost MORE time** + created technical debt

## ENFORCEMENT WORKFLOW

```mermaid
graph TD
    A[AI Agent starts work] --> B[Read Initialize.txt]
    B --> C{Completed checklist?}
    C -->|No| D[STOP - Complete checklist first]
    D --> B
    C -->|Yes| E[Proceed with work]
    E --> F[Implement solution]
    F --> G{Contains TODOs?}
    G -->|Yes| H[REJECT - Fix properly]
    H --> F
    G -->|No| I[Run pre-commit checks]
    I --> J{All pass?}
    J -->|No| K[REJECT - Fix issues]
    K --> F
    J -->|Yes| L[Commit allowed]
```

## SUMMARY

**The Rule:**

> **"Complete the work. No shortcuts. Ever."**

**What this means:**

- ✅ Implement functionality completely
- ✅ Fix all failing tests properly
- ✅ Handle all error cases
- ✅ Ask for help if unsure
- ❌ NO TODOs as substitute for implementation
- ❌ NO commented-out tests
- ❌ NO incomplete work committed

**Universal truth:** Shortcuts cost MORE time than proper implementation.

______________________________________________________________________

**This pattern is language-agnostic and applies to ALL AI-assisted development.**
