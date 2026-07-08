# TM #1: Agent Reported Success But Files Don't Exist

**Date**: Feb 10, 2026

**Problem**: Agent said "✅ 3 files created" but `git status` = clean, no files existed.

**Root Cause**: Agent generated code in response but never called create() tool.

**Solution**: Explicit tool usage requirements + mandatory verification.

**Pattern**:
❌ WRONG: Generate code in chat → Report "files created"
✅ CORRECT: Call create() → Test-Path → git status → Then report success

**DO:**

- Use create()/edit() tools explicitly
- Verify with Test-Path after each file
- Check git status before reporting
- Show proof (file sizes, git output)

**DON'T:**

- Assume code in chat = file on disk
- Report success without verification
- Trust "done" without Test-Path check

**Delegation Template**:
YOUR TASK: Create [N] files
REQUIREMENTS: Use create() tool, verify with Test-Path, check git status
VERIFICATION: Before success, confirm all files exist and git shows them

**Impact**: 30 minutes wasted discovering files didn't exist
