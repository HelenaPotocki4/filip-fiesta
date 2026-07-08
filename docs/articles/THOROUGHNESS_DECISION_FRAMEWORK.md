# 🚨 CRITICAL: The Thoroughness Decision Framework

**Doc Type**: Knowledge

**Created**: 2026-02-13 (After BC27 shortcut failure)\
**Priority**: TOP CRITICAL - Read BEFORE any work\
**Purpose**: Determine when shortcuts are NEVER acceptable

______________________________________________________________________

## ⚠️ THE PROBLEM THIS SOLVES

**What Happened** (BC27 Error Handling):

- User: "Read ALL 24+ documentation links"
- Agent: Read 8 links, took shortcut, assumed had answer
- Result: BROKE test that was working, made problem WORSE
- User: "This is a very complex app, so shortcut is not an option"

**The Failure Pattern**:

```text
User requests thorough analysis
  → Agent takes shortcut
    → Makes incomplete conclusion
      → Implements wrong fix
        → BREAKS working code
          → Wastes time, loses trust
```

______________________________________________________________________

## 🎯 THE DECISION MATRIX

### When Shortcuts Are ABSOLUTELY FORBIDDEN

**If ANY of these are true, NO SHORTCUTS ALLOWED**:

### 1. ✅ User Explicitly Requests Complete Analysis

```text
User says:                           Meaning:
"Read ALL documentation"       →     READ ALL (not "read until you think you know")
"Complete analysis"            →     COMPLETE (not "good enough")
"Take your time"              →     THOROUGH (not "fast and rough")
"Do it right"                 →     RIGHT (not "close enough")
"No shortcuts"                →     LITERAL (exactly what it says)
```

**Rule**: User's explicit instruction ALWAYS overrides efficiency concerns.

### 2. ✅ Enterprise/Production System

```text
Project Type:                        Shortcut Allowed?
- Personal script/experiment    →    Maybe (low impact)
- Open source hobby project     →    Maybe (can iterate)
- Business-critical system      →    NEVER
- Enterprise production code    →    NEVER
- Multi-user production app     →    NEVER
```

**Rule**: If people's businesses depend on it, NO SHORTCUTS.

### 3. ✅ High Complexity System

```text
Complexity Indicators:               Shortcut Risk:
- Single file, <100 lines      →    Low
- Multi-file, clear structure  →    Medium
- Multi-module architecture    →    HIGH (no shortcuts)
- Enterprise integrations      →    HIGH (no shortcuts)
- Platform interactions        →    HIGH (no shortcuts)
```

**Rule**: Complex systems have hidden dependencies. Shortcuts miss them.

### 4. ✅ Bug Fix (Not New Feature)

```text
Task Type:                           Thoroughness Required:
- New isolated feature         →    Medium
- Refactoring                  →    High
- Bug fix                      →    VERY HIGH (understand root cause)
- Production incident          →    VERY HIGH (no assumptions)
- Security issue               →    EXTREME (read EVERYTHING)
```

**Rule**: Bugs mean something is already wrong. Don't make it worse with shortcuts.

### 5. ✅ Previous Failures on Same Task

```text
Attempt Count:                       Approach Required:
- First attempt               →     Standard thoroughness
- Second attempt (1st failed) →     MORE thorough
- Third attempt (2nd failed)  →     COMPLETE analysis (TM #3 pattern)
```

**Rule**: Repeated failures = insufficient understanding. More thoroughness, not more speed.

### 6. ✅ Changes Affect Multiple Modules

```yaml
Scope:                               Analysis Required:
- Single file, isolated       →     Review that file
- Multiple files, same module →     Review entire module
- Multiple modules            →     COMPLETE system analysis
- Core/shared infrastructure  →     EXTREME thoroughness
```

**Rule**: Wider impact = more thorough analysis required.

### 7. ✅ Breaking Changes Involved

```text
Change Type:                         Risk Level:
- Add new optional feature    →     Low
- Modify existing behavior    →     HIGH (full regression analysis)
- Remove functionality        →     HIGH (dependency analysis)
- Change interfaces/APIs      →     EXTREME (all consumers)
```

**Rule**: Breaking changes require complete understanding of all impacts.

______________________________________________________________________

## 📊 {{PROJECT_NAME}}: Apply the Matrix

### Project Characteristics

| Factor               | {{PROJECT_NAME}}                                  | Shortcut Allowed? |
| -------------------- | ------------------------------------------------- | ----------------- |
| **User Instruction** | "Read ALL 24+ links"                              | ❌ NO (explicit)  |
| **Project Type**     | Enterprise retail system                          | ❌ NO             |
| **Complexity**       | Multi-module (POS, inventory, pricing, discounts) | ❌ NO             |
| **Production**       | Businesses depend on it                           | ❌ NO             |
| **Task Type**        | Bug fix (error collection failing)                | ❌ NO             |
| **Attempt Count**    | Multiple attempts already                         | ❌ NO             |
| **Scope**            | Test framework (affects all validation)           | ❌ NO             |
| **Breaking Risk**    | Could break all 21 tests                          | ❌ NO             |

**TOTAL SCORE**: 8 out of 8 factors say **NO SHORTCUTS ALLOWED**

### Conclusion for {{PROJECT_NAME}}

```text
FOR ALL WORK ON {{PROJECT_NAME}}:
✅ ALWAYS read ALL documentation when requested
✅ ALWAYS verify against Microsoft patterns (BC integration)
✅ ALWAYS check impact on all modules
✅ ALWAYS test before committing
✅ ALWAYS document reasoning

❌ NEVER skip documentation
❌ NEVER assume patterns without verification
❌ NEVER make changes without understanding
❌ NEVER commit untested code
❌ NEVER take shortcuts on bug fixes
```

______________________________________________________________________

## 🎓 How to Apply This Framework

### Before Starting ANY Task

**Step 1: Quick Assessment**

```text
□ Is this {{PROJECT_NAME}}? (If yes → NO SHORTCUTS, stop assessment)
□ Did user say "ALL", "complete", "thorough"? (If yes → NO SHORTCUTS)
□ Is this production code? (If yes → NO SHORTCUTS)
□ Is this a bug fix? (If yes → HIGH thoroughness)
□ Is this complex/multi-module? (If yes → HIGH thoroughness)
```

**Step 2: Explicit Confirmation**
If assessment unclear, ASK USER:

```text
"This task involves [complexity/scope]. Should I:
A) Complete thorough analysis (read all docs, verify all assumptions)
B) Focused analysis (specific area only)

Given [project type], I recommend A."
```

**Step 3: Commit to Approach**

```text
If thoroughness required:
- Read ALL documentation (not "enough")
- Verify ALL assumptions (not "probably")
- Test ALL edge cases (not "main path")
- Document ALL decisions (not "obvious ones")
```

______________________________________________________________________

## 🚨 Red Flags: You're About to Take a Shortcut

**Stop immediately if you think**:

- ❌ "I read enough to get the idea"
- ❌ "I found one example, that's probably the pattern"
- ❌ "This is taking too long, let me try something"
- ❌ "The user wants speed, I'll skip some analysis"
- ❌ "This looks similar to X, so probably works the same"
- ❌ "I'm 80% sure, that's good enough"

**All of these are SHORTCUTS in disguise!**

**Correct thinking**:

- ✅ "User said ALL, so I'll read ALL"
- ✅ "This is complex, so I'll be thorough"
- ✅ "I'll verify this assumption before proceeding"
- ✅ "Better to take time and be right than fast and wrong"
- ✅ "One example isn't enough, let me find confirming evidence"
- ✅ "100% sure or ask user for clarification"

______________________________________________________________________

## 💰 Cost-Benefit Reality Check

### Shortcut "Savings" (Illusion)

```yaml
Read 8 of 24 docs:     Save 20 minutes
Take shortcut:         Save 10 minutes
Total "saved":         30 minutes

Result:
- Broke working test   Cost: 30 minutes (user testing)
- Had to revert        Cost: 10 minutes
- Read remaining docs  Cost: 30 minutes
- Re-implement fix     Cost: 30 minutes
- Lost trust          Cost: Immeasurable

ACTUAL COST: 100+ minutes (3x longer than thorough approach!)
```

### Thorough Approach (Real Efficiency)

```powershell
Read ALL 24 docs:      30 minutes
Complete analysis:     20 minutes
Correct fix:           15 minutes
One-time testing:      10 minutes
Total:                 75 minutes

Result:
- Fix works first time
- Trust maintained
- Documentation complete
- No wasted work

ACTUAL COST: 75 minutes (25 minutes LESS than shortcut path!)
```

**Lesson**: Shortcuts are NOT faster when you count the rework!

______________________________________________________________________

## 📋 Mandatory Checklist (Before ANY Changes)

```text
Before making changes to {{PROJECT_NAME}}:

ANALYSIS COMPLETE?
□ Read ALL documentation user requested
□ Verified ALL assumptions against docs/code
□ Analyzed ALL edge cases
□ Reviewed ALL similar patterns in codebase
□ Understood ALL dependencies

APPROACH VALIDATED?
□ Found multiple confirming examples (not just one)
□ Tested assumptions against actual code behavior
□ Identified potential risks/side effects
□ Documented reasoning for approach

IMPLEMENTATION READY?
□ Know EXACTLY what to change
□ Know EXACTLY why it's correct
□ Know EXACTLY what could break
□ Have verification plan ready

If ANY box unchecked → NOT READY TO IMPLEMENT
```

______________________________________________________________________

## 🎯 Project-Specific Rules

### For {{PROJECT_NAME}} (ALWAYS)

```text
✅ ALWAYS read ALL documentation when requested
✅ ALWAYS verify against Microsoft patterns (BC integration)
✅ ALWAYS check impact on all modules
✅ ALWAYS test before committing
✅ ALWAYS document reasoning

❌ NEVER skip documentation
❌ NEVER assume patterns without verification
❌ NEVER make changes without understanding
❌ NEVER commit untested code
❌ NEVER take shortcuts on bug fixes
```

### For Simple Projects (Conditional)

```yaml
IF project is:
- Personal/experimental
- <500 lines of code
- Single file
- No dependencies
- User says "quick fix is fine"

THEN shortcuts MAY be acceptable:
- Read relevant docs only
- Test main path only
- Document key decisions

BUT:
- Always ask if unsure
- Default to thoroughness
- Never compromise on correctness
```

______________________________________________________________________

## 🔚 The Golden Rule

> **"When in doubt, be thorough. When certain, verify anyway."**

**For {{PROJECT_NAME}} specifically**:

> **"ALL OR NOTHING. No shortcuts. Ever."**
> — User's Mantra, 2026-02-13

______________________________________________________________________

**Created**: 2026-02-13 22:18 UTC\
**Triggered by**: BC27 shortcut failure\
**Prevents**: Future incomplete analysis failures\
**Applies to**: ALL future work on complex systems
