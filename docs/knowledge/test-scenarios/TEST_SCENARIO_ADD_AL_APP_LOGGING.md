# Test Scenario: Add AL App Workflow with Enhanced Logging
**Doc Type**: Knowledge

**Created**: 2026-01-23\
**Issue**: [BUG] Add Al App Update ReadMe if exists\
**Purpose**: Verify enhanced logging helps diagnose jq parsing errors

______________________________________________________________________

## Background

The "Add AL App" workflow was failing with a jq parsing error:

```
Run APP_NAME="BE-terna"
jq: parse error: Invalid numeric literal at line 34, column 0
Error: Process completed with exit code 5.
```

This test scenario validates that the enhanced logging helps identify the root cause.

______________________________________________________________________

## Test Scenario

### Prerequisites

- GitHub repository with the updated add-al-app.yml workflow
- Access to GitHub Actions in the repository
- Ability to trigger workflow_dispatch workflows

______________________________________________________________________

### Test Case 1: Trigger Workflow with Problematic App Name

**Objective**: Reproduce the original error with enhanced logging

**Steps**:

1. Navigate to **Actions** tab in GitHub
1. Select **"➕ Add New AL App"** workflow
1. Click **"Run workflow"** button
1. Fill in the form:
   - **App Name**: `BE-terna`
   - **App Description**: `Test app with hyphen in name`
   - **Publisher**: (leave empty to auto-detect)
   - **ID Range From**: `50100`
   - **ID Range To**: `50199`
   - **App Version**: `1.0.0.0`
   - **Target**: `Cloud`
   - **Folder Structure**: `By Module (custom folders)`
1. Click **"Run workflow"**
1. Wait for workflow to complete
1. Open the workflow run

**Expected Results**:

- ✅ Workflow should show detailed logs for each step
- ✅ "Check for ID range conflicts" step should show:
  - Scanning message with requested range
  - List of app.json files found (or message if none)
  - First 10 lines of each app.json
  - Parsed ID ranges or error messages
- ✅ "Update root README if exists" step should show:
  - Whether README.md exists
  - Raw JSON content of each app.json (first 20 lines)
  - Success/failure for each field extraction
  - Final count of apps processed

**What to Look For in Logs**:

1. **In "Check for ID range conflicts" step**:

   ```
   🔍 Checking for ID range conflicts...
      Requested range: 50100 - 50199
   🔍 Scanning for existing AL apps...
   ℹ️  No existing AL apps found (no app.json files)
   ✅ No existing apps to check for conflicts
   ✅ No ID range conflicts detected
   ```

1. **In "Update root README if exists" step**:

   ```
   🔍 Checking for root README.md...
   ✅ README.md exists, updating with app list
   🔍 Scanning for AL apps (directories with app.json)...
      📦 Found app.json: BE-terna/app.json
      📄 Raw JSON content of BE-terna/app.json:
   {
     "id": "...",
     "name": "BE-terna",
     ...
   }
      🔍 Extracting fields from BE-terna/app.json...
      ✅ Name: BE-terna
      ✅ Description: Test app with hyphen in name
      ✅ Version: 1.0.0.0
      ✅ ID Range From: 50100
      ✅ ID Range To: 50199
   ✅ Updated root README.md with 1 app(s)
   ```

**If Errors Occur**:

- Look for ❌ ERROR messages in the logs
- Check the "Raw JSON content" output - does it look valid?
- Check for jq exit codes - what is the specific error?
- Look for "Parse Error" in extracted field values

______________________________________________________________________

### Test Case 2: Add App to Repository with Existing Apps

**Objective**: Verify conflict detection works with multiple apps

**Steps**:

1. Ensure at least one AL app already exists in the repository
1. Run workflow with:
   - **App Name**: `SecondApp`
   - **ID Range From**: `50200`
   - **ID Range To**: `50299`
   - Other fields: use defaults
1. Review logs

**Expected Results**:

- ✅ Should detect existing app and log its ID range
- ✅ Should confirm no conflict
- ✅ Should update README with both apps

______________________________________________________________________

### Test Case 3: Trigger Conflict Detection

**Objective**: Verify conflict detection works correctly

**Steps**:

1. Ensure at least one AL app exists with range 50100-50199
1. Run workflow with:
   - **App Name**: `ConflictTest`
   - **ID Range From**: `50150` (overlaps existing)
   - **ID Range To**: `50250`
1. Review logs

**Expected Results**:

- ✅ Should detect conflict
- ✅ Should show existing range and requested range
- ✅ Should exit with error code 1
- ✅ Logs should clearly indicate which app has the conflict

______________________________________________________________________

## Analysis Steps

### After Running Tests

1. **Review Workflow Logs**:

   - Open the failed workflow run
   - Expand each step to see detailed logs
   - Look for specific error messages

1. **Identify Root Cause**:

   - Is jq failing to parse a specific app.json?
   - Is the error in the "Check for ID range conflicts" step?
   - Is the error in the "Update root README if exists" step?
   - What is the exact line number and error message?

1. **Check for Common Issues**:

   - Invalid JSON in existing app.json files
   - Special characters in app names (hyphens, spaces)
   - README.md with malformed content
   - Shell variable expansion issues

1. **Document Findings**:

   - Copy relevant log excerpts
   - Note the specific step that fails
   - Identify the app.json file causing issues (if any)

______________________________________________________________________

## Expected Outcomes

### Success Criteria

- ✅ Workflow provides clear, detailed logs
- ✅ Easy to identify which app.json file is being processed
- ✅ Raw JSON content is visible before parsing attempts
- ✅ Specific jq errors are captured and displayed
- ✅ Root cause of original error is identifiable from logs

### Common Issues to Diagnose

1. **Invalid JSON in app.json**:

   - Look for syntax errors in "Raw JSON content" output
   - Check for trailing commas, missing quotes, etc.

1. **README.md Issues**:

   - Check if README.md exists in root
   - Verify it's a text file, not binary

1. **Shell Variable Issues**:

   - Look for variable expansion problems with app names
   - Check for special character handling

______________________________________________________________________

## Next Steps After Testing

Based on test results:

1. **If logs reveal the issue**:

   - Document the root cause
   - Implement targeted fix
   - Re-test

1. **If logs are unclear**:

   - Add even more detailed logging to specific areas
   - Test in a minimal reproduction case

1. **If app name is the issue**:

   - Add input validation for app names
   - Escape special characters properly
   - Add warnings for problematic characters

______________________________________________________________________

## Validation Checklist

- [ ] Workflow completed (success or failure with logs)
- [ ] Logs show detailed information for ID range check
- [ ] Logs show detailed information for README update
- [ ] Raw JSON content is visible in logs
- [ ] jq errors (if any) are clearly displayed
- [ ] Can identify root cause from logs
- [ ] Documentation updated with findings

______________________________________________________________________

## Rollback Plan

If this change causes issues:

1. Revert add-al-app.yml to previous version
1. Use manual debugging with local jq testing
1. Consider alternative JSON parsing approaches

______________________________________________________________________

**Notes**: This enhanced logging is diagnostic in nature and can remain in the workflow permanently as it provides valuable debugging information without significant performance impact.
