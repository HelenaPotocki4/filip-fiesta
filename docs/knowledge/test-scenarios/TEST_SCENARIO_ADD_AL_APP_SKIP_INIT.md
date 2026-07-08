# Test Scenario: Add AL App - Skip Initialization Check
**Doc Type**: Knowledge

**Feature**: Skip initialization check option in Add AL App workflow\
**Purpose**: Allow template repository developers to test workflow without initializing\
**Created**: January 24, 2026\
**Related Issue**: [BUG] Add Al App - Initialization check blocks template testing

______________________________________________________________________

## 🆕 Enhancement Update (Same Day - January 24, 2026)

**Workflow now automatically detects template repositories!**

This test scenario describes testing the **manual skip checkbox**. However, as of later on January 24, 2026, the workflow has been enhanced to **automatically detect** when running in a template repository.

**New behavior to test:**

- ✅ Workflow detects repo name contains "template" or "New-Project-Template"
- ✅ Automatically skips initialization check (no checkbox needed)
- ✅ Shows clear logging: "TEMPLATE REPOSITORY DETECTED - AUTOMATICALLY SKIPPING INIT CHECK"
- ✅ Exits with success (code 0) instead of requiring manual checkbox

**Test cases below are still valid** but the workflow will now auto-skip without checking the manual checkbox when running in template repositories.

______________________________________________________________________

## Test Context

**Problem Being Tested:**

- Template repository contains intentional `{{PROJECT_NAME}}` placeholders
- Add AL App workflow checks for these and fails (correct behavior)
- Template developers couldn't test the workflow without initializing
- Need a way to skip check for testing purposes only

**Solution Implemented:**

- Added `skip_init_check` boolean input to workflow
- Defaults to `false` (safe)
- When `true`, skips initialization check with warning
- Documented as "for template testing only"

______________________________________________________________________

## Test Cases

### Test Case 1: Default Behavior (End User Path)

**Scenario**: User runs workflow on uninitialized repository with default settings

**Steps:**

1. Navigate to Actions tab in template repository
1. Select "Add New AL App" workflow
1. Click "Run workflow"
1. Fill in required inputs:
   - App Name: `TestApp`
   - ID Range From: `50100`
   - ID Range To: `50199`
   - BC Version: `27.0 (BC 2025 Wave 1)`
   - Target: `Cloud`
   - Folder Structure: `By Module (custom folders)`
1. **Leave `skip_init_check` UNCHECKED** (default)
1. Click "Run workflow"

**Expected Result:**

- ❌ Workflow fails at "Check if repository is initialized" step
- Error message displays:
  ```
  🔍 Checking if repository has been initialized...
     ⚠️  Found {{PROJECT_NAME}} placeholder in SESSION_LOG.md
     ⚠️  Found {{PROJECT_NAME}} placeholder in .github/agents/README.md
     ⚠️  Found {{PROJECT_NAME}} placeholder in README.md

  ❌ ERROR: Repository has NOT been initialized!

  🚨 CRITICAL: You MUST initialize your repository BEFORE adding AL apps!

  [... full error message with instructions ...]
  ```
- Workflow stops (exit code 1)
- No app files created

**Verification:**

- [ ] Error message is clear and helpful
- [ ] Instructions provided to initialize repository
- [ ] Workflow fails before creating any files
- [ ] Behavior same as before fix (backwards compatible)

______________________________________________________________________

### Test Case 2: Skip Check Enabled (Developer Path)

**Scenario**: Template developer tests workflow with skip option enabled

**Steps:**

1. Navigate to Actions tab in template repository
1. Select "Add New AL App" workflow
1. Click "Run workflow"
1. Fill in required inputs:
   - App Name: `TestApp`
   - ID Range From: `50100`
   - ID Range To: `50199`
   - BC Version: `27.0 (BC 2025 Wave 1)`
   - Target: `Cloud`
   - Folder Structure: `By Module (custom folders)`
1. **CHECK the `skip_init_check` checkbox** ⚠️
1. Click "Run workflow"

**Expected Result:**

- ✅ Workflow bypasses initialization check
- Warning message displays:
  ```
  ⚠️  WARNING: Skipping initialization check (template testing mode)
     This should ONLY be used for testing in the template repository!
     Production projects MUST be initialized first.
  ```
- Workflow continues to app creation steps
- App files created with placeholders ({{PROJECT_NAME}} etc.)
- Pull request created with new app

**Verification:**

- [ ] Warning message clearly states this is for testing only
- [ ] Workflow completes successfully
- [ ] App folder created
- [ ] app.json created with correct structure
- [ ] Pull request created

**⚠️ Cleanup After Test:**

- Close PR without merging
- Delete branch created by workflow

______________________________________________________________________

### Test Case 3: Initialized Repository (Normal Production Use)

**Scenario**: User runs workflow on properly initialized repository

**Steps:**

1. First, run "Initialize Repository" workflow
1. Merge the initialization PR
1. Navigate to Actions tab
1. Select "Add New AL App" workflow
1. Click "Run workflow"
1. Fill in required inputs (any valid values)
1. Leave `skip_init_check` UNCHECKED (default)
1. Click "Run workflow"

**Expected Result:**

- ✅ Initialization check passes
- Message displays:
  ```
  🔍 Checking if repository has been initialized...
  ✅ Repository appears to be initialized (no {{PROJECT_NAME}} placeholders found)
  ```
- Workflow continues normally
- App created successfully
- Pull request created

**Verification:**

- [ ] No placeholders detected
- [ ] Workflow succeeds
- [ ] App files contain actual project name (not {{PROJECT_NAME}})
- [ ] PR description shows project name correctly

______________________________________________________________________

## Regression Testing

### Verify No Breaking Changes

**Test existing functionality:**

- [ ] Normal initialized repository flow works unchanged
- [ ] Error messages for uninitialized repos unchanged
- [ ] All existing workflow inputs still work
- [ ] PR creation still works
- [ ] ID range validation still works
- [ ] Publisher inheritance still works

### Verify Safety

**Test that skip option is safe:**

- [ ] Default value is `false` (safe)
- [ ] Must explicitly check box to enable
- [ ] Warning message is prominent
- [ ] Documentation emphasizes "testing only"
- [ ] No impact on production repositories

______________________________________________________________________

## Documentation Verification

### Check HOW_TO_ADD_NEW_AL_APP.md

**Verify new section exists:**

- [ ] Section "For Template Repository Developers Only" present
- [ ] Instructions for using skip option clear
- [ ] Multiple warnings about production use
- [ ] Explanation of why option exists

**Verify warnings are strong enough:**

- [ ] Uses ⚠️ emoji and "CRITICAL" language
- [ ] States "NEVER use in production"
- [ ] Explains this is for template maintainers only
- [ ] Says "end users should never see this"

### Check Workflow Comments

**Verify workflow file documentation:**

- [ ] Header comment explains initialization requirement
- [ ] Input description warns about production use
- [ ] Inline comments explain skip logic

______________________________________________________________________

## Edge Cases

### Test Case 4: Skip Enabled on Initialized Repo

**Scenario**: Developer accidentally enables skip on initialized repository

**Expected Result:**

- Workflow skips check (as requested)
- Shows warning message
- Continues normally (no harm done)

**Verification:**

- [ ] No negative impact
- [ ] App created correctly

### Test Case 5: Invalid App Name with Skip Enabled

**Scenario**: Skip enabled but other validation fails

**Expected Result:**

- Skip check passes
- Later validation catches invalid input
- Workflow fails at validation step (not init check)

**Verification:**

- [ ] Skip only affects init check
- [ ] Other validations still run

______________________________________________________________________

## Acceptance Criteria

**All of these must pass:**

- [ ] Test Case 1: Default behavior unchanged (fails on uninitialized)
- [ ] Test Case 2: Skip option works for testing
- [ ] Test Case 3: Initialized repos work normally
- [ ] All regression tests pass
- [ ] Documentation complete and clear
- [ ] Workflow YAML syntax valid
- [ ] No breaking changes to existing functionality
- [ ] Skip option defaults to false (safe)

______________________________________________________________________

## Notes for Tester

**Important considerations:**

1. This is a developer-facing feature, not end-user facing
1. The default behavior must remain unchanged (backwards compatible)
1. The skip option should feel "dangerous" (intentionally)
1. Documentation should make it clear this is NOT for normal use

**Testing priority:**

1. **CRITICAL**: Verify default behavior unchanged (Test Case 1)
1. **HIGH**: Verify skip option works (Test Case 2)
1. **MEDIUM**: Verify documentation clarity
1. **LOW**: Edge cases

______________________________________________________________________

**Test Status**: ⏳ Pending execution\
**Last Updated**: January 24, 2026\
**Tester**: _Pending assignment_
