# Test Scenario: Add AL App - Initialization Check
**Doc Type**: Knowledge

**Purpose**: Verify that the "Add AL App" workflow correctly detects uninitialized repositories and provides helpful guidance.

**Related Issue**: [BUG] Add AL App does not populate all placeholders

**Test Date**: January 24, 2026

______________________________________________________________________

## Background

### The Problem

Users were seeing `{{PROJECT_NAME}}` placeholders in `.github/agents/README.md` and other files when trying to use the "Add AL App" workflow. This happened because they created a repository from the template but never ran the "Initialize Repository" workflow.

### The Solution

1. Updated `HOW_TO_ADD_NEW_AL_APP.md` with clear initialization requirement
1. Added validation step to `add-al-app.yml` workflow to detect uninitialized repos
1. Provide actionable error message with step-by-step fix instructions

______________________________________________________________________

## Test Case 1: Uninitialized Repository (Should FAIL with Helpful Error)

### Prerequisites

- Fresh repository created from template
- Repository has NOT been initialized (placeholders still present)

### Steps to Test

1. **Create repository from template**

   - Go to template repository
   - Click "Use this template" → "Create a new repository"
   - Fill in repository name (e.g., "test-bc-extensions")
   - Click "Create repository"

1. **Attempt to run Add AL App workflow WITHOUT initialization**

   - Go to Actions tab
   - Click "➕ Add New AL App" workflow
   - Click "Run workflow"
   - Fill in form:
     - App Name: `TestApp`
     - ID Range From: `50100..50199`
     - BC Version: `27.0 (BC 2025 Wave 1)`
     - Target: `Cloud`
     - Folder Structure: `By Module`
   - Click "Run workflow"

### Expected Result

❌ **Workflow should FAIL with clear error message:**

```
❌ ERROR: Repository has NOT been initialized!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL: You MUST initialize your repository BEFORE adding AL apps!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Your repository still contains template placeholders like {{PROJECT_NAME}}.
These must be replaced with your actual project information first.

📖 To initialize your repository:

1. Go to the 'Actions' tab in your repository
2. Find and click '🚀 Initialize Repository' workflow
3. Click 'Run workflow' button (top right)
4. Fill in your project details:
   - Project Name: YourProjectName
   - Author: Your name
   - Primary Language: BC AL
   - And other required fields
5. Click 'Run workflow' button at the bottom
6. Wait for the workflow to complete
7. Review and merge the Pull Request it creates
8. then come back and run this 'Add AL App' workflow

📖 For detailed instructions, see:
   - HOW_TO_ADD_NEW_AL_APP.md (Problem 1)
   - QUICK_START.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Validation Checks

- [ ] Workflow fails in "Check if repository is initialized" step
- [ ] Error message is clear and actionable
- [ ] Step-by-step instructions provided
- [ ] References to documentation included
- [ ] No confusing technical jargon

______________________________________________________________________

## Test Case 2: Initialized Repository (Should SUCCEED)

### Prerequisites

- Repository created from template
- "Initialize Repository" workflow has been run successfully
- PR from initialization has been merged
- All `{{PROJECT_NAME}}` placeholders replaced

### Steps to Test

1. **Initialize repository first**

   - Go to Actions tab
   - Click "🚀 Initialize Repository" workflow
   - Click "Run workflow"
   - Fill in form:
     - Project Name: `MyBCExtensions`
     - Author: `Test User`
     - Primary Language: `BC AL`
     - And other fields
   - Wait for completion
   - Review and merge the PR

1. **Run Add AL App workflow**

   - Go to Actions tab
   - Click "➕ Add New AL App" workflow
   - Click "Run workflow"
   - Fill in form:
     - App Name: `WarehouseExtension`
     - ID Range From: `50100..50199`
     - BC Version: `27.0 (BC 2025 Wave 1)`
     - Target: `Cloud`
     - Folder Structure: `By Module`
   - Click "Run workflow"

### Expected Result

✅ **Workflow should SUCCEED:**

1. "Check if repository is initialized" step passes

   - Message: `✅ Repository appears to be initialized (no {{PROJECT_NAME}} placeholders found)`

1. Workflow continues to create the AL app

   - Creates `WarehouseExtension/` folder
   - Generates `app.json` with correct values
   - Creates folder structure
   - Creates README.md
   - Creates PR with changes

### Validation Checks

- [ ] Initialization check passes
- [ ] No error about placeholders
- [ ] AL app created successfully
- [ ] No `{{PROJECT_NAME}}` in any generated files
- [ ] PR created with proper app structure

______________________________________________________________________

## Test Case 3: Documentation Clarity

### Prerequisites

- User reading `HOW_TO_ADD_NEW_AL_APP.md` for first time

### Steps to Test

1. **Open HOW_TO_ADD_NEW_AL_APP.md**
1. **Read "Before You Start" section**

### Expected Result

✅ **User should immediately see:**

1. **Prominent warning section** at the top:

   - "🚨 CRITICAL: Initialize Your Repository FIRST!"
   - Clear explanation of what initialization means
   - Step-by-step initialization instructions
   - Link to QUICK_START.md

1. **Problem 1 in troubleshooting section**:

   - "I See {{PROJECT_NAME}} Placeholders Everywhere!"
   - Clear description of the symptom
   - Root cause explanation
   - Detailed fix instructions
   - Prevention advice

### Validation Checks

- [ ] Warning is prominent and unmissable
- [ ] Instructions are beginner-friendly
- [ ] Links to detailed docs provided
- [ ] Problem section addresses exact error user would see
- [ ] Prevention section helps avoid issue in future

______________________________________________________________________

## Test Case 4: Edge Cases

### Test 4a: Partially Initialized Repository

**Scenario**: Some files initialized, others not

**Expected**: Workflow should fail if ANY checked files have placeholders

**Test**:

1. Initialize repository
1. Before merging PR, manually edit one file to add `{{PROJECT_NAME}}`
1. Try to run Add AL App
1. Should fail with error

### Test 4b: Special Characters in Placeholder

**Scenario**: Ensure regex properly escapes special chars

**Expected**: Placeholder detection works correctly

**Test**:

1. Verify `grep -q "{{PROJECT_NAME}}"` correctly finds literal braces
1. Should not match `PROJECT_NAME` without braces
1. Should not match `{ PROJECT_NAME }` with spaces

### Test 4c: Missing Files

**Scenario**: Key files don't exist (deleted by accident)

**Expected**: Workflow continues (assumes initialized if files missing)

**Test**:

1. Initialize repository
1. Delete `SESSION_LOG.md`
1. Try to run Add AL App
1. Should succeed (missing file = not checked)

______________________________________________________________________

## Success Criteria

### For Fix to be Considered Complete:

- [ ] Test Case 1 passes (uninitialized repo fails with helpful error)
- [ ] Test Case 2 passes (initialized repo succeeds)
- [ ] Test Case 3 passes (documentation is clear)
- [ ] Test Case 4 passes (edge cases handled)
- [ ] Error message is actionable and beginner-friendly
- [ ] Documentation updates are comprehensive
- [ ] No false positives (initialized repos don't fail)
- [ ] No false negatives (uninitialized repos don't succeed)

______________________________________________________________________

## Implementation Details

### Files Modified

1. `HOW_TO_ADD_NEW_AL_APP.md`

   - Added "CRITICAL: Initialize Your Repository FIRST!" section
   - Added Problem 1 with placeholder troubleshooting
   - Updated Step 0 to emphasize initialization
   - Renumbered all problems

1. `.github/workflows/add-al-app.yml`

   - Added "Check if repository is initialized" step
   - Checks three key files for `{{PROJECT_NAME}}`
   - Shows detailed error with fix instructions
   - Exits with code 1 if placeholders found

### Detection Logic

```bash
# Check if critical files still contain template placeholders
PLACEHOLDER_FOUND=false

# Check SESSION_LOG.md
if [ -f "SESSION_LOG.md" ] && grep -q "{{PROJECT_NAME}}" SESSION_LOG.md 2>/dev/null; then
  PLACEHOLDER_FOUND=true
fi

# Check .github/agents/README.md
if [ -f ".github/agents/README.md" ] && grep -q "{{PROJECT_NAME}}" .github/agents/README.md 2>/dev/null; then
  PLACEHOLDER_FOUND=true
fi

# Check README.md
if [ -f "README.md" ] && grep -q "{{PROJECT_NAME}}" README.md 2>/dev/null; then
  PLACEHOLDER_FOUND=true
fi

if [ "$PLACEHOLDER_FOUND" = "true" ]; then
  # Show error and exit
  exit 1
fi
```

______________________________________________________________________

## Future Enhancements

### Possible Improvements:

1. **Auto-trigger initialization**

   - Detect uninitialized repo and offer to run Initialize Repository workflow
   - Requires workflow_dispatch API call

1. **More comprehensive checks**

   - Check copilot-instructions.md
   - Check all agent files
   - Count total placeholders found

1. **Interactive fix**

   - Provide link to directly run Initialize Repository workflow
   - Pre-fill some fields if detectable

1. **Warning vs Error**

   - Could warn instead of fail for some cases
   - Allow override with input parameter

______________________________________________________________________

## Rollback Plan

### If Fix Causes Issues:

1. Revert changes to `.github/workflows/add-al-app.yml`

   - Remove "Check if repository is initialized" step
   - Workflow will work as before

1. Keep documentation changes

   - Even without validation, documentation improvements help users

1. Alternative: Make validation optional

   - Add workflow input: `skip_initialization_check` (default: false)
   - Allow experienced users to bypass if needed

______________________________________________________________________

**Last Updated**: January 24, 2026\
**Status**: Ready for Testing\
**Next Steps**: Run Test Cases 1-4 to validate fix
