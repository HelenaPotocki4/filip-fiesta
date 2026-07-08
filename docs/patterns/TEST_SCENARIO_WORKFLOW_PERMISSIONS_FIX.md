# Test Scenario: GitHub Workflow Permissions Fix

**Test ID**: TEST-WORKFLOW-PERMS-001\
**Feature**: GitHub Actions Workflow Permissions\
**Test Type**: Integration Test\
**Priority**: Critical\
**Created**: January 25, 2026\
**Status**: Ready for Testing

______________________________________________________________________

## Overview

This test scenario validates the fix for the workflow permissions bug where repository initialization fails when trying to push changes that include workflow files.

### Problem Being Fixed

**Original Issue**: [BUG] Initialize Repository workflow fails with permission error

**Symptoms**:

```
! [remote rejected] init/repository-be-terna-retail -> init/repository-be-terna-retail 
(refusing to allow a GitHub App to create or update workflow `.github/workflows/add-al-app.yml` 
without `workflows` permission)
error: failed to push some refs to 'https://github.com/...'
```

**Root Cause**:

- Workflows missing `workflows: write` permission
- GitHub requires explicit permission to modify `.github/workflows/` files
- Affects any workflow that commits changes including workflow files

______________________________________________________________________

## Solution Implemented

### Changes Made

**Files Modified**:

1. `.github/workflows/initialize-repository.yml` (line 90-93)
1. `.github/workflows/add-al-app.yml` (line 90-93)

**Change**:

```yaml
# Before (missing workflows: write)
permissions:
  contents: write
  pull-requests: write

# After (fixed)
permissions:
  contents: write
  pull-requests: write
  workflows: write  # ← Added
```

### Supporting Documentation

**Created**:

1. `.github/agents/workflow-agent.md` - Expert agent for workflow issues
1. Updated `.github/copilot-instructions.md` - Added "GitHub Actions Workflow Permissions" section
1. Updated `.github/agents/README.md` - Added Workflow Agent documentation

______________________________________________________________________

## Test Cases

### Test Case 1: Initialize New Repository from Template (Primary Fix)

**Scenario**: User creates a new repository from this template and runs initialization workflow

**Prerequisites**:

- GitHub account with permission to create repositories
- Template repository is public or user has access
- User has "Actions" enabled in their GitHub settings

**Steps**:

1. Go to https://github.com/fmoricchatgpt/New-Project-Template
1. Click "Use this template" → "Create a new repository"
1. Enter repository details:
   - Repository name: `test-init-permissions`
   - Description: `Testing workflow permissions fix`
   - Visibility: Private (or Public)
1. Click "Create repository"
1. Navigate to Actions → "🚀 Initialize Repository"
1. Click "Run workflow"
1. Fill in inputs:
   - Project Name: `BE-terna Retail` (or any name)
   - Project Description: `Testing permissions`
   - Primary Language: `BC AL`
   - Author: `Test User`
   - Database: `SQL Server` (for AL projects)
   - Architecture Pattern: `Layered Architecture`
1. Click "Run workflow"
1. Wait for workflow to complete
1. Check workflow logs
1. Verify PR was created

**Expected Results**:

- ✅ Workflow completes successfully (no permission errors)
- ✅ Branch `init/be-terna-retail` created and pushed
- ✅ No error message: "refusing to allow a GitHub App to create or update workflow"
- ✅ Log shows: "📤 Pushing branch to remote..." followed by success
- ✅ PR created with all initialization changes
- ✅ Workflow files (`.github/workflows/*.yml`) are modified in the PR
- ✅ No errors related to permissions in workflow log

**How to Verify Success**:

```bash
# Check workflow run in GitHub Actions UI
# Should see green checkmark, not red X

# In PR, verify workflow files were modified
git diff main...init/be-terna-retail .github/workflows/add-al-app.yml
# Should show {{PROJECT_NAME}} replaced with actual project name
```

______________________________________________________________________

### Test Case 2: Add AL App in Initialized Repository

**Scenario**: After successful initialization, user runs "Add AL App" workflow

**Prerequisites**:

- Test Case 1 completed successfully
- Initialization PR merged to main
- Repository contains initialized AL project

**Steps**:

1. Navigate to Actions → "➕ Add New AL App"
1. Click "Run workflow"
1. Fill in inputs:
   - App Name: `WarehouseExtension`
   - Description: `Warehouse management`
   - ID Range From: `50100`
   - ID Range To: `50199`
   - BC Version: `27.0 (BC 2025 Wave 1)`
   - Target: `Cloud`
   - Folder Structure: `By Module`
1. Click "Run workflow"
1. Wait for workflow to complete
1. Check workflow logs
1. Verify PR was created

**Expected Results**:

- ✅ Workflow completes successfully
- ✅ Branch `feature/add-app-warehouseextension` created and pushed
- ✅ No permission errors in logs
- ✅ PR created with new app files
- ✅ If workflow modifies any workflow files, no permission errors

______________________________________________________________________

### Test Case 3: Re-run Initialize Workflow (Idempotency)

**Scenario**: User runs initialize workflow again on same repository (edge case)

**Prerequisites**:

- Test Case 1 completed
- Initialization PR may or may not be merged

**Steps**:

1. Navigate to Actions → "🚀 Initialize Repository"
1. Click "Run workflow"
1. Use SAME inputs as Test Case 1
1. Click "Run workflow"
1. Wait for workflow to complete

**Expected Results**:

- ✅ Workflow completes successfully (or fails gracefully with clear message)
- ✅ No permission errors related to workflow files
- ✅ If branch exists, uses force-push pattern
- ✅ PR updated (not create new PR)
- ✅ Clear messages in log about existing branch/PR

______________________________________________________________________

### Test Case 4: Verify YAML Syntax (Automated)

**Scenario**: Validate workflow YAML syntax is correct

**Steps**:

1. Clone the repository
1. Run YAML validation:
   ```bash
   python -c "import yaml; yaml.safe_load(open('.github/workflows/initialize-repository.yml')); print('✅ Valid')"
   python -c "import yaml; yaml.safe_load(open('.github/workflows/add-al-app.yml')); print('✅ Valid')"
   ```

**Expected Results**:

- ✅ Both commands output "✅ Valid"
- ✅ No YAML parsing errors
- ✅ No syntax errors in workflows

______________________________________________________________________

### Test Case 5: Verify Permissions Block Syntax

**Scenario**: Ensure permissions are correctly formatted in workflows

**Steps**:

1. Open `.github/workflows/initialize-repository.yml`
1. Locate permissions block (around line 90)
1. Verify format

**Expected Format**:

```yaml
permissions:
  contents: write
  pull-requests: write
  workflows: write
```

**Expected Results**:

- ✅ All three permissions present
- ✅ Indentation is correct (2 spaces)
- ✅ No extra permissions (principle of least privilege)
- ✅ Same format in `add-al-app.yml`

______________________________________________________________________

## Automated Validation

### Shell Script to Validate

```bash
#!/bin/bash
# validate-workflow-permissions.sh

echo "🔍 Validating workflow permissions fix..."

# Check initialize-repository.yml
if grep -A 3 "^permissions:" .github/workflows/initialize-repository.yml | grep -q "workflows: write"; then
  echo "✅ initialize-repository.yml has workflows: write"
else
  echo "❌ initialize-repository.yml missing workflows: write"
  exit 1
fi

# Check add-al-app.yml
if grep -A 3 "^permissions:" .github/workflows/add-al-app.yml | grep -q "workflows: write"; then
  echo "✅ add-al-app.yml has workflows: write"
else
  echo "❌ add-al-app.yml missing workflows: write"
  exit 1
fi

# Validate YAML syntax
python -c "import yaml; yaml.safe_load(open('.github/workflows/initialize-repository.yml'))" 2>/dev/null
if [ $? -eq 0 ]; then
  echo "✅ initialize-repository.yml: Valid YAML"
else
  echo "❌ initialize-repository.yml: Invalid YAML"
  exit 1
fi

python -c "import yaml; yaml.safe_load(open('.github/workflows/add-al-app.yml'))" 2>/dev/null
if [ $? -eq 0 ]; then
  echo "✅ add-al-app.yml: Valid YAML"
else
  echo "❌ add-al-app.yml: Invalid YAML"
  exit 1
fi

echo "✅ All validations passed!"
```

**Usage**:

```bash
chmod +x validate-workflow-permissions.sh
./validate-workflow-permissions.sh
```

______________________________________________________________________

## Rollback Plan

**If this fix causes issues:**

1. **Revert the change**:

   ```bash
   git revert <commit-sha>
   ```

1. **Remove `workflows: write` from both files**

1. **Alternative solution**: Don't modify workflow files during initialization

   - Keep workflow files with placeholders
   - Document manual replacement steps
   - Less user-friendly but avoids permission requirement

______________________________________________________________________

## Documentation Checklist

Verify all documentation is updated:

- [x] `.github/agents/workflow-agent.md` - Created
- [x] `.github/agents/README.md` - Updated with Workflow Agent
- [x] `.github/copilot-instructions.md` - Added "GitHub Actions Workflow Permissions" section
- [x] `docs/test-scenarios/TEST_SCENARIO_WORKFLOW_PERMISSIONS_FIX.md` - This file
- [ ] `SESSION_LOG.md` - Update with session details (pending)
- [ ] `docs/pending-updates/INDEX.md` - Mark as completed (if tracked)

______________________________________________________________________

## Related Issues and PRs

- **Original Issue**: [BUG] Initialize Repository workflow fails with permission error
- **Fix PR**: #[number] - Add workflows: write permission and create Workflow Agent
- **Related Test Scenario**: `TEST_SCENARIO_ADD_AL_APP_MERGE_CONFLICT_FIX.md`
- **Related Documentation**: `.github/copilot-instructions.md` (GitHub Actions Workflow Permissions section)

______________________________________________________________________

## Success Criteria

**This fix is successful if:**

1. ✅ Users can initialize new repositories from template without permission errors
1. ✅ Workflow files can be modified during initialization
1. ✅ No security vulnerabilities introduced by broader permissions
1. ✅ Documentation is clear and comprehensive
1. ✅ Workflow Agent helps users with future CI/CD issues
1. ✅ Pattern is reusable for other projects/templates

______________________________________________________________________

## Post-Implementation Notes

**Implementation Date**: January 25, 2026\
**Implemented By**: Copilot Agent\
**Tested By**: [Pending]\
**Status**: ✅ Implemented, awaiting user testing

**Notes**:

- Simple fix: Added one line to each workflow
- Created comprehensive Workflow Agent for future CI/CD work
- Documented pattern in custom instructions for template users
- All YAML syntax validated successfully
