# Test Scenario: Knowledge Integration Workflow
**Doc Type**: Knowledge

**Feature**: Integrate Copilot Knowledge Workflow\
**Workflow File**: `.github/workflows/integrate-copilot-knowledge.yml`\
**Issue Template**: `.github/ISSUE_TEMPLATE/new-copilot-knowledge.yml`\
**Date**: 2026-02-05\
**Status**: Active

______________________________________________________________________

## Overview

This test scenario validates the automated knowledge integration workflow that processes knowledge submissions from GitHub issues, validates content, checks for duplicates, generates knowledge files, and creates pull requests.

______________________________________________________________________

## Test Cases

### Test Case 1: Happy Path - First Knowledge Submission

**Objective**: Verify workflow successfully processes a valid knowledge submission

**Preconditions**:

- No existing knowledge articles with similar titles
- All required fields provided in issue

**Steps**:

1. Create GitHub issue using "📚 New Copilot Knowledge" template
1. Fill in all required fields:
   - **Title**: "Repository Pattern for Data Access Layer"
   - **Category**: "🎯 Pattern (Reusable design pattern)"
   - **Description**: "A structured approach to abstract database operations using the repository pattern"
   - **Problem Statement**: Complete problem description (>50 chars)
   - **Solution Details**: Detailed solution with steps
   - **Code Examples**: Python repository pattern example
1. Submit issue
1. Navigate to Actions → Integrate Copilot Knowledge
1. Run workflow manually with issue number
1. Wait for workflow completion

**Expected Results**:

- ✅ Workflow completes successfully (green check)
- ✅ Issue parsing extracts all fields correctly
- ✅ Validation passes (no errors)
- ✅ Duplicate check passes (no duplicates found)
- ✅ Filename generated: `PATTERN_REPOSITORY_DATA_ACCESS_LAYER.md`
- ✅ Knowledge file created in `docs/articles/`
- ✅ INDEX.md updated with entry and statistics
- ✅ Branch created: `knowledge/repository-pattern-for-data-access-layer`
- ✅ PR created with proper title and description
- ✅ Comment added to issue with PR link

______________________________________________________________________

### Test Case 2: Duplicate Detection - Exact Match

**Objective**: Verify workflow detects exact duplicate titles

**Steps**:

1. Create new issue with title: "Repository Pattern for Data Access Layer"
1. Fill in other required fields
1. Submit issue
1. Run workflow with issue number

**Expected Results**:

- ✅ Workflow stops at duplicate check step
- ✅ Duplicate detected with 100% similarity
- ✅ Workflow comments on issue with duplicate warning
- ❌ No PR created
- ❌ No files modified

______________________________________________________________________

### Test Case 3: Duplicate Detection - Fuzzy Match

**Objective**: Verify fuzzy duplicate detection using Levenshtein ratio (≥85%)

**Steps**:

1. Create issue with similar title: "Data Access Layer Repository Pattern"
1. Fill in required fields
1. Run workflow

**Expected Results**:

- ✅ Fuzzy match detects similarity ≥ 85%
- ✅ Workflow stops and comments on issue
- ❌ No PR created

______________________________________________________________________

### Test Case 4: Missing Required Fields

**Objective**: Verify validation catches missing or invalid fields

**Test Variations**:

- Missing title → "Knowledge Title is required"
- Short description (\<50 chars) → "Description must be at least 50 characters"
- Missing problem statement → "Problem Statement is required"
- Missing solution → "Solution Details is required"

**Expected Results**:

- ❌ Workflow fails validation
- ✅ Comment lists all validation errors
- ❌ No files created, no PR

______________________________________________________________________

### Test Case 5: Special Characters in Title

**Objective**: Verify proper sanitization of special characters

**Steps**:

1. Create issue with title: "C# / .NET: Fix NullReferenceException"
1. Run workflow

**Expected Results**:

- ✅ Filename sanitized: `BEST_PRACTICE_C_NET_FIX_NULLREFERENCEEXCEPTION.md`
- ✅ Branch name sanitized: `knowledge/c-net-fix-nullreferenceexception`
- ✅ Original title preserved in file content and INDEX.md

______________________________________________________________________

### Test Case 6: Re-run Workflow After Fixing Errors

**Objective**: Verify workflow handles re-runs gracefully

**Steps**:

1. Submit issue with validation errors
1. Run workflow → fails
1. Edit issue to fix errors
1. Run workflow again

**Expected Results**:

- ✅ Second run validates successfully
- ✅ Existing branch updated with `--force-with-lease`
- ✅ Existing PR updated (not duplicated)
- ✅ Comment added with PR link

______________________________________________________________________

### Test Case 7: All Category Types

**Objective**: Verify all 6 categories work correctly

**Categories to Test**:

- 🎯 Pattern
- 🔧 Workaround
- ✨ Solution
- ⭐ Best Practice
- 🐛 Bug Fix
- 📚 Other

**Expected Results**:

- ✅ Each category properly pluralized in INDEX.md
- ✅ Statistics updated correctly
- ✅ Entry added to correct section

______________________________________________________________________

### Test Case 8: Large Content Handling

**Objective**: Verify workflow handles large submissions

**Steps**:

1. Create issue with very long content (2000+ words)
1. Run workflow

**Expected Results**:

- ✅ All content included without truncation
- ✅ File created successfully
- ✅ PR created with full description

______________________________________________________________________

### Test Case 9: INDEX.md Error Handling

**Objective**: Verify workflow fails gracefully with corrupted INDEX.md

**Test Variations**:

- Missing statistics table → Warning logged
- Missing category section → Error with clear message
- Invalid format → Validation fails

**Expected Results**:

- ✅ Clear error messages
- ✅ No silent failures
- ✅ Issue comment explains problem

______________________________________________________________________

## Success Criteria

All test cases pass with:

- ✅ 100% success rate for happy path
- ✅ Duplicate detection accuracy ≥ 95%
- ✅ Validation catches all missing fields
- ✅ Zero silent failures
- ✅ Clear error messages for failures
- ✅ Graceful re-run handling

______________________________________________________________________

**Last Updated**: 2026-02-05\
**Version**: 1.0
