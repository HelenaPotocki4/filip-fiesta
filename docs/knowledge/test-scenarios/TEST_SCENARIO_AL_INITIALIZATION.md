# Test Scenario: AL Repository Initialization
**Doc Type**: Knowledge

**Feature**: AL Language Repository Initialization\
**Date Created**: January 23, 2026\
**Last Updated**: January 23, 2026\
**Status**: Ready for Testing

______________________________________________________________________

## Overview

This test scenario validates the complete AL Language repository initialization workflow, including:

- BC 27.0 version updates
- AL-specific initialization (no Python script)
- Automatic first app creation
- Multi-app support via add-al-app workflow
- Flexible folder structure options

______________________________________________________________________

## Prerequisites

- GitHub account with access to the template repository
- Basic understanding of Business Central AL Language
- VS Code with AL Language extension (for manual verification)

______________________________________________________________________

## Test Case 1: Initialize AL Repository with Defaults

**Objective**: Verify that AL repository initialization creates a proper first app with all required files.

### Steps

1. **Navigate to Repository**

   - Go to the template repository
   - Click "Use this template" or navigate to Actions

1. **Run Initialize Repository Workflow**

   - Go to Actions → "🚀 Initialize Repository"
   - Click "Run workflow"
   - Fill in inputs:
     ```
     Project Name: TestALProject
     Description: Test AL repository initialization
     Primary Language: BC AL
     Tech Stack: (leave empty - auto-filled)
     Author: Test User
     Author Email: test@example.com
     ```
   - Leave other fields with defaults
   - Click "Run workflow"

1. **Wait for Workflow Completion**

   - Workflow should complete successfully
   - Check for PR creation

1. **Review Pull Request**

   - Open the created PR
   - Title should be: "🚀 Initialize Repository: TestALProject"
   - Review PR description

### Expected Results

**✅ PR Description Should Show:**

- Language: AL Language (Business Central)
- Tech Stack: AL Language
- BC Version: 27.0
- First App: TestALProject
- ID Range: 50100-50199
- Folder Structure: Module-based (recommended)

**✅ Files Created:**

```
TestALProject/
├── app.json              # BC 27.0, unique GUID, ID: 50100-50199
├── .vscode/
│   └── launch.json       # VS Code debug configuration
├── README.md             # Comprehensive app guide
└── src/
    └── .examples/        # Module organization guide
        └── README.md
```

**✅ app.json Should Contain:**

- Valid GUID (lowercase, proper format)
- `"name": "TestALProject"`
- `"platform": "27.0.0.0"`
- `"application": "27.0.0.0"`
- `"runtime": "12.0"`
- `"idRanges": [{"from": 50100, "to": 50199}]`
- Dependencies: System Application 27.0.0.0, Base Application 27.0.0.0
- `"features": ["NoImplicitWith"]`
- `"target": "Cloud"`

**✅ launch.json Should Contain:**

- Valid VS Code AL debug configuration
- BC server settings

**✅ README.md Should Include:**

- App overview with version and publisher
- ID range documentation (50100-50199)
- Module-based structure explanation
- Development guide
- Best practices section
- Instructions for adding more apps

**✅ SESSION_LOG.md Should Be Updated:**

- Shows AL-specific content
- Documents first app creation
- Lists ID range allocation
- Notes module-based structure

**✅ Placeholders Replaced:**

- All `{{PROJECT_NAME}}` replaced with "TestALProject"
- All `{{AUTHOR}}` replaced with "Test User"
- All AL-specific placeholders replaced

______________________________________________________________________

## Test Case 2: Add Second AL App to Repository

**Objective**: Verify multi-app support and ID range conflict detection.

### Steps

1. **Merge First PR**

   - Merge the initialization PR from Test Case 1

1. **Run Add New AL App Workflow**

   - Go to Actions → "➕ Add New AL App"
   - Click "Run workflow"
   - Fill in inputs:
     ```
     App Name: SalesEnhancement
     Description: Sales enhancement module
     Publisher: (leave empty - inherit)
     ID Range From: 50200
     ID Range To: 50299
     App Version: 1.0.0.0
     Folder Structure: By Module (custom folders)
     Target: Cloud
     ```
   - Click "Run workflow"

1. **Wait for Workflow Completion**

   - Workflow should complete successfully
   - Check for PR creation

1. **Review Pull Request**

   - Open the created PR
   - Title should be: "➕ Add AL App: SalesEnhancement"

### Expected Results

**✅ PR Should Show:**

- App Name: SalesEnhancement
- ID Range: 50200-50299
- GUID: New unique GUID
- Publisher: Inherited from TestALProject
- Folder Structure: By Module

**✅ Files Created:**

```
SalesEnhancement/
├── app.json              # BC 27.0, unique GUID, ID: 50200-50299
├── .vscode/
│   └── launch.json
├── README.md
└── src/
    └── .examples/
```

**✅ ID Range Validation:**

- No conflict with TestALProject (50100-50199)
- Second app uses 50200-50299

**✅ Root README Updated:**

- Should contain table listing both apps
- Shows ID ranges for each app

______________________________________________________________________

## Test Case 3: ID Range Conflict Detection

**Objective**: Verify that overlapping ID ranges are detected and prevented.

### Steps

1. **Run Add New AL App Workflow with Conflicting Range**

   - Go to Actions → "➕ Add New AL App"
   - Fill in inputs:
     ```
     App Name: ConflictingApp
     ID Range From: 50150
     ID Range To: 50250
     ```
   - Click "Run workflow"

1. **Check Workflow Result**

   - Workflow should FAIL

### Expected Results

**✅ Workflow Should Fail with Error:**

- Error message indicates ID range conflict
- Shows existing range: 50100-50199 (TestALProject)
- Shows conflicting range: 50150-50250
- Suggests alternative ranges

**✅ No PR Created:**

- Workflow stops before creating PR
- No files modified

______________________________________________________________________

## Test Case 4: Folder Structure Options

**Objective**: Verify all three folder structure options work correctly.

### Steps

Test each folder structure option:

1. **By Object Type (Traditional)**

   - Create app with "By Object Type" option
   - Verify folders: Tables/, Pages/, Codeunits/, Reports/, etc.

1. **By Module (Recommended)**

   - Create app with "By Module" option
   - Verify .examples/ folder with organization guide
   - Check README mentions module organization

1. **Flat (Small Apps)**

   - Create app with "Flat" option
   - Verify only src/ folder created
   - Check README mentions flat structure

### Expected Results

**✅ Each Structure Option:**

- Creates appropriate folder structure
- README documents the chosen structure
- .examples/ or helper files included where appropriate

______________________________________________________________________

## Test Case 5: Version and Dependencies

**Objective**: Verify BC 27.0 is used throughout.

### Steps

1. **Check All app.json Files**
   - Review platform version
   - Review application version
   - Review runtime version
   - Review dependencies

### Expected Results

**✅ All app.json Files Should Have:**

- `"platform": "27.0.0.0"`
- `"application": "27.0.0.0"`
- `"runtime": "12.0"`
- System Application dependency: `"version": "27.0.0.0"`
- Base Application dependency: `"version": "27.0.0.0"`

______________________________________________________________________

## Test Case 6: VS Code Integration

**Objective**: Verify the created AL app can be opened in VS Code.

### Steps

1. **Clone Repository**

   - Clone the initialized repository locally

1. **Open First App in VS Code**

   - Open `TestALProject/` folder in VS Code
   - Install AL Language extension if not installed

1. **Check Configuration**

   - Verify launch.json is recognized
   - Check for AL Language IntelliSense

1. **Create Test Object**

   - Create `src/Test.Codeunit.al`:

   ```al
   codeunit 50100 "Test Codeunit"
   {
       trigger OnRun()
       begin
           Message('Hello from TestALProject');
       end;
   }
   ```

1. **Compile (Optional)**

   - Press F5 to attempt compilation
   - Verify no syntax errors in test object

### Expected Results

**✅ VS Code Should:**

- Recognize AL project structure
- Load launch.json configuration
- Provide AL Language IntelliSense
- Allow object creation with proper syntax highlighting

______________________________________________________________________

## Test Case 7: Python Script Skipped for AL

**Objective**: Verify Python initialization script is NOT used for AL projects.

### Steps

1. **Review Workflow Logs**
   - Open workflow run from Test Case 1
   - Check "Run initialization script" step
   - Check "Run AL-specific initialization" step
   - Check "Create first AL app" step

### Expected Results

**✅ Workflow Logs Should Show:**

- "Run initialization script" step: SKIPPED (conditional)
- "Run AL-specific initialization" step: EXECUTED
- "Create first AL app" step: EXECUTED
- Message: "🔧 Running AL-specific initialization..."
- Message: "📦 Creating first AL app..."
- Message: "✅ AL app created: TestALProject"

______________________________________________________________________

## Test Case 8: Placeholder Replacement

**Objective**: Verify all AL-specific placeholders are replaced correctly.

### Steps

1. **Search for Unreplaced Placeholders**
   - In the PR, search for `{{` in modified files
   - Check key files: README.md, SESSION_LOG.md, .github/copilot-instructions.md

### Expected Results

**✅ No Unreplaced Placeholders:**

- All `{{PROJECT_NAME}}` replaced
- All `{{AUTHOR}}` replaced
- All `{{VERSION}}` replaced
- All `{{TECH_STACK}}` replaced to "AL Language"
- All `{{DATABASE}}` replaced to "Business Central Database (Built-in)"
- All `{{ARCHITECTURE_PATTERN}}` replaced
- All `{{GUI_FRAMEWORK}}` replaced to "BC Web Client (Built-in)"
- All `{{TEST_FRAMEWORK}}` replaced to "AL Test Codeunits"

______________________________________________________________________

## Test Case 9: Multi-App Repository Structure

**Objective**: Verify repository supports multiple apps correctly.

### Steps

1. **After Adding Multiple Apps**

   - Have 3+ apps in repository
   - Each with different ID ranges

1. **Verify Root Structure**

   ```
   Repo/
   ├── TestALProject/      # ID: 50100-50199
   ├── SalesEnhancement/   # ID: 50200-50299
   ├── WarehouseModule/    # ID: 50300-50399
   ├── README.md           # Lists all apps
   └── .github/
   ```

1. **Check Root README**

   - Should have table with all apps
   - Each app listed with ID range

### Expected Results

**✅ Repository Structure:**

- Each app in its own root-level folder
- Each app has its own app.json
- No apps/ wrapper directory
- Root README documents all apps

______________________________________________________________________

## Test Case 10: GUID Uniqueness

**Objective**: Verify each app gets a unique GUID.

### Steps

1. **Extract GUIDs**

   - From TestALProject/app.json
   - From SalesEnhancement/app.json
   - From any additional apps

1. **Compare GUIDs**

   - Ensure all are different
   - Ensure all are valid UUID format
   - Ensure all are lowercase

### Expected Results

**✅ GUID Validation:**

- Each app has different GUID
- Format: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`
- All lowercase
- Valid UUID v4 format

______________________________________________________________________

## Edge Cases & Error Conditions

### Edge Case 1: Empty Project Name

- Should fail validation
- Error message shown

### Edge Case 2: ID Range Too Small

- Range < 50 IDs
- Warning message shown
- Workflow continues but warns user

### Edge Case 3: ID Range Outside 50100-99999

- Should fail validation
- Error indicates custom extensions must use 50100-99999

### Edge Case 4: Duplicate App Name

- Should fail
- Error indicates app directory already exists

______________________________________________________________________

## Performance Criteria

- Initialization workflow: < 2 minutes
- Add app workflow: < 1 minute
- PR creation: < 30 seconds

______________________________________________________________________

## Success Criteria

**✅ All Test Cases Pass:**

- [ ] Test Case 1: Initialize AL Repository
- [ ] Test Case 2: Add Second App
- [ ] Test Case 3: ID Conflict Detection
- [ ] Test Case 4: Folder Structure Options
- [ ] Test Case 5: Version Dependencies
- [ ] Test Case 6: VS Code Integration
- [ ] Test Case 7: Python Script Skipped
- [ ] Test Case 8: Placeholder Replacement
- [ ] Test Case 9: Multi-App Structure
- [ ] Test Case 10: GUID Uniqueness

**✅ No Errors:**

- No workflow failures
- No broken files
- No unreplaced placeholders
- No conflicting ID ranges

**✅ Documentation:**

- README files are comprehensive
- SESSION_LOG properly updated
- PR summaries are clear

______________________________________________________________________

## Known Limitations

1. Manual BC server configuration required in launch.json
1. .alpackages/ folder not created (user must download symbols)
1. No automatic BC server connection testing

______________________________________________________________________

## Notes for Testers

- Use a test repository, not production
- Keep test apps simple (no actual AL code needed for structure testing)
- Focus on workflow execution and file creation
- Verify generated GUIDs are actually unique

______________________________________________________________________

**Test Execution Date**: \_\_\_\_\_\_\_\_\_\_\_\_\_\
**Tester Name**: \_\_\_\_\_\_\_\_\_\_\_\_\_\
**Result**: ☐ Pass ☐ Fail\
**Issues Found**: \_\_\_\_\_\_\_\_\_\_\_\_\_
