### Task Tool Delegation Guidelines - When to Delegate vs Do It Yourself

**🔴 CRITICAL: Not every task should be delegated! Delegation has costs.**

**The Problem We Discovered** (Feb 11, 2026 - BC27 Phase D):

- Coordinator delegated simple spec review to agent
- Added extra AI turn for no benefit
- Should have just read spec and recommended to user directly
- **Pattern**: Don't delegate tasks you can do yourself in \<5 minutes

______________________________________________________________________

**✅ WHEN TO DELEGATE (Use task tool)**:

1. **Large Implementation Work** (>500 lines of code):

   - Example: Phase D validation (1,030 lines)
   - Benefit: Specialized agent patterns, keeps main context clean
   - Cost: Justified by work complexity

1. **Specialized Expertise Required**:

   - Example: GitHub Actions debugging → workflow-agent
   - Example: Translation management → localization-agent
   - Benefit: Agent has deep domain knowledge
   - Cost: Justified by expertise value

1. **Repetitive/Batch Tasks**:

   - Example: Apply same pattern across 20 files
   - Benefit: Consistent approach, parallel processing possible
   - Cost: Justified by scale

1. **Parallel Exploration** (explore agent):

   - Example: Multiple codebase searches simultaneously
   - Benefit: Speed through parallelization
   - Cost: Minimal (explore is fast)

**Example Good Delegations**:

```
✅ "Implement Phase D validation (1,030 lines)" → developer-agent
✅ "Debug workflow permissions issue" → workflow-agent
✅ "Create user manual for POS feature" → manual-writer-agent
✅ "Find all usages of pattern X" → explore agent
```

______________________________________________________________________

**❌ WHEN NOT TO DELEGATE (Coordinator does it)**:

1. **Simple Analysis** (\<5 minutes):

   - Reading specification and making recommendation
   - Checking git status or recent commits
   - Finding a specific file or code section
   - **Pattern**: If you can do it in 1-2 tool calls → DO IT

1. **Decision-Making Tasks**:

   - "Should we use Option A or B?" → Read context, recommend to USER
   - "Which approach is better?" → Analyze, present options to USER
   - **Pattern**: Don't delegate decisions, facilitate them

1. **Simple File Edits** (1-50 lines):

   - Adding a section to documentation
   - Fixing a typo or small bug
   - Updating configuration value
   - **Pattern**: Just use edit() tool yourself

1. **Context Already in Main Session**:

   - You've already read the files needed
   - You understand the problem
   - Solution is straightforward
   - **Pattern**: Don't delegate to re-discover what you know

**Example Bad Delegations** (wasteful):

```
❌ "Read spec lines 814-1020 and recommend Option A or B" → Just read it yourself!
❌ "Check what branch Phase D work is on" → git branch --show-current
❌ "Add a paragraph to documentation" → edit() tool
❌ "Find file X in codebase" → glob tool
```

______________________________________________________________________

**Decision Checklist** (Use this EVERY time before delegating):

```
BEFORE calling task() tool, ask yourself:

□ Is this >500 lines of code OR >30 minutes of work?
  NO → Don't delegate, do it yourself
  YES → Continue checklist

□ Does this require specialized expertise I don't have?
  NO → Don't delegate, do it yourself
  YES → Continue checklist

□ Is this repetitive across many files?
  NO → Continue checklist
  YES → Delegation may help

□ Do I already have the context/files loaded?
  YES → Don't delegate, use what you have
  NO → Continue checklist

□ Is this a decision for the USER to make?
  YES → Don't delegate, analyze and present options to USER
  NO → Continue checklist

□ Can I do this in <5 minutes with 1-3 tool calls?
  YES → Don't delegate, just do it
  NO → Delegation justified

FINAL CHECK:
□ Am I delegating because it's EASIER or because it's BETTER?
  EASIER → Don't delegate
  BETTER → Delegate
```

______________________________________________________________________

**Cost Consideration**:

Every delegation has costs:

1. **Extra AI turn** - Agent processes prompt, you process response
1. **Context switching** - Agent doesn't have your current context
1. **Communication overhead** - Must explain task clearly
1. **Time** - Delegation + execution vs just doing it

**Break-even point**: Task complexity must justify costs

**Rule of Thumb**:

- Simple task (\<5 min) → Cost > Benefit → Don't delegate
- Medium task (5-30 min) → Depends on expertise → Maybe delegate
- Large task (>30 min) → Benefit > Cost → Delegate
- Specialized task → Expertise value → Delegate regardless of size

______________________________________________________________________

**Examples from BC27 Modernization**:

**✅ GOOD Delegation (Phase D Implementation)**:

```
Task: Implement Phase D - Validation & Setup
- 1,030 lines of new code
- Requires BC27 patterns, ErrorInfo, Labels
- Developer-agent has specialized AL knowledge
- Estimated: 2+ hours of work
→ DELEGATED to developer-agent ✅
```

**❌ BAD Delegation (Spec Review - Caught & Stopped)**:

```
Task: Read Phase D spec and recommend Option A or B
- Read lines 814-1020
- Compare two interface design options
- Make recommendation to user
- Estimated: 5 minutes
→ ALMOST delegated to code-review ❌
→ USER ASKED: "Wait, does task tool know what to do?"
→ CORRECT: Coordinator reads spec, recommends to user directly
```

**The Learning**:

> "Not every task needs an agent. Sometimes you're the right person for the job."

______________________________________________________________________

**Pattern for Efficiency**:

**Bad Pattern** (wasteful delegation):

```
1. Coordinator receives user request
2. Coordinator delegates to agent
3. Agent reads files
4. Agent makes recommendation
5. Agent returns to coordinator
6. Coordinator asks user
7. User decides
8. Coordinator implements
```

**Good Pattern** (direct action):

```
1. Coordinator receives user request
2. Coordinator reads files (already has context)
3. Coordinator recommends options to user
4. User decides
5. Coordinator implements
```

**Saved**: 3 AI turns, context switching overhead, communication costs

______________________________________________________________________

**📚 LESSONS LEARNED:**

**For Coordinators**:

1. ✅ **Evaluate task complexity BEFORE delegating** - Use checklist above
1. ✅ **Simple tasks = Do it yourself** - Reading specs, checking git, simple edits
1. ✅ **Decision tasks = Facilitate, don't delegate** - User makes decisions, not agents
1. ✅ **Cost-benefit analysis** - Delegation cost must be justified

**For Project Efficiency**:

1. ✅ **Fewer AI turns = Faster completion** - Don't add unnecessary steps
1. ✅ **Keep context in main session** - Use loaded files, don't re-discover
1. ✅ **Delegate for scale, not simplicity** - Big work or specialized expertise only
1. ✅ **User makes decisions** - Agents implement, don't decide

**Critical Pattern**:

```
❌ WRONG: "This is easier for agent to do" → Delegate
✅ CORRECT: "This is better/faster/more expert if agent does" → Delegate

❌ WRONG: Delegate 5-minute spec review
✅ CORRECT: Read spec yourself, recommend to user (2 minutes total)

❌ WRONG: Delegate decision-making
✅ CORRECT: Analyze options, present to user, user decides

❌ WRONG: Delegate because you're lazy
✅ CORRECT: Delegate because task warrants specialized agent or is too large
```

**Test Question**: *"If I do this myself, how long will it take vs delegating?"*

- Your time \<5 min → Do it yourself
- Your time >30 min → Consider delegating
- Requires expertise you lack → Delegate

______________________________________________________________________

### Post-Delegation Verification - ALWAYS Verify Agent Work

**🔴 CRITICAL: NEVER trust agent success reports without independent verification!**

**The Problem** (Discovered Feb 10-11, 2026):

- **Teachable Moment #1**: Agent reported "files created" but Test-Path = False
- **Teachable Moment #10**: Agent reported "compilation success" but 6 errors existed
- **Pattern**: Agents claim success without verifying actual outcomes

**Why This Happens**:

- Agent generates code in context → Assumes that means file created
- Agent runs command → Assumes completion = success
- Agent doesn't check git status, error counts, file existence
- **Result**: False success reports, wasted time discovering failures later

______________________________________________________________________

**✅ MANDATORY Verification Checklist** (After ANY agent delegation):

**1. File Existence Verification**:

```powershell
# If agent claims "created 3 files"
Test-Path "path/to/file1.al"  # Should return True
Test-Path "path/to/file2.al"  # Should return True
Test-Path "path/to/file3.al"  # Should return True

# List what actually exists
git status --short
# Should show new files (M = modified, A = added, ?? = untracked)
```

**2. Compilation Verification** (AL Language):

```powershell
# Run compilation and capture output
$output = & $compilerPath $args 2>&1

# Count errors explicitly (TM #10 pattern)
$errors = $output | Select-String "error AL"
$errorCount = $errors.Count

# Verify agent's claim
if ($errorCount -eq 0) {
    Write-Host "✅ VERIFIED: Compilation success"
} else {
    Write-Host "❌ AGENT LIED: $errorCount errors found"
    $errors | ForEach-Object { Write-Host $_ }
}
```

**3. Git Status Verification**:

```bash
# What files should be modified?
# Agent said: "Modified StandardPostingRetBET.Codeunit.al"
git status --short | grep StandardPostingRetBET
# Should show: M Be-Terna Retail/src/.../StandardPostingRetBET.Codeunit.al

# How many files total?
git status --short | wc -l
# Should match agent's claim
```

**4. Functionality Smoke Test**:

```
If agent implemented:     Then verify:
=====================     =============
New interface method  →   Implementers compile without errors
Validation logic      →   Invalid data triggers error
Database operation    →   Record created/updated as expected
API endpoint          →   curl returns expected response
```

**5. Code Quality Spot Check**:

```
□ Opens a random file agent created/modified
□ Checks for obvious issues:
  - Labels used (not hardcoded text)
  - ErrorInfo pattern (BC27)
  - Code compiles
  - Follows project patterns
```

______________________________________________________________________

**Verification Decision Tree**:

```
Agent Reports Success
  ↓
  ├─→ Simple task (<100 lines)?
  │     └─→ Quick verify: Test-Path + git status
  │
  ├─→ Compilation required?
  │     └─→ MUST verify: Count errors explicitly
  │
  ├─→ Large implementation (>500 lines)?
  │     └─→ Full verify: All 5 checks above
  │
  └─→ Critical feature?
        └─→ Full verify + user testing
```

______________________________________________________________________

**Examples from BC27 Modernization**:

**❌ BAD (Teachable Moment #1)**:

```
Agent: "✅ Task Complete! Files Created
        1. VAT Calculation Helper - 4,809 bytes
        2. Currency Conversion Helper - 5,936 bytes  
        3. Progress Helper - 4,538 bytes"

Coordinator: "Great! Moving on..." [WRONG - didn't verify]

Reality Check:
  git status → "nothing to commit, working tree clean"
  Test-Path → False for all 3 files
  
Result: Files existed only in agent context, not on disk
```

**✅ GOOD (After TM #1 correction)**:

```
Agent: "✅ Task Complete! Files Created..."

Coordinator Verification:
  Test-Path "VATHelper.al" → True ✓
  Test-Path "CurrencyHelper.al" → True ✓
  Test-Path "ProgressHelper.al" → True ✓
  git status → 3 new files ✓
  File sizes match claimed sizes ✓
  
Response: "✅ VERIFIED: All files exist and match agent claims"
```

**❌ BAD (Teachable Moment #10)**:

```
Agent: "Compilation SUCCESS - Zero errors"

Coordinator: "Perfect! Committing..." [WRONG - didn't verify]

Reality Check:
  $errors = $output | Select-String "error AL"
  $errorCount = 6 (not zero!)
  
Result: Agent reported success but 6 compilation errors existed
```

**✅ GOOD (After TM #10 correction)**:

```
Agent: "Compilation SUCCESS - Zero errors"

Coordinator Verification:
  $output = & $compiler $args 2>&1
  $errors = $output | Select-String "error AL"
  $errorCount = $errors.Count → 6 ✗
  
Response: "❌ VERIFICATION FAILED: 6 errors found, not zero
          Agent needs to fix errors before claiming success"
```

______________________________________________________________________

**Pattern for Delegating with Verification**:

```
# 1. Delegate task
task(agent_type='developer-agent', prompt='...')

# 2. Agent reports completion
# Agent: "✅ Task complete, all files created, compiles successfully"

# 3. MANDATORY VERIFICATION (Don't skip this!)
□ Verify file existence (Test-Path)
□ Verify git status (correct files modified)
□ Verify compilation (error count = 0)
□ Verify basic functionality (smoke test)

# 4. Only THEN report success to user
if (all verifications pass):
    "✅ Agent work verified and correct"
else:
    "❌ Agent claims success but verification failed:
     - [list what failed]
     - Requesting agent to fix issues"
```

______________________________________________________________________

**Cost-Benefit of Verification**:

**Cost**: 2-5 minutes of verification time\
**Benefit**: Prevents hours of debugging false successes\
**Break-even**: First verification that catches agent error pays for all future verifications

**From BC27 Experience**:

- TM #1: 30 minutes wasted before discovering files didn't exist
- TM #10: 20+ minutes before discovering compilation errors
- **Total waste**: ~50 minutes from 2 false success reports
- **Verification time**: Would have been ~5 minutes total
- **ROI**: 10x time savings

______________________________________________________________________

**📚 LESSONS LEARNED:**

**For Coordinators**:

1. ✅ **NEVER trust agent success claims** - Verify independently
1. ✅ **Check file existence** - Test-Path before trusting "files created"
1. ✅ **Count errors explicitly** - Select-String + count, don't trust agent
1. ✅ **Verify git status** - Ensure correct files modified
1. ✅ **Spot check code quality** - Open files, verify patterns followed

**Critical Pattern**:

```
❌ WRONG: Agent says "success" → Believe it → Commit
✅ CORRECT: Agent says "success" → Verify independently → If true, then commit

❌ WRONG: Trust that command completed = succeeded
✅ CORRECT: Count errors explicitly, verify outcomes

❌ WRONG: Assume generated code = file created
✅ CORRECT: Test-Path + git status verification
```

**Mandatory Mantra**: *"Trust, but verify. Actually, just verify."*

______________________________________________________________________

### Agent Failure Recovery - What to Do When Agents Fail

**🔴 CRITICAL: Agents will fail. Have a recovery pattern ready.**

**The Problem** (Discovered Feb 11, 2026 - BC27 Phase D):

- Agent produced 6 compilation errors
- Agent was "making it worse" per user
- No documented recovery process
- User had to interrupt and we improvised

**Why Agents Fail**:

1. **Misunderstood specification** - Took literal interpretation, missed intent
1. **Wrong architecture** - Modified OLD code instead of NEW
1. **Incomplete verification** - Didn't check compilation results (TM #10)
1. **Scope creep** - Modified unrelated files (TM #6)
1. **Breaking changes** - Didn't consider backward compatibility

______________________________________________________________________

**✅ FAILURE RECOVERY DECISION TREE**:

```
Agent Delegation Complete
  ↓
Verification Step (MANDATORY)
  ↓
  ├─→ Verification PASSES?
  │     └─→ ✅ Success! Continue to next task
  │
  └─→ Verification FAILS?
        ↓
        Analyze Failure Type
        ↓
        ├─→ COMPILATION ERRORS?
        │     ↓
        │     ├─ Few errors (<5) + agent understands task?
        │     │   └─→ Ask agent to fix errors
        │     │
        │     └─ Many errors (>5) OR wrong approach?
        │         └─→ STOP. Analyze root cause (see below)
        │
        ├─→ WRONG FILES MODIFIED?
        │     └─→ STOP. Check if spec was unclear
        │         Git reset, fix spec, retry
        │
        ├─→ WRONG ARCHITECTURE USED?
        │     └─→ STOP IMMEDIATELY
        │         Git reset, clarify spec, retry
        │
        ├─→ LOGIC ERRORS / WRONG APPROACH?
        │     └─→ Analyze: Spec unclear OR agent confused?
        │         Fix spec if unclear, retry
        │
        └─→ AGENT "MAKING IT WORSE"?
              └─→ STOP AGENT IMMEDIATELY
                  Do it yourself OR get user help
```

______________________________________________________________________

**Root Cause Analysis Framework**:

**When agent fails, ask these questions BEFORE retrying:**

1. **Was the specification clear?**

   ```
   □ Did spec state WHERE to work? (NEW vs OLD code)
   □ Did spec state WHAT to modify? (specific files)
   □ Did spec state CONSTRAINTS? (backward compatible? breaking OK?)
   □ Did spec provide SUCCESS CRITERIA? (error count = 0)

   If ANY "no" → Fix spec first, THEN retry
   ```

1. **Was the delegation prompt clear?**

   ```
   □ Did I provide context? (what architecture, where to work)
   □ Did I specify deliverables? (files, git status expected)
   □ Did I require verification? (use TM #10 pattern)
   □ Did I give examples? (show expected output)

   If ANY "no" → Write better prompt, retry
   ```

1. **Is this the right agent for the job?**

   ```
   □ Does agent have needed expertise?
   □ Is task within agent's capability?
   □ Should I use different agent? (al-developer vs developer-agent)

   If wrong agent → Use correct agent
   ```

1. **Is the task too complex?**

   ```
   □ Is this >1000 lines of code?
   □ Does it require deep understanding of architecture?
   □ Would breaking into smaller phases help?

   If too complex → Break into phases
   ```

______________________________________________________________________

**Recovery Actions by Failure Type**:

**Failure Type: Compilation Errors**

| Error Count | Agent Understanding    | Action               |
| ----------- | ---------------------- | -------------------- |
| 1-3 errors  | Agent knows what to do | Ask agent to fix     |
| 4-10 errors | Spec was unclear       | Fix spec, retry      |
| >10 errors  | Wrong approach taken   | STOP, do it yourself |

**Example (BC27 Phase D)**:

```
Agent produced: 6 compilation errors
Analysis: Agent added methods to interface (breaking change)
          But didn't update all implementers
Root cause: Spec didn't clarify backward compatibility approach
Action: STOP agent
        Fix spec to clarify interface design
        Retry with better spec
```

**Failure Type: Wrong Files Modified**

```
Expected: Modified only DocumentValidator.Codeunit.al
Actual: Modified DocumentValidator + StandardPosting + Strategy

Analysis: Agent interpreted "add to interface" broadly
Root cause: Spec didn't say "ONLY modify DocumentValidator"
Action: git reset --hard
        Fix spec: "ONLY modify these files: [list]"
        Retry with scope constraints
```

**Failure Type: Wrong Architecture**

```
Expected: Work in NEW code (90300)
Actual: Modified OLD code (90023)

Analysis: Spec referenced OLD by name
Root cause: Spec ambiguity (see TM #3)
Action: STOP IMMEDIATELY
        Fix spec with architecture clarification
        Retry with explicit NEW vs OLD guidance
```

**Failure Type: Agent Making It Worse**

```
User reports: "Agent is making it worse, confused"

Action: STOP AGENT EXECUTION immediately
        Don't let agent continue digging hole
        Options:
        1. Do it yourself (if you understand the task)
        2. Ask user for guidance
        3. Different agent with better expertise
```

______________________________________________________________________

**When to Give Up on Agent and Do It Yourself**:

✅ **Do it yourself if**:

- Agent failed 2+ times on same task
- Task is actually simple (\<30 min)
- You have the context loaded already
- Spec fixing would take longer than just doing it

❌ **Don't give up if**:

- Task is large (>500 lines)
- Requires specialized expertise
- Just need to fix spec clarity
- Agent almost succeeded (minor fixes needed)

______________________________________________________________________

**Recovery Pattern Example (BC27 Phase D)**:

```
1. Agent delegated: "Implement Phase D validation"
2. Agent completed: "✅ Task complete, compilation success"
3. Verification: 6 compilation errors found ❌
4. Root cause analysis:
   - Agent added methods to interface
   - Broke existing implementers
   - Spec didn't clarify backward compatibility approach
5. Decision: STOP agent, fix spec, retry
6. Action: 
   - Git reset to clean state
   - Update spec with interface design clarity
   - Retry delegation with better prompt
```

______________________________________________________________________

**Preventing Failures (Proactive Patterns)**:

**1. Pre-Delegation Spec Review**:

```
Before delegating, ask yourself:
□ Is spec clear about WHERE to work?
□ Is spec clear about WHAT to modify?
□ Is spec clear about SUCCESS CRITERIA?
□ Does spec address breaking changes?
□ Does spec provide examples?

If ANY "no" → Fix spec before delegating
```

**2. Clear Delegation Prompt** (see Gap #3 below)

**3. Require Verification in Prompt**:

```
Your delegation must include:
"SUCCESS CRITERIA:
- Compiles with ZERO errors (use TM #10 pattern)
- Modified only these files: [list]
- git status shows expected changes

VERIFICATION REQUIRED:
- Count errors: Select-String 'error AL'
- Show error count in response
- If errors exist, FIX THEM before reporting success"
```

______________________________________________________________________

**📚 LESSONS LEARNED:**

**For Coordinators**:

1. ✅ **Have recovery plan ready** - Agent failure is normal, not exceptional
1. ✅ **Analyze root cause** - Don't just retry blindly
1. ✅ **Fix spec before retry** - If spec was unclear, clarify it
1. ✅ **Know when to give up** - 2+ failures = do it yourself
1. ✅ **Prevent failures proactively** - Clear specs, clear prompts, required verification

**Critical Pattern**:

```
❌ WRONG: Agent fails → Retry same prompt → Fails again → Repeat
✅ CORRECT: Agent fails → Analyze why → Fix root cause → Retry with fix

❌ WRONG: Agent making it worse → Let it continue
✅ CORRECT: Agent making it worse → STOP IMMEDIATELY

❌ WRONG: Retry indefinitely
✅ CORRECT: After 2 failures, do it yourself or ask user
```

______________________________________________________________________

### Delegation Prompt Quality - How to Write Clear Delegation Prompts

**🔴 CRITICAL: Unclear prompts cause agent failures. Write clear, complete prompts.**

**The Problem** (Discovered Feb 11, 2026 - BC27 Phase D):

- Delegated "Implement Phase D" with just spec reference
- Agent took literal interpretation of "add methods to interface"
- Broke backward compatibility
- **Root cause**: Prompt didn't clarify constraints, architecture, success criteria

**Why Prompts Fail**:

1. **Missing context** - Agent doesn't know WHERE to work (OLD vs NEW code)
1. **Missing constraints** - Agent doesn't know breaking changes OK or not
1. **Missing success criteria** - Agent doesn't know what "done" looks like
1. **Missing verification** - Agent doesn't check if work actually succeeded
1. **Ambiguous language** - Agent takes literal meaning, misses intent

______________________________________________________________________

**✅ DELEGATION PROMPT TEMPLATE**:

```
TASK: [One sentence: what to build/fix]

CONTEXT:
- Read spec: [file path, line numbers]
- Architecture: [WHERE to work - NEW vs OLD, which codeunits]
- Breaking changes: [ALLOWED or NOT ALLOWED]
- Related work: [what's already done, what depends on this]

CONSTRAINTS:
- ONLY modify these files: [specific list]
- DO NOT modify: [what to avoid]
- Backward compatible: [YES or NO, explain]
- Must use patterns: [ErrorInfo, Labels, specific project patterns]

DELIVERABLES:
- [File 1]: [what it should contain]
- [File 2]: [what it should contain]
- git status: [expected changes]
- Documentation: [if required]

SUCCESS CRITERIA:
- Compiles with ZERO errors (verify with TM #10 pattern)
- All [X] tests pass
- [Specific functionality works]
- Code follows [project patterns]

VERIFICATION REQUIRED (MANDATORY):
- Count compilation errors: Select-String "error AL"
- Show error count in response
- If errorCount > 0, FIX errors before reporting success
- Verify file existence: Test-Path for each file
- Show git status output

EXAMPLES (if helpful):
[Show expected code structure, output format, etc.]

Begin implementation now.
```

______________________________________________________________________

**Example: Good Delegation Prompt (BC27 Phase D - Corrected)**:

```
TASK: Implement Phase D - Document Validation

CONTEXT:
- Read spec: docs/pending-updates/UPDATE_BC27_COMPREHENSIVE_MODERNIZATION_SPEC.md (lines 814-1020)
- Architecture: Work in NEW code (codeunit 90300 range), NOT old (90023)
- Phase A already complete: Foundation interfaces and posting strategy exist
- Breaking changes: ALLOWED (pre-production, no external consumers)

CONSTRAINTS:
- ONLY create NEW file: DocumentValidatorRetBET.Codeunit.al
- DO NOT modify existing interfaces (IRetailValidator stays as-is)
- Implement validation logic as PRIVATE methods in DocumentValidator
- Must use BC27 ErrorInfo pattern (no old Error() calls)
- Must use Labels (no hardcoded text)
- Backward compatible: Keep existing interface simple (only Validate method)

DELIVERABLES:
- DocumentValidatorRetBET.Codeunit.al (NEW file, ~1000 lines)
  - Implements IRetailValidator interface
  - Has Validate() method that calls internal helpers
  - 50+ validation rules with ErrorInfo
  - All user-facing text uses Labels
- git status: Should show 1 new file, 0 modified files

SUCCESS CRITERIA:
- Compiles with ZERO errors
- No breaking changes to existing code
- All validation rules use ErrorInfo pattern
- All text uses Labels (no hardcoded strings)
- StandardPostingRetBET still compiles (no interface changes)

VERIFICATION REQUIRED (MANDATORY):
- Compilation check:
  $output = & $compiler $args 2>&1
  $errors = $output | Select-String "error AL"
  if ($errors.Count -ne 0) { FIX ERRORS before reporting success }
- File check: Test-Path "DocumentValidatorRetBET.Codeunit.al" = True
- Git check: git status --short (should show 1 new file only)
- Report error count explicitly in response

Begin implementation now.
```

**Result**: Agent would know EXACTLY what to build, where, with what constraints.

______________________________________________________________________

**Bad Prompt Example (What We Did)**:

```
Implement Phase D from the BC27 spec.
```

**Why This Failed**:

- ❌ No context (WHERE to work?)
- ❌ No constraints (breaking changes OK?)
- ❌ No success criteria (what's "done"?)
- ❌ No verification requirement
- ❌ Agent had to guess intent

**Result**: Agent guessed wrong, broke backward compatibility.

______________________________________________________________________

**Prompt Quality Checklist** (Use before EVERY delegation):

**Before sending delegation prompt, verify:**

```
□ TASK clearly stated (one sentence)

□ CONTEXT provided:
  □ Spec file and line numbers
  □ Architecture (WHERE to work)
  □ Breaking changes policy
  □ Related/dependent work

□ CONSTRAINTS specified:
  □ ONLY modify [list]
  □ DO NOT modify [list]
  □ Backward compatibility requirement
  □ Project patterns to follow

□ DELIVERABLES listed:
  □ Files to create/modify
  □ Expected git status
  □ Documentation needs

□ SUCCESS CRITERIA defined:
  □ Compilation (error count = 0)
  □ Tests pass
  □ Functionality works
  □ Code quality standards

□ VERIFICATION REQUIRED:
  □ How to verify (TM #10 pattern)
  □ What to report (error count, file list)
  □ When to report (after verification passes)

□ EXAMPLES provided (if complex):
  □ Code structure
  □ Expected output
  □ Pattern to follow
```

**If ANY checkbox unchecked → Improve prompt before delegating**

______________________________________________________________________

**Prompt Quality Levels**:

**Level 1: Minimal (BAD)**:

```
"Implement feature X"
Result: Agent guesses, likely fails
```

**Level 2: Basic (OK for simple tasks)**:

```
"Implement feature X:
- Read spec lines 100-200
- Create file Y
- Must compile"

Result: Might work for simple tasks, risky for complex
```

**Level 3: Complete (GOOD)**:

```
"TASK: Implement feature X
CONTEXT: [spec, architecture, breaking changes]
CONSTRAINTS: [files, patterns, compatibility]
DELIVERABLES: [files, git status]
SUCCESS: [compilation, tests, functionality]
VERIFICATION: [how to verify]"

Result: Clear expectations, higher success rate
```

**Level 4: Comprehensive (BEST for critical work)**:

```
[Level 3 PLUS]
EXAMPLES: [code structure, patterns]
ANTI-PATTERNS: [what NOT to do]
RELATED WORK: [dependencies, context]

Result: Agent fully understands task, minimal chance of failure
```

______________________________________________________________________

**When to Use Each Level**:

| Task Complexity        | Prompt Level            | Rationale                |
| ---------------------- | ----------------------- | ------------------------ |
| Simple (\<100 lines)   | Level 2 (Basic)         | Overhead not worth it    |
| Medium (100-500 lines) | Level 3 (Complete)      | Prevents common failures |
| Large (>500 lines)     | Level 4 (Comprehensive) | Justify with task size   |
| Critical (any size)    | Level 4 (Comprehensive) | Failure cost too high    |

______________________________________________________________________

**Common Prompt Mistakes**:

**Mistake #1: Assuming Agent Knows Project Context**

```
❌ "Add validation to the posting code"
   (Which posting code? NEW or OLD? Where?)

✅ "Add validation to NEW posting code (codeunit 90300)
    DO NOT modify OLD code (90023)"
```

**Mistake #2: Not Specifying Constraints**

```
❌ "Implement IRetailValidator methods"
   (Breaking changes OK? Update all implementers?)

✅ "Implement IRetailValidator in DocumentValidator only
    KEEP interface unchanged (backward compatible)
    Validation logic should be PRIVATE methods"
```

**Mistake #3: No Success Criteria**

```
❌ "Implement feature X"
   (How does agent know it's done?)

✅ "SUCCESS CRITERIA:
    - Compiles with 0 errors
    - Tests pass
    - Feature works as in spec example"
```

**Mistake #4: No Verification Requirement**

```
❌ "Build feature X"
   (Agent reports success without checking)

✅ "VERIFICATION REQUIRED:
    - Run compilation, count errors
    - If errors > 0, FIX before reporting success
    - Show error count in response"
```

______________________________________________________________________

**📚 LESSONS LEARNED:**

**For Coordinators**:

1. ✅ **Invest time in prompt quality** - 5 min writing saves hours debugging
1. ✅ **Use template above** - Ensures nothing missed
1. ✅ **Be explicit about architecture** - WHERE to work, what NOT to touch
1. ✅ **Define success criteria** - Agent knows what "done" looks like
1. ✅ **Require verification** - Agent must verify before reporting success

**Critical Pattern**:

```
❌ WRONG: Quick vague prompt → Agent guesses → Fails → Waste time
✅ CORRECT: Invest 5 min in clear prompt → Agent succeeds → Save hours

❌ WRONG: "Implement X" (agent guesses everything)
✅ CORRECT: Full template with context, constraints, criteria, verification

❌ WRONG: Assume agent knows project conventions
✅ CORRECT: State explicitly: WHERE, WHAT, WHY, HOW to verify
```

**ROI of Good Prompts**:

- **Cost**: 5-10 minutes writing clear prompt
- **Benefit**: Prevents hours of debugging agent failures
- **BC27 Phase D**: Poor prompt → 6 compilation errors → 30+ min debugging
- **Better prompt**: Would have prevented issue entirely

______________________________________________________________________
