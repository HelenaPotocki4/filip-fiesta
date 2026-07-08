# Test Scenario Template
**Doc Type**: Knowledge

Use this template to create test scenarios after implementing changes.

## Test Scenario: [Feature/Fix Name]

**Date Created**: YYYY-MM-DD\
**Created By**: AI Assistant / Developer Name\
**Related Issue/Spec**: Link to issue or spec file

______________________________________________________________________

## What Was Changed

Brief description of the implementation:

- What files were modified
- What functionality was added/changed
- What bug was fixed

______________________________________________________________________

## Test Steps

### Step 1: [Action Name]

**Action**: What to do\
**Expected**: What should happen\
**Verify**: Where to check (UI, logs, database)

**Example**:

```
Action: Login as admin user
Expected: Login screen should accept credentials and show main window
Verify: Check logs/application.log for "User logged in: admin" message
```

### Step 2: [Action Name]

**Action**: What to do\
**Expected**: What should happen\
**Verify**: Where to check

### Step 3: [Action Name]

**Action**: What to do\
**Expected**: What should happen\
**Verify**: Where to check

______________________________________________________________________

## Log Analysis Points

### Key Log Files to Check:

- `logs/application.log` - Main application log
- `logs/errors.log` - Error-specific log
- `logs/debug.log` - Debug information

### What to Look For:

- ✅ **Success indicators**: Specific log messages indicating success
- ❌ **Error indicators**: Error messages or exceptions
- ⚠️ **Warning indicators**: Warnings that might indicate issues

### Specific Log Patterns:

```
Expected success pattern: "Feature X completed successfully"
Error pattern to watch: "ERROR - Failed to..."
Warning pattern: "WARNING - Unexpected behavior..."
```

______________________________________________________________________

## Test Commands

### Run Application:

```bash
# Set up environment
export PYTHONPATH="$PWD"

# Run application
python src/main.py
```

### View Logs:

```bash
# View recent logs
tail -n 30 logs/application.log

# View errors only
grep "ERROR" logs/errors.log

# Follow live logs
tail -f logs/application.log
```

### Run Tests:

```bash
# Run all tests
pytest tests/ -v

# Run specific test
python tests/test_specific.py
```

______________________________________________________________________

## Success Criteria

- [ ] All test steps completed without errors
- [ ] Expected log entries found
- [ ] No unexpected errors in error log
- [ ] UI behaves as expected
- [ ] Database state is correct (if applicable)

______________________________________________________________________

## If Issues Found

### User Reports Issue:

1. User describes what happened
1. User provides screenshot/description
1. User shares relevant log excerpts

### AI Assistant Actions:

1. **Analyze logs** provided by user
1. **Identify root cause** from log patterns
1. **Fix the issue**
1. **Create new test scenario**
1. **Repeat test cycle**

### Log Analysis Process:

```bash
# Get last 50 lines with error context
tail -n 50 logs/application.log | grep "ERROR\|WARNING\|exception"
```

______________________________________________________________________

## Test Results

**Status**: ⏸️ Awaiting User Testing

### User Testing Results:

- **Tested By**: [User Name]
- **Test Date**: YYYY-MM-DD
- **Result**: ✅ PASS / ❌ FAIL / ⚠️ NEEDS WORK
- **Comments**:

### Issues Found:

- None / List issues

### Log Excerpts:

```
[Paste relevant log entries here if issues found]
```

______________________________________________________________________

## After User Confirms "OK"

Once user says: **"ok"**, **"looks good"**, **"approved"**, or **"works"**

**then proceed to:**

1. ✅ Update code documentation (docstrings, comments)
1. ✅ Update user-facing documentation
1. ✅ Update technical documentation
1. ✅ Update specification status
1. ✅ Archive completed specs
1. ✅ Update project log

**DO NOT update documentation before user confirmation!**

______________________________________________________________________

## Notes

Additional notes, observations, or context:
