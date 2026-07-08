# Test Scenario: Add AL App Template Detection
**Doc Type**: Knowledge

**Created**: 2026-01-24\
**Feature**: Add AL App Workflow - Template Repository Detection\
**Related Files**: `.github/workflows/add-al-app.yml`

## Overview

This test scenario validates the improved template repository detection logic in the "Add AL App" workflow, including:

1. Case-insensitive repository name matching
1. Comprehensive logging and diagnostics
1. Correct handling of template vs. production repositories

## What Was Changed

### 1. Case-Insensitive Detection

**Before**: Pattern matching was case-sensitive

```bash
if [[ "$REPO_NAME" == *"New-Project-Template"* ]] || [[ "$REPO_NAME" == *"template"* ]]; then
```

**After**: Pattern matching is case-insensitive

```bash
REPO_NAME_LOWER="${REPO_NAME,,}"
if [[ "$REPO_NAME_LOWER" == *"new-project-template"* ]] || [[ "$REPO_NAME_LOWER" == *"template"* ]]; then
```

### 2. Enhanced Logging

- Shows original and normalized (lowercase) repository names
- Lists all patterns being checked
- Displays individual pattern match results (✅/❌)
- Provides diagnostic information when detection fails
- Clear visual feedback throughout the process

## Test Cases

### Test Case 1: Exact Template Repository Name

**Repository**: `fmoricchatgpt/New-Project-Template`\
**Expected**: Template detected (both patterns match)\
**Logging Should Show**:

- ✅ Pattern 1 matched: Contains 'new-project-template'
- ✅ Pattern 2 matched: Contains 'template'
- Template repository detected message
- Workflow continues

### Test Case 2: All Caps Template Name

**Repository**: `user/NEW-PROJECT-TEMPLATE`\
**Expected**: Template detected (case-insensitive)\
**Logging Should Show**:

- Original: `user/NEW-PROJECT-TEMPLATE`
- Normalized: `user/new-project-template`
- ✅ Pattern 1 matched
- ✅ Pattern 2 matched
- Template detected

### Test Case 3: Generic Template Name

**Repository**: `user/my-template-project`\
**Expected**: Template detected (via "template" pattern)\
**Logging Should Show**:

- ❌ Pattern 1 not matched
- ✅ Pattern 2 matched: Contains 'template'
- Template detected

### Test Case 4: Mixed Case Template

**Repository**: `user/My-Template-Repo`\
**Expected**: Template detected\
**Logging Should Show**:

- Normalized: `user/my-template-repo`
- ✅ Pattern 2 matched
- Template detected

### Test Case 5: Non-Template Repository (Should Fail)

**Repository**: `fmoricchatgpt/test3`\
**Expected**: NOT a template, shows initialization error\
**Logging Should Show**:

- ❌ Pattern 1 not matched
- ❌ Pattern 2 not matched
- "NOT a template repository (no patterns matched)"
- Diagnostic information block
- Initialization instructions

### Test Case 6: Production Project Name

**Repository**: `company/bc-extensions-prod`\
**Expected**: NOT a template, shows initialization error\
**Logging Should Show**:

- Both patterns not matched
- Error message with initialization instructions

## Manual Testing Steps

### Option 1: Test in Template Repository Itself

1. **Go to Actions tab** in `fmoricchatgpt/New-Project-Template`
1. **Select** "Add AL App" workflow
1. **Click** "Run workflow"
1. **Fill in** workflow inputs (any valid values)
1. **Run** the workflow

**Expected Result**:

- ✅ Workflow detects template repository
- ✅ Shows detailed logging with pattern matches
- ✅ Automatically skips initialization check
- ✅ Continues with AL app creation

### Option 2: Test in Non-Template Repository (Simulated)

Since we can't easily test in another repository, we can validate the logic using bash:

```bash
# Create test script
cat > /tmp/test_detection.sh << 'EOF'
#!/bin/bash

test_repo() {
  local REPO_NAME="$1"
  echo "Testing: $REPO_NAME"
  REPO_NAME_LOWER="${REPO_NAME,,}"
  echo "  Normalized: $REPO_NAME_LOWER"
  
  if [[ "$REPO_NAME_LOWER" == *"new-project-template"* ]]; then
    echo "  ✅ Pattern 1 matched"
  else
    echo "  ❌ Pattern 1 not matched"
  fi
  
  if [[ "$REPO_NAME_LOWER" == *"template"* ]]; then
    echo "  ✅ Pattern 2 matched"
  else
    echo "  ❌ Pattern 2 not matched"
  fi
  echo ""
}

test_repo "fmoricchatgpt/New-Project-Template"
test_repo "user/NEW-PROJECT-TEMPLATE"
test_repo "user/my-template"
test_repo "user/test3"
test_repo "company/MyApp"
EOF

chmod +x /tmp/test_detection.sh
/tmp/test_detection.sh
```

## Logging Validation

### Success Case (Template Detected)

Expected log output:

```
📝 Analyzing repository for template detection...
   Repository: fmoricchatgpt/New-Project-Template
   Normalized: fmoricchatgpt/new-project-template (for case-insensitive matching)

🔍 Checking against template patterns:
   Pattern 1: *new-project-template*
   Pattern 2: *template*

   ✅ Pattern 1 matched: Contains 'new-project-template'
   ✅ Pattern 2 matched: Contains 'template'

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ℹ️  TEMPLATE REPOSITORY DETECTED - AUTOMATICALLY SKIPPING INIT CHECK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Running in template repository: fmoricchatgpt/New-Project-Template
✅ Placeholders detected (expected for template)
✅ Automatically skipping initialization check

📊 Detection Details:
   • Matched by: 'new-project-template' pattern
   • Matched by: 'template' pattern

👨‍💻 This is normal for template repository testing!
   Template developers can test workflows without initialization.

📖 See: HOW_TO_ADD_NEW_AL_APP.md → 'For Template Repository Developers Only'

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏭️  Continuing with workflow...
```

### Failure Case (Not a Template)

Expected log output:

```
📝 Analyzing repository for template detection...
   Repository: fmoricchatgpt/test3
   Normalized: fmoricchatgpt/test3 (for case-insensitive matching)

🔍 Checking against template patterns:
   Pattern 1: *new-project-template*
   Pattern 2: *template*

   ❌ Pattern 1 not matched
   ❌ Pattern 2 not matched

🔍 Result: NOT a template repository (no patterns matched)
   This appears to be a production project created from the template.

❌ ERROR: Repository has NOT been initialized!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL: You MUST initialize your repository BEFORE adding AL apps!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 Diagnostic Information:
   Repository: fmoricchatgpt/test3
   Placeholders found: Yes ({{PROJECT_NAME}} detected)
   Template detection: Failed (not a template repository)
   Required action: Initialize repository first

Your repository still contains template placeholders like {{PROJECT_NAME}}.
These must be replaced with your actual project information first.

📖 To initialize your repository:
[... initialization instructions ...]
```

## Edge Cases to Consider

### Edge Case 1: Repository with "template" Substring

**Repository**: `user/my-templated-app`\
**Result**: Will be detected as template (contains "template")\
**Impact**: This is acceptable - if a user names their repo with "template" and hasn't initialized, they likely intended it to be a template

### Edge Case 2: Repository with "TEMPLATE" in Caps

**Repository**: `user/MY-TEMPLATE-APP`\
**Result**: Will be detected as template (case-insensitive)\
**Impact**: ✅ This is the fix! Previously would have failed

### Edge Case 3: Repository Name with Unicode

**Repository**: `user/tëmplate-app`\
**Result**: Will NOT match (bash pattern matching is ASCII-based)\
**Impact**: Acceptable - edge case is very rare

## Success Criteria

✅ **Pattern matching is case-insensitive**

- All variations of "template" and "New-Project-Template" are detected

✅ **Logging is comprehensive**

- Shows original and normalized names
- Lists all patterns
- Shows match results for each pattern
- Provides diagnostic information

✅ **Error messages are clear**

- Users understand why detection failed
- Clear next steps provided
- Diagnostic info helps troubleshooting

✅ **No false positives**

- Non-template repos correctly identified
- Proper error shown with initialization instructions

✅ **No false negatives**

- Template repos correctly identified (regardless of case)
- Workflow continues normally

## Related Documentation

- `.github/workflows/add-al-app.yml` - Main workflow file
- `HOW_TO_ADD_NEW_AL_APP.md` - User documentation
- Original issue: [BUG] Add AL App action

## Notes for Reviewers

1. **Case sensitivity fix** addresses the core issue where template repositories with different casing were not detected
1. **Enhanced logging** makes troubleshooting much easier for both users and maintainers
1. **Pattern visibility** helps users understand why their repository was or wasn't detected as a template
1. **Diagnostic information** provides all relevant context when errors occur

## Testing Checklist

- [x] Case-insensitive matching implemented
- [x] Enhanced logging added
- [x] YAML syntax validated
- [x] Pattern matching logic tested
- [ ] Manual workflow execution in template repository
- [ ] Verify logging output matches expected format
- [ ] Confirm user documentation is accurate
