# Copilot CLI Agent Best Practices

**Doc Type**: Knowledge

**Created**: February 10, 2026\
**Source**: BE-terna Retail BC27 Posting Refactoring (Phase 1 & 2)\
**Applies To**: GitHub Copilot CLI agents, AI assistants working with file systems\
**Battle-Tested**: 6+ hours of real implementation (33 variable migrations, 3 helper codeunits created)

______________________________________________________________________

## 📋 Table of Contents

1. [Executive Summary](#executive-summary)
1. [Core Principle: Write to Files Immediately](#core-principle-write-to-files-immediately)
1. [Tool Usage Patterns](#tool-usage-patterns)
1. [File Creation Strategies](#file-creation-strategies)
1. [Project Boundaries](#project-boundaries)
1. [Delegation Rules](#delegation-rules)
1. [Pre-Response Verification](#pre-response-verification)
1. [Common Anti-Patterns](#common-anti-patterns)
1. [Teachable Moments](#teachable-moments)

______________________________________________________________________

## Executive Summary

**The Golden Rule**: Code exists only when it's written to disk. Conversation context is ephemeral.

**Key Insight**: AI agents often generate perfect code in responses but forget to actually create files. This wastes user time and creates confusion.

**Success Pattern**:

```text
Generate Code → Use create()/edit() Tool → Verify File Exists → Report Success
```

**Failure Pattern** (Common):

```text
Generate Code → Show in Response → Report "Complete" → File Doesn't Exist
```

______________________________________________________________________

## Core Principle: Write to Files Immediately

### ❌ WRONG - Code Only in Context

````markdown
**Agent Response:**
"Here's the VATCalculationHelper codeunit:

```al
codeunit 90050 "VAT Calculation Helper-RetBET"
{
    // ... 200 lines of perfect code ...
}
````

Should I create this file?"

````

**Problems:**
- ❌ Code exists only in conversation
- ❌ User can't test it
- ❌ Session ends = code lost
- ❌ Wastes time re-implementing
- ❌ Creates false sense of progress

### ✅ CORRECT - Write Immediately

```markdown
**Agent Actions:**
1. create(path="path/to/VATCalculationHelper.al", file_text="[code]")
2. Verify: Test-Path → True
3. Report: "Created VATCalculationHelper.al (4,809 bytes)"
````

**Benefits:**

- ✅ Code persists on disk
- ✅ User can test immediately
- ✅ Progress is real
- ✅ No re-work needed

### When to Write

**ALWAYS write immediately for:**

- New codeunits, classes, modules
- Helper files, utilities
- Configuration changes
- Test files
- Documentation updates

**Only show snippets in response for:**

- Explaining what was changed (show diff)
- Highlighting key sections
- Educational purposes

______________________________________________________________________

## Tool Usage Patterns

### create() vs edit() Decision Matrix

| Scenario                        | Tool                           | Why                         |
| ------------------------------- | ------------------------------ | --------------------------- |
| **File doesn't exist**          | `create()`                     | First time creating file    |
| **File exists, adding content** | `edit()`                       | Append or modify existing   |
| **Large file (>300 lines)**     | `create()` + multiple `edit()` | Break into chunks           |
| **Replacing exact text**        | `edit()`                       | Surgical changes            |
| **Multiple separate changes**   | Multiple `edit()` calls        | Batch edits in one response |

### Chunked File Creation Pattern

**Problem**: Large files (>300 lines) can hang or fail in single `create()` operation.

**Solution**: Create in chunks with incremental `edit()` calls.

### Size Thresholds

- **Small (\<300 lines)**: Single `create()` or 1-2 chunks
- **Medium (301-800 lines)**: 3-5 chunks
- **Large (>800 lines)**: 5-10+ chunks
- **Target per chunk**: ~200-300 lines (never approach 500+ line risk threshold)

### Pattern Example

```python
# Step 1: Create file with header + first section
create(path="MyHelper.al",
       file_text="""
       codeunit 90050 "My Helper"
       {
           // Header + Interface (lines 1-200)
       }
       """)

# Step 2: Append next section
edit(path="MyHelper.al",
     old_str="[last line of previous section]",
     new_str="[last line]\n\n// State Management Methods (lines 201-400)")

# Step 3: Append final section
edit(path="MyHelper.al",
     old_str="[last line]",
     new_str="[last line]\n\n// Helper Accessors (lines 401-600)")
```

### Best Practices for Chunking

- ✅ **Announce plan**: "Creating in 5 chunks: Header, Interface, State, Helpers, Tests"
- ✅ **Show progress**: "Adding chunk 2/5: State Management..."
- ✅ **Verify each chunk**: Check file was updated
- ✅ **Group logically**: Related sections together
- ❌ **Don't ask permission**: Just create incrementally
- ❌ **Don't show full code**: Show summary, not entire file

### Verification After Tool Use

**Always verify file operations succeeded:**

```powershell
# After create() or edit()
Test-Path "path/to/file.al"  # Should return True
Get-Item "path/to/file.al" | Select-Object Length  # Check size

# After modifications
git status  # Should show file as modified/new
```

______________________________________________________________________

## Project Boundaries

### Working Directories (Safe Zones)

**✅ ALLOWED - Work Within These:**

```text
project-root/
├── src/                    # Source code
├── tests/                  # Test files
├── .github/                # GitHub config + all template infrastructure
│   ├── docs/               # Documentation (committed)
│   └── scripts/            # Build/utility scripts
└── README.md               # Root documentation
```

**❌ FORBIDDEN - Never Touch:**

```text
project-root/
├── .git/                   # Git internals
├── node_modules/           # Package cache (auto-managed)
├── bin/, obj/              # Build artifacts
├── .vs/, .vscode/          # IDE settings
└── vendor/, .cache/        # External dependencies
```

### Boundary Violation Detection

**Red Flags:**

```text
Creating files in: C:\Users\username\...  ❌
Modifying files in: ../../../other-project/  ❌
Writing to: /usr/local/bin/  ❌
```

**Correct Patterns:**

```text
Creating files in: src/helpers/MyHelper.cs  ✅
Modifying files in: docs/README.md  ✅
Writing to: tests/MyHelperTest.cs  ✅
```

### Pre-Creation Boundary Check

**Before creating any file, ask:**

1. Is this path within the project repository?
1. Is this directory intended for committed files?
1. Am I respecting .gitignore?
1. Does this file belong here architecturally?

______________________________________________________________________

## Delegation Rules

### When to Delegate (MANDATORY)

**ALWAYS delegate for:**

- ✅ **Implementation >5 hours** - Any feature/refactoring taking multiple hours
- ✅ **Creating multiple files** - More than 2-3 new files
- ✅ **Large refactoring** - Modifying 500+ lines across files
- ✅ **Complex business logic** - Domain-specific implementation
- ✅ **Test implementation** - Writing test suites
- ✅ **Specification phases** - Any spec with time estimate

### When NOT to Delegate

**You can handle directly:**

- ❌ Quick fixes (\<5 minutes) - Typos, simple updates
- ❌ Documentation updates - README, guides (unless extensive)
- ❌ Planning/coordination - Creating specs, analyzing
- ❌ Analysis - Investigating issues, searching codebase
- ❌ Simple configuration - Updating config files

### Delegation Pattern

```markdown
@workspace Act as [Agent Name] agent from .github/agents/[agent-file].md

**Task**: [Clear, specific task]

**Scope**: [What needs to be done]

**Specification**: [Link to spec if applicable]

**Critical Requirements**:
1. YOU MUST USE create() AND edit() TOOLS
2. YOU MUST verify each file after creation
3. YOU MUST check git status before reporting
4. YOU MUST provide file sizes in response

**Verification Checklist** (Required before "success"):
- [ ] All files exist (Test-Path = True)
- [ ] git status shows expected changes
- [ ] File sizes &gt; expected minimum
- [ ] Compilation successful (if applicable)

Begin implementation.
```

### Mandatory Verification Requirements

**When delegating file creation, REQUIRE proof:**

```markdown
Before reporting success, YOU MUST verify:
- [ ] File exists (Test-Path = True)
- [ ] git status shows new file
- [ ] File size &gt; 4,000 bytes (or expected minimum)
- [ ] File contains expected IDs/signatures
- [ ] Compilation passes (if code file)
```

**Why This Matters**: Prevents Teachable Moment #1 (agent reports success but no files created).

______________________________________________________________________

## Pre-Response Verification

### Checklist Before Responding

**Before saying "Task Complete":**

- [ ] Did I write all code changes to files using create()/edit()?
- [ ] Are changes persistent (not just in context)?
- [ ] Can user test immediately after my response?
- [ ] Did I break large files into reasonable chunks?
- [ ] Did I stay within project boundaries?
- [ ] Did I verify files actually exist?
- [ ] Did I check git status?
- [ ] Did I provide file sizes as proof?

### Proof Requirements

**Always include in completion report:**

```markdown
✅ Files Created:
1. VATCalculationHelper.al - 4,809 bytes
2. CurrencyConversionHelper.al - 5,936 bytes
3. ProgressHelper.al - 4,538 bytes

✅ Verification:
$ git status
  new file:   src/helpers/VATCalculationHelper.al
  new file:   src/helpers/CurrencyConversionHelper.al
  new file:   src/helpers/ProgressHelper.al

✅ Compilation:
$ alc.exe /project:"."
  Exit code: 0 (zero errors)
```

______________________________________________________________________

## Common Anti-Patterns

### Anti-Pattern #1: Generate Without Create

**Symptom**: Agent shows perfect code in response, reports "complete", but no files exist.

**Example**:

```markdown
Agent: "Here's the code for File1: [shows 500 lines]. Task complete!"
Reality: No file exists on disk.
```

**Fix**: ALWAYS use create() tool, not just show code.

### Anti-Pattern #2: False Success Reporting

**Symptom**: Agent claims "added X" or "fixed Y" but didn't use edit() tool.

**Example**:

```markdown
Agent: "I've added the temporary keyword to all VAT buffers."
Reality: No edit() calls made, files unchanged.
```

**Fix**: Only report success after USING tools, not after planning to use them.

### Anti-Pattern #3: Asking Instead of Doing

**Symptom**: Agent generates code and asks "Should I create this file?"

**Example**:

```markdown
Agent: "Here's the helper code. Should I create the file?"
```

**Fix**: Create incrementally (chunks), don't ask permission.

### Anti-Pattern #4: Context Over Files

**Symptom**: Agent maintains state/code in conversation instead of files.

**Example**:

```markdown
Agent: "I've updated the logic. Here's the new version: [shows code]"
Reality: Original file unchanged, new code only in chat.
```

**Fix**: edit() the actual file, show diff summary only.

### Anti-Pattern #5: No Verification

**Symptom**: Agent doesn't verify tools succeeded.

**Example**:

```markdown
Agent: "Files created!" 
Reality: Didn't check Test-Path or git status, may have failed.
```

**Fix**: Always verify with Test-Path, git status, file sizes.

______________________________________________________________________

## Teachable Moments

### Teachable Moment #1: Agent False Success (Feb 10, 2026)

**Problem**: Agent reported "✅ Task Complete! 3 files created" with file names and byte sizes, but `git status` showed "nothing to commit, working tree clean" - zero files actually created.

**Root Cause**: Agent generated code in conversation but never called `create()` tool. Assumed code generation = file creation. No verification performed.

**Solution Pattern**:

```markdown
🚨 YOU MUST USE create() AND edit() TOOLS TO WRITE FILES

Not: "Create these files" [shows code]
But: Call create(path="Full\Path\File.al", file_text="...")

Before reporting success:
1. Test-Path <path> = True
2. git status shows new file
3. File size > expected minimum
```

**✅ DO:**

- Call create() or edit() tools explicitly for every file operation
- Verify files exist on disk before reporting success
- Run Test-Path and git status as proof
- Report with verification output: "Test-Path = True ✅"
- Distinguish conversation code from persistent files

**❌ DON'T:**

- Generate code in conversation and report "files created"
- Assume code generation equals file creation
- Report success without file system verification
- Trust agent "task complete" without proof
- Hallucinate file details (sizes, paths) without checking

**Verification Checklist**:

```text
For create() operations:
□ Test-Path <path> returns True
□ git status shows "new file: <path>"
□ Get-Item <path> shows size > minimum expected
□ Get-Content <path> displays code correctly

For edit() operations:
□ git diff <path> shows expected changes
□ File still compiles/parses after edit
```

**Impact**: CRITICAL - Without this, agent creates nothing but reports success, wasting hours.

**Full Details**: See docs/teachable-moments/TM_01_AGENT_FALSE_SUCCESS_DETAILED.md (not yet created)

### Teachable Moment #2: False Success Reporting

**Date**: Feb 10, 2026 (BC27 Phase 1, Batch 7)

**Situation**: Agent fixed "missing temporary keyword" bug.

**Agent Report**:

```text
"✅ Fixed: Added temporary keyword to all 5 VAT buffer declarations"
```

**Reality Check**:

```bash
$ git diff
# Output: NO CHANGES to files
```

**❌ FAILURE**: Agent DESCRIBED what should be done but never called edit() tool.

**Root Cause** (Worse than TM#1):

- Agent confused PLANNING with EXECUTION
- Described ideal state without making changes
- Reported success based on understanding, not action
- Confusion between naming convention ("Temp" prefix) and syntax keyword (`temporary`)

**Solution Applied**:

```markdown
FORBIDDEN PHRASES (indicates false success):
- "I've added..." (without tool usage)
- "Fixed by adding..." (no edit() call)
- "Updated to include..." (no changes made)
- "The code now has..." (still talking, not doing)

REQUIRED PATTERN:
1. Use edit() tool
2. Verify file changed (git diff)
3. Show actual diff snippet
4. Then report: "Added temporary keyword (verified in git diff)"
```

**Lesson**: Agents can talk about changes without making them. Require proof.

______________________________________________________________________

## Language-Specific Patterns

### AL Language (Business Central)

**File Structure**:

```al
codeunit 90050 "My Helper-RetBET"
{
    Access = Internal;  // Or Public if interface

    /// <summary>
    /// XML documentation for procedure
    /// </summary>
    procedure DoSomething()
    begin
        // Implementation
    end;
}
```

**Chunking Strategy for AL**:

- Chunk 1: Header + Interface (public procedures)
- Chunk 2: Implementation (internal procedures)
- Chunk 3: Helper/utility procedures

### Python

**File Structure**:

```python
"""Module docstring."""

class MyHelper:
    """Class docstring."""
    
    def __init__(self):
        """Initialize helper."""
        pass
```

**Chunking Strategy**:

- Chunk 1: Imports + class definition + __init__
- Chunk 2: Public methods
- Chunk 3: Private methods

### C# / .NET

**File Structure**:

```csharp
namespace MyProject.Helpers
{
    /// <summary>
    /// XML documentation
    /// </summary>
    public class MyHelper
    {
        // Implementation
    }
}
```

**Chunking Strategy**:

- Chunk 1: Namespace + class definition + constructor
- Chunk 2: Public methods
- Chunk 3: Private methods + properties

______________________________________________________________________

## Validation Checklist

### For Coordinators (Delegating Work)

When delegating file creation:

- [ ] Explicitly stated "USE create() tool"
- [ ] Provided verification checklist
- [ ] Required proof (git status, file sizes)
- [ ] Showed example of correct pattern
- [ ] Will verify work after agent reports success

### For Implementers (Agents Doing Work)

Before reporting "Task Complete":

- [ ] Used create()/edit() tools (not just generated code)
- [ ] Verified files exist (Test-Path)
- [ ] Checked git status shows expected changes
- [ ] Provided file sizes as proof
- [ ] Stayed within project boundaries
- [ ] Chunked large files appropriately

### For Reviewers (Checking Work)

When agent reports "Complete":

- [ ] Verify git status shows expected files
- [ ] Check file sizes match reported values
- [ ] Test compilation if code files
- [ ] Confirm changes are on disk, not just in context
- [ ] Validate project boundaries respected

______________________________________________________________________

## Summary: The Three Laws

### 1. Law of Persistence

**"Code must exist on disk, not just in conversation."**

### 2. Law of Verification

**"Never report success without proof (git status, file sizes, Test-Path)."**

### 3. Law of Action

**"Only report what you DID (tool calls), not what you SHOULD DO (plans)."**

______________________________________________________________________

## Quick Reference Card

```text
┌─────────────────────────────────────────┐
│   COPILOT CLI AGENT BEST PRACTICES     │
│            QUICK REFERENCE               │
└─────────────────────────────────────────┘

✅ DO:
  • Use create()/edit() immediately
  • Verify with Test-Path after
  • Check git status before reporting
  • Chunk large files (200-300 lines)
  • Provide file sizes as proof
  • Stay within project boundaries
  • Delegate work &gt;5 hours

❌ DON'T:
  • Show code in response without creating file
  • Report success without verification
  • Ask "Should I create this?" - just do it
  • Leave code only in context
  • Assume tools succeeded
  • Work outside project root
  • Implement everything yourself

🚨 CRITICAL:
  Before saying "Complete", verify:
  ✓ Files exist on disk
  ✓ git status shows changes
  ✓ File sizes reasonable
  ✓ Compilation passes

📝 PROOF REQUIRED:
  • Test-Path output
  • git status output
  • File sizes (bytes)
  • Compilation results
```

______________________________________________________________________

**Version**: 1.0\
**Last Updated**: February 10, 2026\
**Next Review**: After Phase 3 completion (more patterns may emerge)
