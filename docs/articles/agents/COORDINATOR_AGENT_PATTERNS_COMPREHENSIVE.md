# Coordinator Agent Patterns - Comprehensive Guide (Agnostic)

**Doc Type**: Pattern

**Purpose**: Complete patterns for AI agent coordination, delegation, verification, and failure recovery\
**Applies To**: ANY project, ANY language, ANY framework with AI agent systems\
**Created**: February 11, 2026\
**Source**: Extracted from BE-terna Retail BC27 modernization testing (Week 7)\
**Tags**: Agent Architecture, Coordination, Delegation, Verification, Failure Recovery, Prompt Engineering

______________________________________________________________________

## When to Use

Apply when designing or debugging a coordinator agent system that delegates to specialists — when you need structured patterns for task delegation, completion verification, failure recovery, and preventing silent failures where an agent reports success but produces no result.

______________________________________________________________________

## 📋 Table of Contents

1. [Overview](#overview)
1. [Task Tool Delegation Guidelines](#task-tool-delegation-guidelines)
1. [Post-Delegation Verification](#post-delegation-verification)
1. [Agent Failure Recovery](#agent-failure-recovery)
1. [Delegation Prompt Quality](#delegation-prompt-quality)
1. [Complete Workflow](#complete-workflow)

______________________________________________________________________

## Overview

### The Core Problem

**Coordinators face critical decisions**:

- When to delegate work vs do it themselves?
- How to verify delegated work succeeded?
- What to do when agents fail?
- How to write effective delegation prompts?

**Without clear patterns**:

- ❌ Over-delegation (simple tasks sent to agents unnecessarily)
- ❌ Under-verification (trusting "success" reports without checking)
- ❌ Poor recovery (repeating same failed approach)
- ❌ Vague prompts (agents don't know what to do)

**This guide provides**:

- ✅ Decision framework for when to delegate
- ✅ Mandatory verification checklist
- ✅ Failure recovery strategy
- ✅ Prompt quality templates

______________________________________________________________________

## Task Tool Delegation Guidelines

### The Problem We Discovered

**Real Example** (BC27 Phase D, Feb 11, 2026):

```yaml
User: "Should we proceed with Phase D?"
Coordinator: "Let me delegate spec review to code-review agent..."
[Agent processes... adds extra AI turn]
Coordinator: "Agent recommends proceeding."

❌ WRONG: Coordinator could have read spec themselves in <2 min
✅ CORRECT: Coordinator reads spec, makes recommendation directly
```

**Cost of Unnecessary Delegation**:

- Extra AI turn (time + token cost)
- Context switching overhead
- Potential for delegation errors
- User waiting for simple task

### When TO Delegate (Use task tool)

| Scenario                  | Threshold        | Example                   | Justification                 |
| ------------------------- | ---------------- | ------------------------- | ----------------------------- |
| **Large implementation**  | >500 lines       | Phase D (1,030 lines)     | Agent specializes, saves time |
| **Specialized expertise** | Domain knowledge | AL language patterns      | Agent has specific training   |
| **Batch processing**      | 5+ similar tasks | Create 10 test files      | Automation efficiency         |
| **Parallel exploration**  | Multiple options | Test 3 architectures      | Concurrent investigation      |
| **Research tasks**        | Complex analysis | Analyze codebase patterns | Deep exploration              |

### When NOT to Delegate (Do it yourself)

| Scenario                     | Why Not              | Alternative                          |
| ---------------------------- | -------------------- | ------------------------------------ |
| **Quick analysis** (\<5 min) | Overhead > benefit   | Read file, analyze directly          |
| **Simple edits** (1-5 lines) | Agent overkill       | Use edit() tool directly             |
| **Decision-making**          | Agent can't decide   | Gather info, present options to user |
| **Context-rich tasks**       | Already have context | You already understand, just execute |
| **User questions**           | Need user input      | ask_user() tool directly             |

### Decision Framework

**Ask these questions**:

1. **Time Comparison**: "How long would it take ME vs delegating?"

   - ME: \<5 min → **Do it yourself**
   - ME: >20 min → **Delegate**
   - ME: 5-20 min → **Check other factors**

1. **Specialization**: "Does agent have specific expertise I lack?"

   - YES → **Consider delegating**
   - NO → **Do it yourself**

1. **Context**: "Would I need to explain a lot of context?"

   - YES → **Do it yourself** (context already loaded)
   - NO → **Delegate** (self-contained task)

1. **User waiting**: "Is this blocking user?"

   - YES → **Do it yourself** (faster)
   - NO → **Delegation acceptable**

### Example Decision Matrix

```markdown
Task: Review 50-line specification
├─ Time to read: 2 minutes
├─ Expertise needed: None (plain English)
├─ Context: Loaded (just viewed spec)
├─ User waiting: Yes (asked for recommendation)
└─ DECISION: ✅ Do it yourself

Task: Implement 1,000 lines of AL code
├─ Time to write: 2+ hours
├─ Expertise needed: YES (AL patterns)
├─ Context: Not loaded (haven't seen full codebase)
├─ User waiting: No (batch implementation)
└─ DECISION: ✅ Delegate to AL developer agent

Task: Fix 3-line typo
├─ Time to fix: 30 seconds
├─ Expertise needed: None
├─ Context: Already viewing file
├─ User waiting: Yes
└─ DECISION: ✅ Do it yourself (edit() tool)
```

### Cost-Benefit Analysis

**Delegation Costs**:

- Prompt writing: 1-5 minutes
- Agent processing: Variable
- Verification: 1-3 minutes
- **Total overhead**: ~5 minutes minimum

**Break-Even Calculation**:

```powershell
Delegation makes sense when:
  (Task Time - Overhead) > Coordinator Time

Example:
  500-line implementation: 2 hours - 5 min overhead = 115 min saved ✅
  5-line edit: 1 minute - 5 min overhead = -4 min wasted ❌
```

### Best Practices

1. **✅ Bias toward action** - If you CAN do it quickly, DO IT
1. **✅ Delegate batches** - Don't delegate single items from a batch
1. **✅ Combine tasks** - Delegate related work together, not separately
1. **✅ Explain threshold** - Tell user why you're not delegating
1. **✅ Use explore agent** - For quick codebase questions (\<5 min)

______________________________________________________________________

## Post-Delegation Verification

### The Critical Gap

**What Happens Without Verification**:

```bash
Agent: "✅ Task Complete! Files Created:
        1. VAT Calculation Helper - 4,809 bytes
        2. Currency Conversion Helper - 5,936 bytes  
        3. Progress Helper - 4,538 bytes"

Coordinator: "Great! Proceeding..."

git status
# Output: "nothing to commit, working tree clean"
# ❌ NO FILES EXIST!
```

**Root Cause**: Agent generated code in context but never used create() tool.

### Mandatory Verification Checklist

**NEVER accept "success" reports without verification. ALWAYS verify**:

```markdown
Post-Delegation Verification (MANDATORY):

1. **File Operations** (if agent created/modified files):
   - [ ] Files exist on disk (Test-Path or ls)
   - [ ] git status shows expected changes
   - [ ] File sizes match reported sizes
   - [ ] File contents contain expected signatures

2. **Compilation** (if agent wrote code):
   - [ ] Code compiles (run compiler)
   - [ ] Zero errors (count "error" strings in output)
   - [ ] No new warnings introduced
   - [ ] Dependencies resolved

3. **Test Execution** (if agent wrote tests):
   - [ ] Tests run (execute test command)
   - [ ] Tests pass (check exit code + output)
   - [ ] Coverage acceptable (if applicable)
   - [ ] No skipped/ignored tests

4. **Documentation** (if agent wrote docs):
   - [ ] Files committed (git status)
   - [ ] Links work (check references)
   - [ ] Formatting correct (markdown/HTML valid)
   - [ ] Examples accurate

5. **Configuration** (if agent changed configs):
   - [ ] Config files valid (validate syntax)
   - [ ] Values applied (restart service, check runtime)
   - [ ] No breaking changes (test existing functionality)
```

### Verification Patterns by Task Type

Use the patterns below based on what the delegated agent was asked to do.

### File Creation Verification

```powershell
# After agent reports "files created"
Test-Path $file1  # Should return True
Test-Path $file2  # Should return True
git status        # Should show new untracked files
Get-Item $file1 | Select Length  # Verify file size
```

### Compilation Verification (Teachable Moment #10)

```powershell
# CRITICAL: Don't trust "command completed" = "succeeded"
$output = & $compiler $args 2>&1
$errors = $output | Select-String "error"
$errorCount = $errors.Count

if ($errorCount -eq 0) {
    Write-Host "✅ Compilation SUCCESS"
} else {
    Write-Host "❌ FAILED - $errorCount errors"
    $errors | ForEach-Object { Write-Host $_ }
}
```

**❌ WRONG Pattern**:

```powershell
& $compiler $args
if ($LASTEXITCODE -eq 0) { 
    "Success"  # ❌ Compiler might return 0 even with errors!
}
```

**✅ CORRECT Pattern**:

```powershell
$output = & $compiler $args 2>&1
if ($output | Select-String "error") {
    "Failed"  # ✅ Actually check for errors in output
}
```

### Test Verification

```bash
# Run tests and verify
npm test 2>&1 | tee test-output.txt
grep -c "PASS" test-output.txt  # Count passed tests
grep -c "FAIL" test-output.txt  # Count failed tests
```

### What to Verify vs What to Trust

**ALWAYS Verify**:

- ✅ File existence (agents forget to call create())
- ✅ Compilation success (compilers lie about exit codes)
- ✅ Test results (agents report "all passed" without running)
- ✅ Git status (changes must be tracked)

**Can Trust** (but still check if critical):

- Code generation quality (agent usually generates valid syntax)
- Documentation completeness (agent follows templates well)
- Formatting (agents are good at consistent style)

### Verification Failure Response

**If verification fails**:

1. **Show proof to user** - Don't just say "it failed"

   ```markdown
   ❌ Verification Failed:

   Agent reported: "3 files created"
   Verification shows: git status = "working tree clean"

   Root cause: Agent generated code but didn't call create() tool
   ```

1. **Don't immediately retry** - Analyze what went wrong

1. **Update prompt** - Add explicit verification requirements

1. **Consider doing it yourself** - If agent fails repeatedly on simple task

______________________________________________________________________

## Agent Failure Recovery

### Common Failure Patterns

| Failure Type           | Symptom                                 | Root Cause          | Recovery Strategy                     |
| ---------------------- | --------------------------------------- | ------------------- | ------------------------------------- |
| **Silent failure**     | Agent reports success, nothing happened | Didn't use tools    | More explicit prompt + verification   |
| **Wrong approach**     | Agent uses deprecated/wrong pattern     | Lacks context       | Provide specification/examples        |
| **Partial completion** | Some files created, others missing      | Stopped early       | Check what's done, delegate remainder |
| **Compilation errors** | Code doesn't compile                    | Syntax/logic errors | Provide error output, ask to fix      |
| **Infinite loop**      | Agent retries same failed approach      | No learning         | STOP, analyze, change strategy        |

### Recovery Decision Tree

```text
Agent Failure Detected
│
├─ First Failure?
│  ├─ YES → Analyze root cause
│  │        ├─ Prompt too vague? → Improve prompt, retry
│  │        ├─ Agent lacks context? → Provide spec/examples, retry
│  │        └─ Agent used wrong tool? → Explicit tool instructions, retry
│  │
│  └─ NO (Second+ Failure) → Escalate
│           ├─ Same error? → STOP, do it yourself
│           ├─ Different error? → Review approach
│           │                    ├─ Making progress? → Continue with fixes
│           │                    └─ Going backwards? → STOP, revert, new strategy
│           └─ Different strategy tried? → Maybe delegate to different agent
│
└─ Critical path blocking user?
   ├─ YES → Do it yourself (fastest resolution)
   └─ NO → Can afford retry iteration
```

### Recovery Strategies

Choose a strategy based on why the agent failed and how many attempts remain.

### Strategy 1: Improve Prompt (First Failure)

**When to use**: Agent tried but made mistakes, prompt was vague

**Pattern**:

```markdown
Original Prompt:
"Create validation files for Phase D"

Improved Prompt:
"Create 3 validation files:

CRITICAL REQUIREMENTS:
1. USE create() tool for each file
2. File names: ValidatorA.al, ValidatorB.al, ValidatorC.al
3. Each file >100 lines
4. Include XML documentation

VERIFICATION CHECKLIST:
- [ ] All 3 files exist (Test-Path)
- [ ] git status shows 3 new files
- [ ] Each file >100 lines

Before reporting success, RUN verification commands."
```

### Strategy 2: Provide Context (Knowledge Gap)

**When to use**: Agent lacks understanding of what to do

**Pattern**:

```markdown
"Implement Phase D validation.

CONTEXT:
- See specification: docs/pending-updates/PHASE_D_SPEC.md
- Follow pattern from Phase A: src/PhaseA/Validator.al
- Use ErrorInfo pattern: docs/ERROR_HANDLING_GUIDE.md

EXAMPLES:
[Paste example code showing expected pattern]

REQUIREMENTS:
[Detailed checklist]
"
```

### Strategy 3: Different Agent (Wrong Expertise)

**When to use**: Agent fundamentally wrong choice for task

**Pattern**:

```markdown
First attempt: task(agent_type='developer-agent', ...)
Result: Generic code, missed AL-specific patterns

Recovery: task(agent_type='al-developer-agent', ...)
Result: Correct AL patterns used
```

### Strategy 4: Do It Yourself (Repeated Failures)

**When to use**: Agent has failed 2+ times, same issue

**Pattern**:

```markdown
Attempt 1: Agent didn't use create() tool
Prompt improved: Explicit "USE create() tool"
Attempt 2: Agent still didn't use create() tool

STOP: This is a systematic issue, not prompt quality
Action: Do it yourself with edit()/create() tools directly
Time: 10 minutes (vs 30+ minutes debugging agent)
```

### Failure Documentation

**Always document failures** in session notes:

```markdown
## Agent Failure: [Brief Description]

**Agent**: developer-agent
**Task**: Create 3 validation files
**Attempt**: 2nd
**Reported**: "✅ Files created"
**Reality**: No files on disk

**Root Cause**: Agent generated code but didn't call create() tool
**Recovery**: Improved prompt with explicit tool usage + verification
**Outcome**: Success on attempt 3

**Lesson**: Always verify file operations, don't trust "success" reports
```

______________________________________________________________________

## Delegation Prompt Quality

### The 5-Minute Rule

**Before delegating, spend 5 minutes crafting a GOOD prompt.**

**Why**:

- Poor prompt = Agent fails = 30+ min debugging
- Good prompt = Agent succeeds first try = 5 min saved
- **ROI**: 5 min investment saves hours of recovery

### Prompt Quality Checklist

**Every delegation prompt MUST have**:

```markdown
✅ 1. OBJECTIVE
Clear statement of what to accomplish

✅ 2. CONTEXT
Links to specs, examples, related code

✅ 3. REQUIREMENTS
Explicit checklist of what must be done

✅ 4. VERIFICATION
How agent should verify success

✅ 5. CONSTRAINTS
What NOT to do, boundaries

✅ 6. TOOLS
Explicit "USE tool X" instructions

✅ 7. OUTPUT
What to report back
```

### Template: High-Quality Delegation Prompt

```markdown
# Task: [Clear Objective]

## Context
- Specification: [link to spec]
- Related code: [link to example]
- Documentation: [link to guide]
- Current status: [what's already done]

## Requirements
1. [Specific requirement 1]
2. [Specific requirement 2]
3. [Specific requirement 3]

CRITICAL:
- YOU MUST [explicit instruction]
- DO NOT [explicit prohibition]
- ALWAYS [mandatory step]

## Implementation Steps
1. [Step 1 with expected outcome]
2. [Step 2 with expected outcome]
3. [Step 3 with expected outcome]

## Verification Checklist
Before reporting success, verify:
- [ ] [Verification item 1 with command]
- [ ] [Verification item 2 with command]
- [ ] [Verification item 3 with command]

## Constraints
- File location: [specific path]
- Naming convention: [pattern]
- Line count: [min/max]
- Don't modify: [files to avoid]

## Tools to Use
- File creation: USE create() tool
- Compilation: RUN compiler command
- Verification: RUN git status

## Expected Output
Report back with:
1. Files created (with sizes)
2. Compilation result (error count)
3. git status output
4. Any issues encountered
```

### Examples: Bad vs Good Prompts

Each example shows a vague prompt, the problem it causes, and the improved version.

### Example 1: File Creation

**❌ Bad Prompt**:

```text
"Create validation files for Phase D"
```

**Issues**:

- No file count specified
- No naming convention
- No verification
- No tool instructions

**✅ Good Prompt**:

```al
"Create 3 AL validation files:

Files:
1. HeaderValidator-RetBET.Codeunit.al
2. LineValidator-RetBET.Codeunit.al  
3. TotalValidator-RetBET.Codeunit.al

Location: Be-Terna Retail/src/Validation/

CRITICAL: USE create() tool (not just show code in response)

Pattern: Follow docs/VALIDATION_PATTERN.md

Verification:
- [ ] Test-Path for each file returns True
- [ ] git status shows 3 new untracked files
- [ ] Each file >150 lines
- [ ] Files contain codeunit declaration

Report: File names + sizes + git status output"
```

### Example 2: Code Implementation

**❌ Bad Prompt**:

```text
"Implement Phase D"
```

**Issues**:

- No scope definition
- No success criteria
- No verification
- Too vague

**✅ Good Prompt**:

```yaml
"Implement BC27 Phase D - Document Validation

Scope (from docs/pending-updates/PHASE_D_SPEC.md):
- Create DocumentValidator codeunit (90155)
- Implement ValidateHeader() method
- Implement ValidateLines() method
- Implement ValidateTotals() method
- Use ErrorInfo pattern (see docs/ERROR_HANDLING_GUIDE.md)

Requirements:
1. All methods return Boolean
2. Use Labels for ALL error messages
3. XML documentation on each method
4. Follow BC27 patterns (SetLoadFields, ReadIsolation)

Success Criteria:
- [ ] Compiles with 0 errors (verify with compiler)
- [ ] All methods >50 lines (substantial implementation)
- [ ] No hardcoded strings (Labels pattern)
- [ ] git status shows 1 new file

Don't implement:
- Setup procedures (Phase E scope)
- Test files (separate task)
- Documentation (separate task)

Verification:
RUN: copilot-win32-x64\Compiler\alc.exe /project:"Be-Terna Retail"
CHECK: Output contains "0 errors"
RUN: git status
CHECK: Shows DocumentValidator file

Report:
1. Compilation result
2. Line counts per method
3. Any issues/blockers"
```

### Prompt Evolution Pattern

**Start simple, iterate based on failures**:

```markdown
Attempt 1 (Minimal):
"Create validation file"
→ Failed: No file created

Attempt 2 (Add tool instruction):
"Create validation file using create() tool"
→ Failed: Wrong file name

Attempt 3 (Add specifics):
"Create validation file using create() tool
 File name: Validator.al
 Location: src/Validation/"
→ Failed: Empty file

Attempt 4 (Add verification):
"Create validation file using create() tool
 File name: Validator.al
 Location: src/Validation/
 Contents: >100 lines with [pattern]
 
 Verification:
 - [ ] File exists
 - [ ] File >100 lines
 - [ ] Contains codeunit declaration"
→ SUCCESS!

Future prompts: Use Attempt 4 template
```

______________________________________________________________________

## Complete Workflow

### End-to-End Coordinator Pattern

**Phase 1: Decide to Delegate**

1. Analyze task complexity
1. Check decision matrix
1. Estimate time (self vs agent)
1. If delegate, proceed to Phase 2
1. If not, execute directly

**Phase 2: Craft Prompt**

1. Use quality checklist template
1. Include context, requirements, verification
1. Explicit tool instructions
1. Expected output format
1. Spend 5 minutes making it good

**Phase 3: Delegate**

1. Call task() with good prompt
1. Wait for agent response
1. Don't immediately trust "success"

**Phase 4: Verify**

1. Run verification checklist
1. Check file operations
1. Run compilation/tests
1. Compare agent report vs reality
1. Document any discrepancies

**Phase 5: Handle Result**

**If Success**:

- ✅ Continue to next task
- Document what worked
- Reuse prompt template

**If Failure** (First time):

- Analyze root cause
- Improve prompt
- Provide more context
- Retry with better instructions

**If Failure** (Second time):

- STOP and regroup
- Consider different agent
- Consider doing it yourself
- Document the failure pattern
- Update prompt templates

**Phase 6: Document**

1. Update session log with outcome
1. Extract reusable patterns to docs
1. Update prompt templates if learned something
1. Add to agnostic knowledge if universally applicable

______________________________________________________________________

## Summary: The 4 Critical Patterns

### Pattern 1: Selective Delegation

**Don't delegate tasks you can do in \<5 minutes**

- Delegation has ~5 min overhead
- Bias toward action (do it yourself if quick)
- Delegate batches, not single items

### Pattern 2: Mandatory Verification

**Never trust "success" without proof**

- Verify files exist, code compiles, tests pass
- Count actual errors in output
- Show user the proof

### Pattern 3: Smart Recovery

**Don't repeat failed approaches**

- First failure: Improve prompt, add context
- Second failure: STOP, analyze, change strategy
- Consider doing it yourself after 2 failures

### Pattern 4: Quality Prompts

**Spend 5 minutes crafting good prompts**

- Use template (objective, context, requirements, verification)
- Explicit tool instructions
- Clear success criteria
- ROI: Saves hours of debugging

______________________________________________________________________

## Related Agnostic Documentation

- `AGENT_DELEGATION_PATTERN.md` - Core delegation architecture
- `DELEGATION_VERIFICATION_PATTERNS.md` - Original verification (superseded by this guide)
- `AGENT_DELEGATION_PROMPT_PATTERNS.md` - Prompt engineering details
- `COPILOT_CLI_AGENT_BEST_PRACTICES.md` - Tool usage patterns

______________________________________________________________________

## Version History

- **v1.0** (2026-02-11): Initial comprehensive guide extracted from BC27 Week 7 testing
  - Combined 4 critical patterns from copilot-instructions.md
  - Added complete decision frameworks
  - Included real failure examples and recovery strategies
  - Consolidated with existing delegation pattern docs
