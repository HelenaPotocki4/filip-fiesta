# Test Scenario: Add AL App Workflow Fix

**Feature**: Add New AL App Workflow (Bug Fix)  
**Date Created**: January 23, 2026  
**Status**: Ready for Testing  
**Related Issue**: [BUG] Add AL App - jq parse error with BE-terna

---

## Overview

This test scenario validates the fix for the missing `id_range_to` input parameter in the "Add New AL App" workflow. The bug caused JSON parsing errors when attempting to create new AL apps.

### Bug Summary

**Problem**: Workflow referenced `inputs.id_range_to` but never defined it in workflow_dispatch inputs.  
**Symptom**: `jq: parse error: Unmatched '}' at line 34, column 5`  
**Fix**: Added `id_range_to` input definition to workflow inputs section.

---

## Prerequisites

- Access to the repository with the fix applied
- Permission to run GitHub Actions workflows
- Understanding of AL Language ID ranges (50100-99999)

---

## Test Case 1: Basic App Creation with ID Range

**Objective**: Verify the workflow accepts both id_range_from and id_range_to and creates valid app.json.

### Steps

1. **Navigate to Actions**
   - Go to repository Actions tab
   - Find "➕ Add New AL App" workflow

2. **Run Workflow with Valid Inputs**
   - Click "Run workflow"
   - Fill in:
     ```
     App Name: BE-terna
     App Description: BE-terna extension
     Publisher: (leave empty)
     ID Range From: 50100
     ID Range To: 50199
     App Version: 1.0.0.0
     Target: Cloud
     Folder Structure: By Module (custom folders)
     ```
   - Click "Run workflow"

3. **Monitor Workflow Execution**
   - Watch workflow progress
   - All steps should complete successfully
   - No jq parse errors should occur

4. **Review Created PR**
   - Open the Pull Request created by workflow
   - Check PR title: "➕ Add AL App: BE-terna"
   - Review PR description

5. **Verify app.json Structure**
   - View `BE-terna/app.json` in the PR
   - Check JSON is valid (no parsing errors)
   - Verify `idRanges` section

### Expected Results

**✅ Workflow Success:**
- No errors during execution
- All steps pass with green checkmarks
- PR created successfully

**✅ app.json Content:**
```json
{
  "id": "<valid-guid>",
  "name": "BE-terna",
  "idRanges": [
    {
      "from": 50100,
      "to": 50199
    }
  ],
  ...
}
```

**✅ Validation Messages:**
- "✅ Inputs validated"
- "App Name: BE-terna"
- "ID Range: 50100 - 50199 (100 IDs)"
- "✅ No ID range conflicts detected"

---

## Test Case 2: ID Range Validation - End Less Than Start

**Objective**: Verify validation catches invalid ID ranges where end < start.

### Steps

1. **Run Workflow with Invalid Range**
   - App Name: InvalidRangeTest
   - ID Range From: 50200
   - ID Range To: 50150 (less than From)
   - Other fields: use defaults

2. **Check Workflow Result**
   - Workflow should fail
   - Check error message in logs

### Expected Results

**❌ Workflow Should Fail:**
- Error message: "❌ Error: ID range end must be greater than start"
- Exit code: 1
- No PR created

---

## Test Case 3: ID Range Validation - Small Range Warning

**Objective**: Verify warning is shown for small ID ranges.

### Steps

1. **Run Workflow with Small Range**
   - App Name: SmallRangeTest
   - ID Range From: 50300
   - ID Range To: 50320 (only 21 IDs)
   - Other fields: use defaults

2. **Check Workflow Logs**
   - Look for warning messages

### Expected Results

**⚠️ Workflow Should Warn:**
- Warning: "ID range is small (21 IDs). Recommended: 100+ IDs per app"
- Workflow continues (not a fatal error)
- PR created successfully

---

## Test Case 4: Multiple Apps with Different Ranges

**Objective**: Verify multiple apps can be created with non-overlapping ID ranges.

### Steps

1. **Create First App**
   - App Name: FirstApp
   - ID Range From: 50100
   - ID Range To: 50199
   - Merge PR

2. **Create Second App**
   - App Name: SecondApp
   - ID Range From: 50200
   - ID Range To: 50299
   - Run workflow

3. **Verify No Conflicts**
   - Workflow should succeed
   - Check conflict detection messages

### Expected Results

**✅ Both Apps Created:**
- FirstApp: 50100-50199
- SecondApp: 50200-50299
- Both PRs created successfully
- Root README.md updated with app table

---

## Test Case 5: ID Range Conflict Detection

**Objective**: Verify overlapping ID ranges are detected and rejected.

### Steps

1. **Setup: Create First App**
   - App Name: ExistingApp
   - ID Range From: 50100
   - ID Range To: 50199
   - Merge PR

2. **Attempt Overlapping App**
   - App Name: ConflictingApp
   - ID Range From: 50150
   - ID Range To: 50250
   - Run workflow

3. **Check Workflow Result**
   - Should fail at "Check for ID range conflicts" step

### Expected Results

**❌ Workflow Should Fail:**
- Error: "❌ Error: ID range conflicts with existing app"
- Shows existing range: 50100 - 50199
- Shows requested range: 50150 - 50250
- Provides suggestions for alternative ranges
- Exit code: 1
- No PR created

---

## Test Case 6: Special Characters in App Name

**Objective**: Verify workflow handles special characters and provides appropriate warnings.

### Steps

1. **Run with Hyphenated Name**
   - App Name: BE-terna
   - ID Range From: 50100
   - ID Range To: 50199
   - Other fields: defaults

2. **Run with Spaces**
   - App Name: My Sales App
   - ID Range From: 50200
   - ID Range To: 50299
   - Other fields: defaults

### Expected Results

**✅ Hyphenated Name (BE-terna):**
- Should work fine
- No warnings about name format
- Valid app created

**⚠️ Name with Spaces:**
- Warning: "App name contains spaces. Consider using PascalCase."
- Workflow continues
- App still created (GitHub Actions allows it)

---

## Test Case 7: Large ID Range

**Objective**: Verify workflow handles large but valid ID ranges.

### Steps

1. **Run with Large Range**
   - App Name: LargeRangeApp
   - ID Range From: 50100
   - ID Range To: 50999 (900 IDs)
   - Other fields: defaults

### Expected Results

**✅ Workflow Success:**
- No warnings about range size
- Valid app.json created
- idRanges: { from: 50100, to: 50999 }
- PR created successfully

---

## Test Case 8: Edge Case - Maximum ID Range

**Objective**: Test at the upper boundary of allowed IDs.

### Steps

1. **Run with Maximum Range**
   - App Name: MaxRangeApp
   - ID Range From: 99900
   - ID Range To: 99999
   - Other fields: defaults

### Expected Results

**✅ Workflow Success:**
- Validation passes (within 50100-99999)
- Valid app created
- idRanges: { from: 99900, to: 99999 }

---

## Test Case 9: Edge Case - Minimum ID Range

**Objective**: Test at the lower boundary of allowed IDs.

### Steps

1. **Run with Minimum Range**
   - App Name: MinRangeApp
   - ID Range From: 50100
   - ID Range To: 50149
   - Other fields: defaults

### Expected Results

**⚠️ Workflow Warns:**
- Warning: "ID range is small (50 IDs)"
- Workflow continues
- Valid app created

---

## Test Case 10: Invalid ID Below Minimum

**Objective**: Verify validation rejects IDs below 50100.

### Steps

1. **Run with Invalid Low Range**
   - App Name: InvalidLowApp
   - ID Range From: 1000
   - ID Range To: 1099
   - Other fields: defaults

### Expected Results

**❌ Workflow Should Fail:**
- Error: "❌ Error: ID range start must be between 50100 and 99999"
- Exit code: 1
- No PR created

---

## Success Criteria

### All Test Cases Must Pass:
- ✅ Test Case 1: Basic creation with valid range
- ✅ Test Case 2: Rejects end < start
- ✅ Test Case 3: Warns on small ranges
- ✅ Test Case 4: Multiple apps work
- ✅ Test Case 5: Detects range conflicts
- ✅ Test Case 6: Handles special chars
- ✅ Test Case 7: Large ranges work
- ✅ Test Case 8: Maximum boundary works
- ✅ Test Case 9: Minimum boundary works
- ✅ Test Case 10: Rejects invalid IDs

### Key Validations:
- ✅ No jq parse errors
- ✅ Valid JSON in app.json
- ✅ ID range validation works
- ✅ Conflict detection works
- ✅ PRs created successfully
- ✅ Workflow completes without errors

---

## Rollback Plan

If the fix causes new issues:
1. Revert commit that added `id_range_to` input
2. Investigate if additional changes needed
3. Consider alternative approach (e.g., calculate range from single value)

---

## Notes for Testers

- **ID Range Best Practices**: Use 100-200 IDs per app for flexibility
- **Naming Convention**: PascalCase recommended (e.g., SalesEnhancement)
- **Common Ranges**: 50100-50199 (1st), 50200-50299 (2nd), 50300-50399 (3rd)
- **BC Requirement**: IDs 50100-99999 are reserved for custom extensions

---

## Automated Testing Opportunities

Consider adding automated tests for:
- YAML validation (syntax check)
- Input validation logic (unit tests for bash validation)
- app.json template (JSON schema validation)
- Conflict detection algorithm (test with mock data)

---

**Last Updated**: January 23, 2026  
**Test Status**: Awaiting manual verification
