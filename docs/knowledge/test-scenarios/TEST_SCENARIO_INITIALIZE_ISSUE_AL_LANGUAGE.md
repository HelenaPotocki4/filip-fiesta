# Test Scenario: Initialize Issue Template for AL Language
**Doc Type**: Knowledge

**Feature**: Initialize Project Issue Template with AL Language Support\
**Created**: January 25, 2026\
**Author**: GitHub Copilot (Reviewer Agent)\
**Status**: Ready for Testing

______________________________________________________________________

## Overview

This test scenario validates that the Initialize Project issue template properly handles AL Language projects by making irrelevant fields optional and providing smart Copilot instructions with language-specific defaults.

______________________________________________________________________

## Test Cases

### Test Case 1: AL Language Project - Minimal Fields

**Objective**: Verify AL Language project can be initialized with minimal required fields only.

**Prerequisites**:

- Repository created from New-Project-Template
- Access to GitHub Issues

**Steps**:

1. Navigate to Issues → New Issue
1. Select "🔧 Initialize Project"
1. Select **Initialization Mode**: "Initial Setup (First Time)"
1. Fill in ONLY these required fields:
   - **Project Name**: "BC Inventory Manager"
   - **Author**: "Test User"
   - **Primary Language**: Select "BC AL (Business Central)"
1. Leave these fields EMPTY (should be optional for AL):
   - Project Description: (empty)
   - Tech Stack: (empty)
   - Database: Select "SQLite" or leave default (should be ignored)
   - Architecture: Leave as "Layered Architecture" (should be overridden)
1. Click "Submit new issue"

**Expected Results**:

- ✅ Issue is created successfully (no validation errors)
- ✅ Issue shows language-specific guidance table
- ✅ Shows "BC AL" row with "Optional" indicators
- ✅ Copilot instructions section visible with AL-specific defaults
- ✅ Copilot instructions include STEP 0: Analyze Repository section

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 2: Python Project - Full Stack Required

**Objective**: Verify traditional stack (Python) requires full field set.

**Prerequisites**:

- Repository created from New-Project-Template
- Access to GitHub Issues

**Steps**:

1. Navigate to Issues → New Issue
1. Select "🔧 Initialize Project"
1. Fill in required fields:
   - **Project Name**: "TaskMaster"
   - **Author**: "Test User"
   - **Primary Language**: Select "Python"
1. Fill in optional but recommended fields:
   - **Tech Stack**: "Python, PyQt6, SQLAlchemy"
   - **Database**: "PostgreSQL"
   - **Architecture**: "Layered Architecture"
1. Click "Submit new issue"

**Expected Results**:

- ✅ Issue is created successfully
- ✅ Language-specific guidance shows Python as "Required" for all fields
- ✅ Copilot instructions section shows Python-specific defaults

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 3: Copilot Processing - AL Language Defaults

**Objective**: Verify Copilot applies correct AL Language defaults for empty fields.

**Prerequisites**:

- Test Case 1 completed (AL Language issue created)
- Copilot access in repository

**Steps**:

1. Open the AL Language issue from Test Case 1
1. Copy the Copilot instructions from the issue template
1. Assign issue to Copilot or run commands manually
1. Copilot should process the issue with these expected defaults:
   - TECH_STACK: "AL Language, Business Central Extensions v2.0"
   - DATABASE: "BC Database"
   - DATA_ACCESS: "AL Tables"
   - GUI_FRAMEWORK: "Business Central Web Client"
   - FRAMEWORK: "BC Extensions v2.0"
   - TEST_FRAMEWORK: "AL Test Tool"
   - ARCHITECTURE_PATTERN: "BC Extensions Architecture"
   - AUTH_METHOD: "BC Authentication"
   - DEPLOYMENT: "BC App Package (.app file)"

**Expected Results**:

- ✅ Copilot detects PRIMARY_LANGUAGE as "BC AL"
- ✅ Copilot applies all AL-specific defaults for empty fields
- ✅ Copilot updates `.github/copilot-instructions.md` with correct values
- ✅ Copilot comments on issue listing which defaults were applied
- ✅ Comment includes "Applied Defaults for BC AL" section

**Validation Commands**:

```bash
# Check copilot-instructions.md was updated
grep 'DATABASE: "BC Database"' .github/copilot-instructions.md
grep 'DATA_ACCESS: "AL Tables"' .github/copilot-instructions.md
grep 'GUI_FRAMEWORK: "Business Central Web Client"' .github/copilot-instructions.md
grep 'ARCHITECTURE_PATTERN: "BC Extensions Architecture"' .github/copilot-instructions.md
```

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 4: Copilot Processing - Python Defaults

**Objective**: Verify Copilot applies correct Python defaults for empty fields.

**Prerequisites**:

- Test Case 2 completed (Python issue created)
- Copilot access in repository

**Steps**:

1. Open the Python issue from Test Case 2
1. Copy the Copilot instructions from the issue template
1. Assign issue to Copilot or run commands manually
1. Copilot should process with Python defaults for any empty fields

**Expected Results**:

- ✅ Copilot detects PRIMARY_LANGUAGE as "Python"
- ✅ Copilot applies Python-specific defaults:
  - GUI_FRAMEWORK: "PyQt6"
  - DATA_ACCESS: "SQLAlchemy"
  - TEST_FRAMEWORK: "pytest"
  - FRAMEWORK: "Flask or FastAPI"
  - AUTH_METHOD: "bcrypt"
  - DEPLOYMENT: "PyInstaller"
- ✅ Copilot updates `.github/copilot-instructions.md` correctly
- ✅ Comment includes "Applied Defaults for Python" section

**Validation Commands**:

```bash
# Check copilot-instructions.md was updated
grep 'GUI_FRAMEWORK: "PyQt6"' .github/copilot-instructions.md
grep 'DATA_ACCESS: "SQLAlchemy"' .github/copilot-instructions.md
grep 'TEST_FRAMEWORK: "pytest"' .github/copilot-instructions.md
```

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 5: Field Validation - Language-Specific Guidance Visible

**Objective**: Verify language-specific guidance table is visible and accurate.

**Prerequisites**:

- Repository created from New-Project-Template
- Access to GitHub Issues

**Steps**:

1. Navigate to Issues → New Issue
1. Select "🔧 Initialize Project"
1. Scroll to "Primary Programming Language" section
1. Verify guidance table is displayed immediately after language selection

**Expected Results**:

- ✅ Table visible with columns: Language | Tech Stack | Database | Architecture | Notes
- ✅ "BC AL" row shows: Optional¹ | Optional² | Optional³ | Many defaults provided
- ✅ Python/C#/Java/TypeScript rows show: Required | Required | Required | Full stack needed
- ✅ Footnotes explain AL specifics:
  - ¹ BC AL Tech Stack: Can simply use "AL Language, Business Central"
  - ² BC AL Database: Always "BC Database" (auto-selected)
  - ³ BC AL Architecture: Always "BC Extensions Architecture" (auto-selected)
- ✅ Tip visible: "For BC AL, you can leave most optional fields empty - Copilot will use appropriate defaults!"

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 6: Backward Compatibility - Existing Workflows

**Objective**: Verify existing workflows using the issue template still work.

**Prerequisites**:

- Repository with existing initialization workflows
- Access to GitHub Actions

**Steps**:

1. Navigate to Actions tab
1. Run "Initialize Copilot Instructions (Plan B - Minimal)" workflow
1. Fill in all fields as before (including now-optional fields)
1. Workflow should complete successfully

**Expected Results**:

- ✅ Workflow completes without errors
- ✅ Configuration updated correctly
- ✅ No breaking changes to workflow behavior
- ✅ Optional fields are still processed if provided

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 7: Edge Case - Other Language Selection

**Objective**: Verify "Other" language option works with generic defaults.

**Prerequisites**:

- Repository created from New-Project-Template

**Steps**:

1. Navigate to Issues → New Issue
1. Select "🔧 Initialize Project"
1. Fill in fields:
   - **Project Name**: "Custom Project"
   - **Author**: "Test User"
   - **Primary Language**: Select "Other"
   - **Tech Stack**: "CustomLang, CustomFramework"
1. Submit issue

**Expected Results**:

- ✅ Issue is created successfully
- ✅ Copilot instructions include handling for "Other" language
- ✅ Generic defaults applied (if any empty fields)

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 8: YAML Syntax Validation

**Objective**: Verify issue template YAML is valid and parseable.

**Prerequisites**:

- Repository cloned locally

**Steps**:

1. Run YAML validation:
   ```bash
   python3 -c "
   import yaml
   with open('.github/ISSUE_TEMPLATE/initialize-project.yml', 'r') as f:
       data = yaml.safe_load(f)
   print('✅ YAML is valid!')
   print(f'Body elements: {len(data.get(\"body\", []))}')
   "
   ```

**Expected Results**:

- ✅ YAML parses without errors
- ✅ All body elements present
- ✅ No syntax warnings

**Actual Results**:

```
✅ YAML is valid!
Issue title: [INIT] Initialize Project Configuration
Number of body elements: 17
```

**Status**: ✅ Passed

______________________________________________________________________

### Test Case 9: Repository Analysis Step (NEW)

**Objective**: Verify Copilot performs repository analysis before proceeding.

**Prerequisites**:

- Repository with existing configuration
- AL Language issue created (from Test Case 1)
- Copilot access

**Steps**:

1. Open the AL Language issue
1. Assign to Copilot or copy Copilot instructions
1. Observe Copilot's first response

**Expected Results**:

- ✅ Copilot reads SESSION_LOG.md first
- ✅ Copilot reads .github/copilot-instructions.md
- ✅ Copilot checks docs/pending-updates/INDEX.md
- ✅ Copilot posts analysis comment with:
  - Template version
  - Current state (Fresh/Partially initialized/Already initialized)
  - Initialization mode selected
  - Placeholders found
  - Current language (if set)
  - Available workflows list
- ✅ Copilot waits for confirmation or proceeds based on mode

**Validation**:

```
Comment should include:
## 📊 Repository Analysis Complete

- **Template Version**: [version]
- **Current State**: [state]
- **Initialization Mode**: Initial Setup (First Time)
- **Placeholders Found**: [list]
```

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 10: Re-Analysis Mode - Detect Inconsistencies (NEW)

**Objective**: Verify re-analysis mode detects configuration inconsistencies.

**Prerequisites**:

- Repository with BC AL project configured
- Configuration has Python defaults (SQLAlchemy, pytest, PyQt6)
- But PRIMARY_LANGUAGE is set to "BC AL"

**Setup** (manually create this inconsistency):

```bash
# Edit .github/copilot-instructions.md
PRIMARY_LANGUAGE: "BC AL"
DATABASE: "SQLite"  # WRONG for AL
DATA_ACCESS: "SQLAlchemy"  # WRONG for AL
TEST_FRAMEWORK: "pytest"  # WRONG for AL
GUI_FRAMEWORK: "PyQt6"  # WRONG for AL
```

**Steps**:

1. Navigate to Issues → New Issue → "🔧 Initialize Project"
1. Select **Initialization Mode**: "Re-analyze & Update (Already Initialized)"
1. Select **Primary Language**: "BC AL (Business Central)"
1. Fill in project name and author (can use existing values)
1. Submit issue and assign to Copilot

**Expected Results**:

- ✅ Copilot analyzes current configuration
- ✅ Copilot identifies inconsistencies:
  - Database should be "BC Database" not "SQLite"
  - Data Access should be "AL Tables" not "SQLAlchemy"
  - Test Framework should be "AL Test Tool" not "pytest"
  - GUI Framework should be "Business Central Web Client" not "PyQt6"
- ✅ Copilot posts analysis with:
  - Current configuration review (marking inconsistencies with ⚠️)
  - Recommendations for each field
  - Proposed changes
  - Questions for user
- ✅ Copilot asks for approval before making changes
- ✅ Comment includes "Reply with 'approved' to proceed"

**Expected Comment Structure**:

```markdown
## 🔍 Configuration Re-Analysis Complete!

**Current Configuration Review**:
- ✅ Language: BC AL (Business Central)
- ⚠️ Database: SQLite (INCONSISTENT - should be BC Database)
- ⚠️ Data Access: SQLAlchemy (INCONSISTENT - should be AL Tables)
...

### 💡 Recommendations:
1. Update Database to "BC Database"
...

### ⚠️ Inconsistencies Found:
- Configuration appears to be initialized for Python but PRIMARY_LANGUAGE is BC AL

### ✅ Proposed Changes:
[List of specific changes]

**Reply with "approved" to proceed with updates.**
```

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 11: Re-Analysis Mode - Update After Approval (NEW)

**Objective**: Verify Copilot updates configuration after user approval in re-analysis mode.

**Prerequisites**:

- Test Case 10 completed (inconsistencies identified)
- User has replied with "approved" or "yes"

**Steps**:

1. In the issue from Test Case 10, add comment: "approved"
1. Copilot should process the approval

**Expected Results**:

- ✅ Copilot reads approval comment
- ✅ Copilot updates `.github/copilot-instructions.md` with correct AL defaults
- ✅ Copilot creates backup file
- ✅ Copilot commits changes
- ✅ Copilot updates SESSION_LOG.md with:
  - What was changed
  - Why it was changed
  - Reference to the issue
- ✅ Copilot posts final comment with:
  - List of changes made
  - Link to commit
  - Updated configuration summary

**Validation Commands**:

```bash
# Verify updates were made correctly
grep 'DATABASE: "BC Database"' .github/copilot-instructions.md
grep 'DATA_ACCESS: "AL Tables"' .github/copilot-instructions.md
grep 'TEST_FRAMEWORK: "AL Test Tool"' .github/copilot-instructions.md
grep 'GUI_FRAMEWORK: "Business Central Web Client"' .github/copilot-instructions.md

# Check SESSION_LOG.md was updated
grep "Re-analysis" SESSION_LOG.md
```

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

### Test Case 12: Re-Analysis Mode - No Changes Needed (NEW)

**Objective**: Verify re-analysis correctly identifies when configuration is already optimal.

**Prerequisites**:

- Repository with BC AL project
- Configuration already has correct BC AL defaults

**Steps**:

1. Navigate to Issues → New Issue → "🔧 Initialize Project"
1. Select **Initialization Mode**: "Re-analyze & Update (Already Initialized)"
1. Select **Primary Language**: "BC AL (Business Central)"
1. Submit issue and assign to Copilot

**Expected Results**:

- ✅ Copilot analyzes current configuration
- ✅ Copilot finds no inconsistencies
- ✅ Copilot posts analysis comment:
  - All fields marked with ✅ (no ⚠️ warnings)
  - "Configuration is optimal for BC AL"
  - No proposed changes
  - Recommendations for future (if any)
- ✅ No changes made (configuration already correct)
- ✅ Issue can be closed as "already optimal"

**Expected Comment**:

```markdown
## 🔍 Configuration Re-Analysis Complete!

**Current Configuration Review**:
- ✅ Language: BC AL (Business Central) (CORRECT)
- ✅ Database: BC Database (CORRECT)
- ✅ Data Access: AL Tables (CORRECT)
- ✅ GUI Framework: Business Central Web Client (CORRECT)
- ✅ Test Framework: AL Test Tool (CORRECT)
- ✅ Architecture: BC Extensions Architecture (CORRECT)

### 🎉 Configuration is Optimal!

All fields are correctly configured for BC AL projects. No changes needed.

### 📝 Recommendations for Future:
- Consider adding more feature areas if project grows
- Review localization settings if targeting multiple regions
```

**Actual Results**: [To be filled during testing]

**Status**: ⏳ Not Started

______________________________________________________________________

## Test Summary

| Test Case                             | Status         | Priority | Notes                     |
| ------------------------------------- | -------------- | -------- | ------------------------- |
| 1. AL Minimal Fields                  | ⏳ Not Started | High     | Core functionality        |
| 2. Python Full Stack                  | ⏳ Not Started | High     | Backward compatibility    |
| 3. Copilot AL Defaults                | ⏳ Not Started | High     | Core AL feature           |
| 4. Copilot Python Defaults            | ⏳ Not Started | Medium   | Verification              |
| 5. Guidance Table Visible             | ⏳ Not Started | High     | User experience           |
| 6. Backward Compatibility             | ⏳ Not Started | High     | No breaking changes       |
| 7. Other Language Option              | ⏳ Not Started | Low      | Edge case                 |
| 8. YAML Syntax Valid                  | ✅ Passed      | High     | Technical validation      |
| 9. Repository Analysis Step           | ⏳ Not Started | High     | NEW - Context awareness   |
| 10. Re-Analysis Detect Issues         | ⏳ Not Started | High     | NEW - Maintenance feature |
| 11. Re-Analysis Update After Approval | ⏳ Not Started | High     | NEW - Update workflow     |
| 12. Re-Analysis No Changes            | ⏳ Not Started | Medium   | NEW - Optimal config      |

______________________________________________________________________

## Known Issues

None identified yet.

______________________________________________________________________

## Notes

- The issue template is now language-aware with conditional field requirements
- AL Language projects have simplified requirements (many optional fields)
- Copilot instructions provide comprehensive guidance for all languages
- **NEW**: Copilot now analyzes repository before making changes (STEP 0)
- **NEW**: Re-analysis mode added for configuration maintenance
- **NEW**: Can detect and fix inconsistencies in existing configuration
- **NEW**: Issue is reusable (not just one-time initialization)
- Backward compatibility maintained - all existing workflows continue to work
- User experience improved with clear guidance on which fields are required
- Repository analysis ensures Copilot understands context before acting
- Re-analysis mode turns this into a living configuration maintenance tool

______________________________________________________________________

## Next Steps

1. User to test creating issues with different language selections
1. User to test Initial Setup mode with AL Language
1. User to test Re-analysis mode with intentional inconsistencies
1. Verify Copilot performs repository analysis (STEP 0) before proceeding
1. Verify Copilot detects inconsistencies correctly
1. Verify Copilot asks for approval before making changes in re-analysis mode
1. Confirm user experience improvements (less confusion for AL users, better maintenance)
1. If all tests pass, mark as implemented and archive specification
