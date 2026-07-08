# Test Documentation Guide

This folder contains **user manuals** and **technical test scenarios** for validating features after implementation.

**📄 Note on DOCX Manuals**: User manuals are created in Markdown format. For professional customer distribution, they can be converted to DOCX format on request. See [Manual Templates](../manual-templates/README.md) for details.

---

## 📖 User Manuals vs Technical Test Scenarios

### User Manuals (MANDATORY ✅)

**Purpose**: Enable ANY user to test and use features without technical knowledge.

**Audience**: End users, stakeholders, non-technical testers

**When to create**: **ALWAYS** - After implementing any feature before user testing

**Template**: Use `USER_MANUAL_TEMPLATE.md`

**What to include**:
- ✅ Plain English explanations (no jargon)
- ✅ Complete step-by-step instructions (assume zero knowledge)
- ✅ Visual guides (ASCII art, screenshots)
- ✅ Real-world examples and walkthroughs
- ✅ Common problems and solutions
- ✅ FAQ section
- ✅ Tips and best practices

**Naming**: `USER_MANUAL_[FEATURE_NAME].md`

**Examples**:
- `USER_MANUAL_CUSTOMER_REGISTRATION.md` (Modular - single feature)
- `USER_MANUAL_INVOICE_GENERATION.md` (Modular - single feature)
- `USER_MANUAL_PAYMENT_PROCESSING.md` (Modular - single feature)
- `USER_MANUAL_COMPLETE.md` (Comprehensive - entire application)

**📚 Modular vs Comprehensive Manuals**:

**Modular Approach** (Recommended for most projects):
- One manual per feature/module
- Example: `USER_MANUAL_LOGIN.md`, `USER_MANUAL_REPORTS.md`
- ✅ Easy to maintain
- ✅ Focused documentation
- ✅ Users find features quickly

**Comprehensive Approach** (For complete documentation):
- Single manual for entire application
- Example: `USER_MANUAL_COMPLETE.md`
- ✅ Everything in one place
- ✅ Better for offline/print
- ✅ Complete reference guide

**Hybrid Approach** (Best practice):
- Maintain modular manuals in MD
- Generate comprehensive manual by merging
- Convert both to DOCX as needed
- See [Manual Templates](../manual-templates/README.md) for details

---

### Technical Test Scenarios (OPTIONAL ⚙️)

**Purpose**: Technical validation for developers and QA engineers.

**Audience**: Developers, QA engineers, technical users

**When to create**: For complex features needing technical verification

**Template**: Use `TEST_SCENARIO_TEMPLATE.md`

**What to include**:
- ✅ Log analysis points
- ✅ Database verification steps
- ✅ API endpoint testing
- ✅ Performance benchmarks
- ✅ Error handling validation
- ✅ Technical commands and queries

**Naming**: `TEST_SCENARIO_[FEATURE_NAME].md`

**Examples**:
- `TEST_SCENARIO_DATABASE_MIGRATION.md`
- `TEST_SCENARIO_API_INTEGRATION.md`
- `TEST_SCENARIO_CACHE_INVALIDATION.md`

---

## 🚀 Quick Start

### For AI Assistants:

**After implementing a feature:**

1. **MUST DO**: Create user manual using `USER_MANUAL_TEMPLATE.md`
   - Make it descriptive and beginner-friendly
   - Include step-by-step instructions with examples
   - Assume user has NO technical knowledge
   - Write for "dummies" - if unclear, rewrite

2. **OPTIONAL**: Create technical test scenario using `TEST_SCENARIO_TEMPLATE.md`
   - Only for complex features needing technical verification
   - Include log patterns, database checks, API tests

3. **WAIT**: User tests using the manual
4. **FIX**: Address any issues or unclear steps
5. **CONFIRM**: Wait for user approval before updating docs

### For Users:

1. Open the `USER_MANUAL_[FEATURE_NAME].md` file
2. Follow the step-by-step instructions
3. Report if anything is unclear or doesn't work
4. Say "ok" or "looks good" when it works

---

## 📄 Converting Manuals to DOCX

User manuals are created and maintained in **Markdown (.md)** format for easy editing and version control. For professional customer distribution, manuals can be converted to **DOCX format on request**.

### When to Create DOCX Manuals

Convert to DOCX when:
- Distributing to external customers
- Formal documentation is required
- Company branding/formatting is needed
- Multi-language versions are needed
- Professional appearance is important

### How to Request DOCX Conversion

**Method 1: Create GitHub Issue**
1. Go to Issues → New Issue
2. Select "📄 DOCX Manual Conversion Request"
3. Fill in the form:
   - Manual file path
   - Output location
   - Template choice
   - Target language
4. Submit issue

**Method 2: Run Conversion Script**
```bash
python .github/scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_FEATURE.md \
  --output docs/manuals/USER_MANUAL_FEATURE.docx \
  --template docs/manual-templates/docx-templates/default-template.docx
```

**Method 3: Request via Comment** (for AI agents)
```
@copilot Convert USER_MANUAL_CUSTOMER_REGISTRATION.md to DOCX format 
using the default template for German language
```

### Multi-Language DOCX Manuals

For translated versions:
1. **Create/translate MD manual** (or use automatic translation)
2. **Convert to DOCX** with language parameter
3. **Review and distribute**

Example:
```bash
# Convert with translation
python .github/scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_LOGIN.md \
  --output docs/manuals/USER_MANUAL_LOGIN_DE.docx \
  --language de \
  --translate
```

### More Information

See [Manual Templates Documentation](../manual-templates/README.md) for:
- DOCX template structure
- Sample manuals
- Conversion workflow details
- Template customization guide

---

## 📋 File Naming Conventions

### User Manuals
**Format**: `USER_MANUAL_[FEATURE_NAME].md`

**Rules**:
- All caps for feature name
- Underscores separate words
- Descriptive and user-friendly
- Focus on the feature's purpose

**Examples**:
- ✅ `USER_MANUAL_CUSTOMER_REGISTRATION.md`
- ✅ `USER_MANUAL_MONTHLY_REPORTS.md`
- ❌ `user_manual_stuff.md` (not descriptive)
- ❌ `MANUAL.md` (too vague)

### Technical Test Scenarios
**Format**: `TEST_SCENARIO_[FEATURE_NAME].md`

**Rules**:
- All caps for feature name
- Underscores separate words
- Specific to technical aspect being tested

**Examples**:
- ✅ `TEST_SCENARIO_DATABASE_MIGRATION.md`
- ✅ `TEST_SCENARIO_API_AUthenTICATION.md`
- ❌ `test.md` (not specific)

**Rules**:
- All caps for feature name
- Underscores separate words
- Descriptive and specific
- No dates in filename (dates go in test results section)

---

## 📖 Detailed Workflow

### Phase 1: Create User Manual (MANDATORY)

**When**: Immediately after implementing a feature, before any testing

**Steps**:
1. **Copy template**: Use `USER_MANUAL_TEMPLATE.md`
2. **Rename**: `USER_MANUAL_[FEATURE_NAME].md`
3. **Fill all sections** (NO SKIPPING!):
   - ✅ What the feature does (plain English)
   - ✅ Prerequisites and requirements
   - ✅ Step-by-step instructions (very detailed)
   - ✅ Visual guides for each step
   - ✅ Complete example walkthrough
   - ✅ Common problems and solutions
   - ✅ FAQ section
   - ✅ Tips and best practices
4. **Verify beginner-friendliness**:
   - Would a non-technical person understand this?
   - Are there any technical terms without explanation?
   - Is every step completely clear?
   - Are there enough examples?
5. **Add entry to `INDEX.md`**

**Quality Checklist**:
- [ ] Every step has "what you should see" section
- [ ] Visual guides for all major steps
- [ ] At least one complete example walkthrough
- [ ] Common problems section addresses obvious issues
- [ ] FAQ answers basic questions
- [ ] No jargon or technical terms without explanation
- [ ] A 12-year-old could follow these instructions

---

### Phase 2: User Testing with Manual

**When**: After user manual is created

**Steps**:
1. **User opens manual**: Reads through once to understand
2. **User follows steps**: Goes through each step in order
3. **User provides feedback**:
   - ✅ "Looks good" / "ok" / "approved" → SUCCESS
   - ⚠️ "This step is unclear" → NEEDS CLARifICATION
   - ❌ "It doesn't work" → NEEDS FIXING
4. **Track issues**:
   - Which steps were confusing?
   - What needs better explanation?
   - What needs more examples?

**User Feedback Template**:
```markdown
### Step X was unclear because:
[User explains what they didn't understand]

### What I expected to see:
[User describes expectations]

### What I actually saw:
[User describes reality]

### Suggestions:
[User suggestions for improvement]
```

---

### Phase 3: Iterate Based on Feedback

**When**: User reports issues or unclear steps

**Steps for Functional Issues**:
1. **Analyze the problem**:
   - Is it a bug in the implementation?
   - Is it missing functionality?
   - Is it user error?
2. **Fix the implementation** if needed
3. **Update the manual** to reflect fixes
4. **Add to "Common Problems"** section
5. **Repeat Phase 2** (user testing)

**Steps for Manual Clarity Issues**:
1. **Rewrite unclear steps**:
   - More detail
   - Better examples
   - Visual guides
   - Simpler language
2. **Add to FAQ** if it's a common question
3. **Improve visual guides**
4. **Repeat Phase 2** (user testing)

---

### Phase 4: Optional Technical Test Scenario

**When**: Feature is complex and needs technical validation

**Steps**:
1. **Copy template**: Use `TEST_SCENARIO_TEMPLATE.md`
2. **Rename**: `TEST_SCENARIO_[FEATURE_NAME].md`
3. **Fill sections**:
   - Log analysis points
   - Database verification queries
   - API testing commands
   - Performance benchmarks
4. **Run technical tests**:
   - Verify logs show expected patterns
   - Check database state
   - Test API endpoints
   - Measure performance
5. **Add entry to `INDEX.md`**

**Use technical test scenarios for**:
- Database migrations
- API integrations
- Performance-critical features
- Security-sensitive operations
- Complex business logic

**Don't use for**:
- Simple UI changes
- Basic CRUD operations
- Obvious functionality
- Features that are self-explanatory

---

### Phase 5: User Confirms Success

**When**: User says "ok", "looks good", "approved", "works", "perfect"

**Steps**:
1. **Update manual**:
   - Mark test status as ✅ PASSED
   - Record tester name and date
   - Add any final observations
2. **Update INDEX.md**:
   - Change status to "Tested ✅"
   - Add test date
3. **Now proceed to documentation**:
   - Update code documentation (docstrings, comments)
   - Update technical documentation (if needed)
   - Update README (if feature is user-facing)
4. **Archive feature spec** (if applicable):
   - Move to `docs/archive/`
   - Add `_IMPLEMENTED_YYYY-MM-DD` suffix
   - Update `pending-updates/INDEX.md`

**⚠️ CRITICAL**: Only proceed to this phase after explicit user approval!

---

## 📝 Writing Tips for User Manuals

### Use the "Grandmother Test"

**Ask yourself**: Could my grandmother (who doesn't use computers much) follow these instructions?

**If NO**: Rewrite with more detail and simpler language.

### Be Extremely Specific

❌ **Bad**: "Click the button"  
✅ **Good**: "Click the blue 'Save' button at the bottom-right corner of the window"

❌ **Bad**: "Enter your information"  
✅ **Good**: "Type your name in the box labeled 'Full Name' (for example: John Smith)"

❌ **Bad**: "Check the settings"  
✅ **Good**: "Look at the screen - you should see three checkboxes. Make sure the first one (labeled 'Enable notifications') has a checkmark in it."

### Use Visual Guides

**Every major step should have a visual guide**:

```
Example visual guide:
+----------------------------------------+
|  Customer Registration                 |
|                                        |
|  Name:     [John Smith_______________] ◄─── Type name here
|  Email:    [john@email.com___________] ◄─── Type email here
|  Phone:    [555-1234_________________] ◄─── Type phone here
|                                        |
|            [Save Button]  ◄─────────────── Click this button
+----------------------------------------+
```

### Include Complete Examples

**Every manual must have at least one complete example walkthrough**:
- Start with a realistic scenario
- Use a specific person (e.g., "Sarah", "Bob")
- Show every single step they take
- Show what they see at each step
- End with the final result

### Address Common Problems

**Think about what users will mess up**:
- Clicking wrong button
- Entering wrong format
- Skipping a step
- Not waiting for something to load
- Misunderstanding instructions

**Add these to "Common Problems & Solutions"** section.

### Answer Questions Before They're Asked

**Add FAQ section with obvious questions**:
- "What if I make a mistake?"
- "Can I undo this?"
- "How do I know if it worked?"
- "What if the button is grayed out?"
- "Do I need to do this every time?"

---

## 🎯 Example: Good vs Bad User Manual

### ❌ Bad Example (Too Technical)

```markdown
## Step 1: Initialize Customer Entity
Execute the customer registration workflow by invoking the CreateCustomer 
method with appropriate parameters. Ensure validation passes before 
persisting to the database.
```

**Problems**:
- Uses jargon ("entity", "invoke", "parameters", "persisting")
- No visual guide
- No example
- Not step-by-step
- Assumes technical knowledge

### ✅ Good Example (Beginner-Friendly)

```markdown
## Step 1: Open the Customer Registration Form

**What you're doing**: Opening the form where you'll add a new customer

**How to do it**:
1. Look at the left side of your screen
2. Find the menu item that says "Customers" (it has a person icon 👤)
3. Click on "Customers"
4. Look at the top of the screen
5. Find the green button that says "+ New Customer"
6. Click that green button

**What you should see**:
- A new window appears in the center of your screen
- The window title says "Add New Customer"
- You see three empty boxes (for name, email, and phone)
- At the bottom, there's a blue "Save" button

**📸 Visual Guide**:
```
Main Screen                          After Clicking "+ New Customer"
+------------------+                 +-------------------------+
| 👤 Customers ◄── |                 | Add New Customer        |
|   + New Customer |                 |                         |
+------------------+                 | Name:  [_____________]  |
                                     | Email: [_____________]  |
                                     | Phone: [_____________]  |
                                     |                         |
                                     |      [Save Button]      |
                                     +-------------------------+
```

**💡 Tip**: If you don't see the "+ New Customer" button, it might mean you 
don't have permission. Ask your administrator for help.

**❓ If something goes wrong**:
- Problem: "I don't see the Customers menu item"
  - Solution: Make sure you're logged in. The menu only appears after login.
- Problem: "The + New Customer button is gray and I can't click it"
  - Solution: You might not have permission to add customers. Contact your 
    administrator.
```

**Why this is better**:
- ✅ Uses simple language
- ✅ Extremely specific (tells where to look)
- ✅ Visual guide shows before/after
- ✅ Explains what should happen
- ✅ Addresses common problems
- ✅ No jargon or technical terms

---

## Test Commands Reference

### Running Application
```bash
# Generic command structure
python src/main.py

# Or with environment setup
export PYTHONPATH="$PWD"
python src/main.py
```

### Viewing Logs
```bash
# View recent logs
tail -n 30 logs/application.log

# View errors only
grep "ERROR" logs/application.log

# Follow live logs
tail -f logs/application.log

# Search for specific pattern
grep "Feature X" logs/application.log
```

### Running Tests
```bash
# Run all tests
pytest tests/ -v

# Run specific test file
python tests/test_specific.py

# Run with coverage
pytest --cov=src tests/
```

---

## Log Analysis Best Practices

### What to Look For
- ✅ **Success indicators**: Confirmation messages
- ❌ **Error indicators**: ERROR level messages, exceptions
- ⚠️ **Warning indicators**: Unexpected behavior warnings
- 🔍 **Debug info**: Detailed execution flow (if debug enabled)

### Common Patterns
```
[INFO] Feature completed successfully      ← Good
[ERROR] Failed to process: exception       ← Bad
[WARNING] Unexpected value detected        ← Investigate
```

### Extracting Relevant Logs
```bash
# Get last 50 lines with errors
tail -n 50 logs/application.log | grep "ERROR\|WARNING"

# Get logs from specific time
grep "2026-01-20 15:" logs/application.log

# Get logs for specific module
grep "module_name" logs/application.log
```

---

## Success Criteria Checklist

Every test should verify:
- [ ] All test steps completed without errors
- [ ] Expected log entries found
- [ ] No unexpected errors in error log
- [ ] UI/output behaves as expected
- [ ] Data state is correct (if applicable)
- [ ] No performance degradation
- [ ] No memory leaks (for long-running tests)

---

## Test Results Format

Record results in the test scenario file:

```markdown
## Test Results

**Status**: ✅ PASS / ❌ FAIL / ⚠️ NEEDS WORK / ⏸️ Awaiting Testing

### User Testing Results:
- **Tested By**: [User Name]
- **Test Date**: YYYY-MM-DD
- **Result**: ✅ PASS
- **Comments**: [Any observations]

### Issues Found:
- None / [List of issues]

### Log Excerpts:
```
[Paste relevant log entries if issues found]
```
```

---

## Organizing Test Scenarios

### Categories
Consider organizing by:
- **Feature area**: Authentication, Payments, Reports, etc.
- **Priority**: Critical, High, Medium, Low
- **Type**: Functional, Integration, Performance, Security
- **Status**: Not Started, In Progress, Passed, Failed

### INDEX.md Structure
Group scenarios by category in `INDEX.md` for easier navigation.

---

## Maintenance

### Regular Reviews
- **Monthly**: Review test scenarios for outdated procedures
- **After major changes**: Update affected test scenarios
- **Quarterly**: Archive obsolete tests

### Updating Tests
When implementation changes:
1. Update test scenario to reflect new behavior
2. Re-run test to validate
3. Update INDEX.md with review date

---

## Tips for Writing Good Test Scenarios

### Be Specific
❌ **Bad**: "Test the login feature"  
✅ **Good**: "Login with valid credentials, verify redirect to dashboard"

### Include Edge Cases
- Valid input
- Invalid input
- Boundary conditions
- Empty/null values
- Large datasets

### Provide Context
- What setup is needed
- What state the system should be in
- What user role is required
- What configuration is needed

### Make Steps Reproducible
Anyone should be able to:
1. Follow your steps exactly
2. Get the same results
3. Understand what went wrong if it fails

---

## Related Documentation

- **Feature Specifications**: See `docs/pending-updates/`
- **Implementation Archives**: See `docs/archive/`
- **Project Log**: See `SESSION_LOG.md` (or equivalent)
- **Architecture**: See `docs/development/` (if exists)

---

**Questions?** Contact project team.
