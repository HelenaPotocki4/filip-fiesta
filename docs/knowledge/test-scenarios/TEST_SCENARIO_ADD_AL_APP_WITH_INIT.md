# Test Scenario: Add AL App with Auto-Initialization
**Doc Type**: Knowledge

**Feature**: Add AL App workflow can now initialize repository and create app in one step

**Related Issue**: [BUG] Ad Al App - should replace placeholders for AL projects

**Test Date**: January 24, 2026

______________________________________________________________________

## Overview

The Add AL App workflow now supports **auto-initialization** for AL Language projects. Users can provide initialization inputs (project name, author) when running the workflow, and it will:

1. Replace all template placeholders with project-specific values
1. Create the AL app

This eliminates the need to run the Initialize Repository workflow separately for AL projects.

______________________________________________________________________

## Prerequisites

- Template repository with placeholders ({{PROJECT_NAME}}, {{AUTHOR}}, etc.)
- OR newly created repository from template (not yet initialized)

______________________________________________________________________

## Test Case 1: Initialize + Create App (New Feature)

**Scenario**: User has repository with template placeholders and wants to initialize + create app in one step.

### Steps:

1. **Navigate to Actions Tab**

   - Go to repository → Actions tab
   - Find "➕ Add New AL App" workflow

1. **Run Workflow with Initialization Inputs**

   - Click "Run workflow"

   - Fill in app details:

     - App Name: `MyFirstApp`
     - App Description: `My first Business Central extension`
     - ID Range From: `50100..50199` (or `50100` with To: `50199`)
     - BC Version: `27.0 (BC 2025 Wave 1)`
     - Target: `Cloud`
     - Folder Structure: `By Module (custom folders)`

   - **NEW: Fill in initialization inputs**:

     - 🆕 [INIT] Project Name: `MyBCProject`
     - 🆕 [INIT] Author name: `John Doe`
     - 🆕 [INIT] Author email: `john.doe@example.com` (optional)

1. **Run and Wait**

   - Click "Run workflow" button
   - Wait for workflow to complete (~2-5 minutes)

1. **Review Pull Request**

   - PR should be created automatically
   - PR title: "➕ Add AL App: MyFirstApp (BC 27.0)"
   - PR should contain section: "🆕 Repository Initialization"
   - Check that initialization details are shown

1. **Verify Changes**

   - Check PR files changed

   - Verify `MyFirstApp/` folder created with:

     - `app.json`
     - `README.md`
     - `.vscode/launch.json`
     - `src/` folder structure

   - **Verify placeholders replaced**:

     - Check `SESSION_LOG.md` - should have "MyBCProject" not {{PROJECT_NAME}}
     - Check `README.md` - should have project name not placeholder
     - Check `.github/agents/README.md` - should have project name

1. **Merge PR**

   - Review changes are correct
   - Merge the PR

### Expected Results:

✅ Workflow completes successfully\
✅ PR created with initialization section\
✅ All template placeholders replaced\
✅ AL app created with correct structure\
✅ Repository is fully initialized

______________________________________________________________________

## Test Case 2: Create App Only (Existing Behavior)

**Scenario**: User has already initialized repository, wants to add another app.

### Steps:

1. **Run Workflow WITHOUT Initialization Inputs**

   - Navigate to Actions → Add New AL App

   - Fill in app details only:

     - App Name: `SecondApp`
     - ID Range: `50200..50299`
     - BC Version: `27.0`
     - Other fields as needed

   - **Leave initialization inputs empty**:

     - [INIT] Project Name: (leave empty)
     - [INIT] Author name: (leave empty)

1. **Run and Wait**

   - Workflow should complete successfully
   - No initialization step should run

1. **Verify**

   - PR created without initialization section
   - Only app files created
   - No changes to SESSION_LOG.md or other global files

### Expected Results:

✅ Workflow completes successfully\
✅ PR created without initialization section\
✅ Only app-specific files created\
✅ No global files modified

______________________________________________________________________

## Test Case 3: Error Handling - Placeholders Found, No Init Inputs

**Scenario**: User has repository with placeholders but doesn't provide initialization inputs.

### Steps:

1. **Create/Use Repository with Placeholders**

   - Ensure SESSION_LOG.md contains {{PROJECT_NAME}}

1. **Run Workflow Without Init Inputs**

   - Run Add AL App workflow
   - Fill in app details
   - Leave initialization inputs empty

1. **Expected Behavior**

   - Workflow should FAIL at "Check if repository is initialized" step
   - Error message should explain:
     - Repository has placeholders
     - Two solutions provided:
       1. Provide [INIT] inputs in this workflow
       1. Run Initialize Repository workflow first

### Expected Results:

❌ Workflow fails with helpful error message\
📖 Clear instructions provided\
✅ User knows how to fix the problem

______________________________________________________________________

## Test Case 4: Template Repository (Auto-Skip)

**Scenario**: Running workflow in the template repository itself for testing.

### Steps:

1. **Run in Template Repository**

   - Run workflow in fmoricchatgpt/New-Project-Template (or similar)
   - Repository name contains "template" OR GitHub API shows `is_template: true`

1. **Run Workflow**

   - Can run with or without init inputs
   - Workflow should detect template repository automatically

1. **Expected Behavior**

   - Initialization check automatically skipped
   - Workflow proceeds to create app
   - No error about placeholders

### Expected Results:

✅ Workflow completes successfully\
✅ Template detection works\
✅ Initialization check bypassed

______________________________________________________________________

## Verification Checklist

After running Test Case 1 (Initialize + Create App):

### Global Files (Initialization)

- [ ] `SESSION_LOG.md` - Contains project name, not {{PROJECT_NAME}}
- [ ] `README.md` - Contains project name, not placeholder
- [ ] `.github/agents/README.md` - Contains project name
- [ ] `.github/copilot-instructions.md` - Contains project name and author

### App Files

- [ ] `MyFirstApp/app.json` - Valid JSON, correct configuration
- [ ] `MyFirstApp/README.md` - App-specific documentation
- [ ] `MyFirstApp/.vscode/launch.json` - Debug configuration
- [ ] `MyFirstApp/src/` - Folder structure exists

### Pull Request

- [ ] PR created successfully
- [ ] PR contains "🆕 Repository Initialization" section
- [ ] PR shows initialization details (project name, author)
- [ ] PR shows app configuration table

### Workflow Summary

- [ ] Summary shows "Repository Initialized" section
- [ ] Summary shows initialization details
- [ ] Summary shows app configuration

______________________________________________________________________

## Known Issues / Edge Cases

### Issue 1: Special Characters in Project Name

- **Problem**: Project name with special characters might break sed replacements
- **Workaround**: Use alphanumeric characters and spaces only
- **Fix**: Escape special characters in sed commands (future improvement)

### Issue 2: Running Multiple Times

- **Scenario**: User runs workflow twice with same app name
- **Behavior**: Branch force-pushed, PR updated
- **Expected**: Works correctly (existing behavior preserved)

### Issue 3: Partial Initialization

- **Scenario**: Some files already initialized, some still have placeholders
- **Behavior**: Workflow replaces all placeholders again
- **Expected**: Idempotent - safe to run multiple times

______________________________________________________________________

## Developer Notes

### Implementation Details

**New Inputs** (add-al-app.yml):

```yaml
project_name:
  description: '🆕 [INIT] Project Name (provide if repository has placeholders)'
  required: false
  type: string
author:
  description: '🆕 [INIT] Author name (provide if repository has placeholders)'
  required: false
  type: string
author_email:
  description: '🆕 [INIT] Author email (optional for initialization)'
  required: false
  type: string
  default: 'your.email@example.com'
```

**New Step**: "Replace template placeholders (if needed)"

- Condition: `if: env.NEEDS_INIT == 'true'`
- Reuses sed commands from initialize-repository.yml
- Replaces language-agnostic placeholders only

**Modified Logic**:

1. Check for placeholders in critical files
1. If found:
   - Check if template repository → auto-skip
   - Check if init inputs provided → enable auto-init mode
   - Otherwise → fail with helpful error

### Testing in Template Repository

For template developers testing this workflow:

1. Template repository automatically detected (no need for skip_init_check)
1. Can test with or without init inputs
1. Placeholders expected in template, no errors

______________________________________________________________________

## Conclusion

The Add AL App workflow now supports **one-step initialization + app creation** for AL Language projects. This addresses the issue: "AL language project has no other language dependant. So adding new AL app should rewrite any necessary placeholder."

Users can now:

- Initialize repository and create first app in single workflow run
- OR add additional apps to already-initialized repositories
- Clear error messages guide users when inputs are missing

This maintains backward compatibility while adding powerful new functionality.
