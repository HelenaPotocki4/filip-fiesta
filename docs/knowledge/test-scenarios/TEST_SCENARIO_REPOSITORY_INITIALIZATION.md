# Test Scenario: Repository Initialization Action
**Doc Type**: Knowledge

**Feature**: Automated repository initialization via GitHub Action
**Created**: January 23, 2026
**Status**: Ready for Testing

______________________________________________________________________

## Test Scenario Overview

This document describes how to test the new **🚀 Initialize Repository** GitHub Action that automates placeholder replacement when creating a new project from this template.

______________________________________________________________________

## Prerequisites

- GitHub repository created from this template (or fork/clone)
- Access to Actions tab in the repository
- GitHub account with write permissions

______________________________________________________________________

## Test Case 1: Basic Python Project Initialization

### Objective

Verify that the workflow successfully initializes a Python project with all placeholders replaced.

### Steps

1. **Navigate to Actions**

   - Go to your repository on GitHub
   - Click on "Actions" tab
   - Find "🚀 Initialize Repository" workflow

1. **Run workflow with Python settings**

   - Click "Run workflow" button
   - Fill in the following:
     ```
     Project Name:         TaskMaster
     Project Description:  A task management application for teams
     Author:               John Doe
     Author Email:         john.doe@example.com
     GitHub Username:      johndoe
     Primary Language:     Python
     Tech Stack:           PyQt6, SQLAlchemy, pytest, bcrypt
     Database:             SQLite
     Architecture:         Layered Architecture
     GUI Framework:        PyQt6
     Test Framework:       pytest
     Localization:         Yes
     Version:              0.1.0
     License:              MIT
     ```
   - Click "Run workflow"

1. **Wait for workflow completion**

   - Monitor workflow run (should take 30-60 seconds)
   - Verify it completes successfully (green checkmark)

1. **Review the Pull Request**

   - A new PR should be created: "🚀 Initialize Repository: TaskMaster"
   - Open the PR
   - Review the description/summary

1. **Check the changes**

   - Click "Files changed" tab in PR
   - Spot check several files:
     - `README.md` - Should have "TaskMaster" instead of "{{PROJECT_NAME}}"
     - `.github/copilot-instructions.md` - Should have "TaskMaster", "Python", etc.
     - `setup.py` - Should have "TaskMaster" as PROJECT_NAME
     - `SESSION_LOG.md` - Should be cleaned and ready for user
     - `docs/pending-updates/INDEX.md` - Should be empty/clean

### Expected Results

✅ **Workflow runs successfully** without errors

✅ **Pull Request created** with title "🚀 Initialize Repository: TaskMaster"

✅ **All placeholders replaced**:

- `{{PROJECT_NAME}}` → `TaskMaster`
- `{{PROGRAMMING_LANGUAGE}}` → `Python`
- `{{TECH_STACK}}` → `PyQt6, SQLAlchemy, pytest, bcrypt`
- `{{DATABASE}}` → `SQLite`
- `{{ARCHITECTURE_PATTERN}}` → `Layered Architecture`
- `{{AUTHOR}}` → `John Doe`
- And more...

✅ **Files modified** (~40-60 files with placeholders)

✅ **Backups created** in `.backup/` directory

✅ **Template artifacts cleaned**:

- `SESSION_LOG.md` reset for new project
- `docs/pending-updates/INDEX.md` cleaned
- Template specs removed from pending-updates/

✅ **Summary report** included in PR description with:

- Configuration table
- What was done
- Files affected
- Next steps

✅ **Workflow summary** visible in Actions run with:

- Configuration applied
- Changes made
- Next steps

______________________________________________________________________

## Test Case 2: C# Project with Custom Settings

### Objective

Verify workflow works with different language and custom framework choices.

### Steps

1. **Run workflow with C# settings**

   ```
   Project Name:         InventoryPro
   Project Description:  Inventory management system
   Author:               Jane Smith
   Primary Language:     C#
   Tech Stack:           WPF, Entity Framework, xUnit
   Database:             SQL Server
   Architecture:         Clean Architecture
   GUI Framework:        WPF
   Test Framework:       xUnit
   Localization:         No
   Version:              1.0.0
   License:              Apache-2.0
   ```

1. **Verify workflow completes**

1. **Check C#-specific defaults applied**

   - Open PR
   - Check `.github/copilot-instructions.md`
   - Verify it has:
     - `InventoryPro` as project name
     - `C#` as language
     - `WPF` as GUI framework
     - `Entity Framework` as ORM
     - `xUnit` as test framework
     - Microsoft C# Coding Conventions as style guide

1. **Verify localization marked optional**

   - Search for localization references
   - Should say "OPTIONAL" instead of "CRITICAL"
   - Should say "MAY use" instead of "MUST use"

### Expected Results

✅ **C#-specific defaults applied** correctly

✅ **Localization marked as optional** (since user selected "No")

✅ **All placeholders replaced** with C# values

✅ **No Python-specific references** remain (or marked as examples)

______________________________________________________________________

## Test Case 3: AL Language (Business Central) Project

### Objective

Verify workflow works with AL Language which has different concepts than traditional languages.

### Background

AL Language doesn't have traditional GUI frameworks or ORMs like other languages:

- **GUI**: Built-in Business Central Web Client (not selectable)
- **Data Access**: AL Tables and Table Extensions (not a traditional ORM)
- **Testing**: AL Test Codeunits (built-in framework)
- **Build**: AL Compiler (alc.exe), not npm/pip/maven

### Steps

1. **Run workflow with AL Language settings**

   ```
   Project Name:         SalesExtension
   Description:          Business Central extension for sales management
   Author:               BC Developer
   Primary Language:     BC AL
   Tech Stack:           Business Central Extensions v2.0, BC 27.0
   Database:             SQL Server (Business Central)
   Architecture:         Layered Architecture
   GUI Framework:        (leave empty - auto-fills)
   Test Framework:       (leave empty - auto-fills)
   Localization:         Yes
   Version:              1.0.0.0
   ```

1. **Verify AL-specific defaults applied**

   - GUI Framework → "Business Central Web Client (Built-in)"
   - ORM/Data Access → "N/A (AL Tables & Table Extensions)"
   - Test Framework → "AL Test Codeunits"
   - Build Tool → "AL Compiler (alc.exe)"

1. **Check copilot-instructions.md**

   - Should reference AL-specific concepts
   - Should mention AL Tables, not SQLAlchemy/Entity Framework
   - Should reference BC Web Client, not PyQt6/WPF

### Expected Results

✅ **AL-specific defaults applied** correctly

✅ **No traditional ORM references** (uses "AL Tables" instead)

✅ **No traditional GUI framework** (uses "BC Web Client" instead)

✅ **Version format appropriate** (1.0.0.0 for AL, not 0.1.0)

✅ **All placeholders replaced** with AL-appropriate values

✅ **Copilot instructions** reflect AL Language development patterns

### Notes

- AL Language is unique - doesn't fit traditional web/desktop patterns
- Placeholders that don't apply get sensible AL-specific defaults
- This validates that the workflow handles non-traditional technologies

______________________________________________________________________

## Test Case 4: TypeScript Project

### Objective

Verify workflow works with TypeScript/JavaScript ecosystem.

### Steps

1. **Run workflow with TypeScript settings**

   ```
   Project Name:         ChatApp
   Author:               Bob Developer
   Primary Language:     TypeScript
   Tech Stack:           React, TypeORM, Jest, Express
   Database:             PostgreSQL
   Architecture:         MVC
   GUI Framework:        (leave empty for auto-fill)
   Test Framework:       (leave empty for auto-fill)
   Localization:         Yes
   ```

1. **Verify auto-filled defaults**

   - GUI Framework should auto-fill to "React"
   - Test Framework should auto-fill to "Jest"

1. **Check PR for TypeScript specifics**

### Expected Results

✅ **Auto-fill works** for GUI and test frameworks

✅ **TypeScript-specific values** applied:

- ORM: TypeORM
- Style: Airbnb JavaScript Style Guide

______________________________________________________________________

## Test Case 4: TypeScript Project

### Objective

Verify workflow works with TypeScript/JavaScript ecosystem.

### Steps

1. **Run workflow with TypeScript settings**

   ```
   Project Name:         ChatApp
   Author:               Bob Developer
   Primary Language:     TypeScript
   Tech Stack:           React, TypeORM, Jest, Express
   Database:             PostgreSQL
   Architecture:         MVC
   GUI Framework:        (leave empty for auto-fill)
   Test Framework:       (leave empty for auto-fill)
   Localization:         Yes
   ```

1. **Verify auto-filled defaults**

   - GUI Framework should auto-fill to "React"
   - Test Framework should auto-fill to "Jest"

1. **Check PR for TypeScript specifics**

### Expected Results

✅ **Auto-fill works** for GUI and test frameworks

✅ **TypeScript-specific values** applied:

- ORM: TypeORM/Prisma
- Style: Airbnb JavaScript Style Guide
- Build: npm

______________________________________________________________________

## Test Case 5: Edge Cases

### Objective

Test unusual inputs and edge cases.

### Sub-Test A: Project name with spaces

**Input**: Project Name = "My Cool App"

**Expected**:

- ⚠️ Warning in workflow logs about spaces
- Workflow continues anyway
- Spaces preserved in replacements

### Sub-Test B: Empty optional fields

**Input**: Leave author_email, github_username empty

**Expected**:

- Workflow uses defaults or actor's GitHub username
- No errors

### Sub-Test C: Special characters in description

**Input**: Description = "A tool for data analysis & reporting (v2.0)"

**Expected**:

- Special characters handled correctly
- No YAML/bash escaping issues

______________________________________________________________________

## Test Case 5: Edge Cases

### Objective

Test unusual inputs and edge cases.

### Sub-Test A: Project name with spaces

**Input**: Project Name = "My Cool App"

**Expected**:

- ⚠️ Warning in workflow logs about spaces
- Workflow continues anyway
- Spaces preserved in replacements

### Sub-Test B: Empty optional fields

**Input**: Leave author_email, github_username empty

**Expected**:

- Workflow uses defaults or actor's GitHub username
- No errors

### Sub-Test C: Special characters in description

**Input**: Description = "A tool for data analysis & reporting (v2.0)"

**Expected**:

- Special characters handled correctly
- No YAML/bash escaping issues

### Sub-Test D: Language with minimal placeholders

**Input**: Primary Language = "Rust" (newer addition)

**Expected**:

- Gets appropriate defaults even if less mature
- No errors about missing configurations

______________________________________________________________________

## Test Case 6: Dry Run Verification (Local Testing)

### Objective

Test the underlying Python script in dry-run mode.

### Steps

1. **Create a test config file**

   ```bash
   cat > test_config.yml << EOF
   replacements:
     '{{PROJECT_NAME}}': 'TestProject'
     '{{AUTHOR}}': 'Test User'
     '{{PROGRAMMING_LANGUAGE}}': 'Python'
   EOF
   ```

1. **Run in dry-run mode**

   ```bash
   python .github/scripts/initialize_project.py --config test_config.yml --dry-run
   ```

1. **Verify output**

   - Shows what would be changed
   - No files actually modified
   - Lists files found with placeholders

### Expected Results

✅ **Dry-run completes** without errors

✅ **Shows preview** of changes

✅ **No files modified** (dry-run mode)

✅ **Finds all placeholder files** (~40-60 files)

______________________________________________________________________

## Validation Checklist

After running any test case, verify:

- [ ] Workflow completed successfully (green checkmark)
- [ ] Pull Request created with correct title
- [ ] PR description contains initialization summary
- [ ] At least 40+ files modified in the PR
- [ ] No `{{PLACEHOLDER}}` syntax visible in changed files (all replaced)
- [ ] Backup files created in `.backup/` directory
- [ ] SESSION_LOG.md cleaned and ready for user
- [ ] docs/pending-updates/INDEX.md is empty/clean
- [ ] Copilot instructions customized for language
- [ ] Agent names updated (copilot-agents.yml)
- [ ] No errors in workflow logs
- [ ] Summary displayed in GitHub Actions tab

______________________________________________________________________

## Common Issues & Troubleshooting

### Issue: Workflow fails with "Permission denied"

**Cause**: Insufficient permissions in Actions

**Solution**: Ensure workflow has `contents: write` and `pull-requests: write` permissions

### Issue: Some placeholders not replaced

**Cause**: File extension not included in search

**Solution**: Check `.github/scripts/initialize_project.py` line ~196 for `text_extensions` list

### Issue: PR not created

**Cause**: No changes detected or branch already exists

**Solution**:

- Verify there are placeholders to replace
- Delete any existing `init/repository-*` branches

### Issue: Special characters break workflow

**Cause**: YAML/bash escaping issues

**Solution**: Use quotes around inputs with special characters

______________________________________________________________________

## Success Criteria

The initialization action is considered successful if:

1. ✅ Workflow runs without errors for all supported languages
1. ✅ All placeholders (35+) are correctly replaced
1. ✅ PR is created with comprehensive summary
1. ✅ Backups are created automatically
1. ✅ Template artifacts are cleaned up
1. ✅ Language-specific defaults are applied correctly
1. ✅ Localization setting is respected
1. ✅ Edge cases (spaces, special chars) handled gracefully
1. ✅ Documentation is updated to reference the action
1. ✅ Users can start coding immediately after merge

______________________________________________________________________

## Test Results Log

| Test Case       | Date       | Tester | Result | Notes |
| --------------- | ---------- | ------ | ------ | ----- |
| TC1: Python     | YYYY-MM-DD | Name   | ✅/❌  |       |
| TC2: C#         | YYYY-MM-DD | Name   | ✅/❌  |       |
| TC3: TypeScript | YYYY-MM-DD | Name   | ✅/❌  |       |
| TC4: Edge Cases | YYYY-MM-DD | Name   | ✅/❌  |       |
| TC5: Dry Run    | YYYY-MM-DD | Name   | ✅/❌  |       |

______________________________________________________________________

## Notes for Tester

- Test on a **fork or separate repository**, not the main template repo
- You can run the workflow multiple times (each creates a new PR)
- Delete test PRs after verification
- Report any issues found
- Suggest improvements to the workflow or documentation

______________________________________________________________________

**Last Updated**: January 23, 2026
