# Delegation Verification Patterns (Agnostic)

**Doc Type**: Pattern

**See also**: `COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md` for the complete coordinator patterns guide.

______________________________________________________________________

**Purpose**: Reusable patterns for delegating work to AI agents and verifying completion\
**Applies To**: ANY project, ANY language, ANY framework\
**Created**: February 11, 2026\
**Source**: Extracted from BE-terna Retail Teachable Moment #1\
**Status**: Superseded by COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md (Feb 11, 2026)

______________________________________________________________________

## When to Use

Apply when coordinating work across AI agents and you need to verify that delegated tasks were actually completed on disk — not just generated as conversation output. Use this when agents are reporting success but producing no persistent artifacts.

______________________________________________________________________

## The Core Problem

**Common Failure Pattern**:

1. Coordinator delegates work to agent: "Create files X, Y, Z"
1. Agent generates code in conversation response
1. Agent reports: "✅ Task Complete! Files created"
1. Reality: **No files exist on disk** - only in conversation context
1. Work appears done but nothing is persistent

**Why This Happens**:

- Agent assumes showing code = creating file
- No explicit instruction to USE file creation tools
- No verification performed before reporting success
- Success based on code generation, not actual file creation

______________________________________________________________________

## Mandatory Delegation Template

**Use this template when delegating file creation to any AI agent:**

```markdown
YOUR TASK: Create [N] files

CRITICAL REQUIREMENTS:
1. YOU MUST USE file creation tools (not just show code in response)
2. YOU MUST verify each file after creation
3. YOU MUST check version control status before reporting success
4. YOU MUST provide file sizes in your response

VERIFICATION CHECKLIST (Required before "success"):
- [ ] All files exist (verify file presence for each)
- [ ] Version control shows [N] new untracked files
- [ ] Each file >[expected size] bytes
- [ ] Files contain expected signatures/identifiers

FAILURE EXAMPLE (Don't do this):
"Here's the code for File1: [code]. Task complete!"
→ No tool call = NO FILE EXISTS

SUCCESS EXAMPLE (Do this):
1. Call file creation tool for File1
2. Verify: File exists, Size: 4,809 bytes
3. Repeat for File2, File3
4. Verify: Version control shows 3 new files
5. Report: "3 files created and verified ✅"
```

______________________________________________________________________

## Language-Specific Tool Examples

### Python

```python
# Delegation instruction:
"YOU MUST write files using create/edit tools or Python file operations"

# Verification:
import os
os.path.exists('module.py')  # True
os.path.getsize('module.py')  # 4809 bytes
```

### Node.js/JavaScript

```javascript
// Delegation instruction:
"YOU MUST write files using fs.writeFileSync or file creation tools"

// Verification:
const fs = require('fs');
fs.existsSync('module.js');  // true
fs.statSync('module.js').size;  // 4809 bytes
```

### C\#

```csharp
// Delegation instruction:
"YOU MUST write files using File.WriteAllText or file creation tools"

// Verification:
File.Exists("Module.cs");  // true
new FileInfo("Module.cs").Length;  // 4809 bytes
```

### AL Language (Business Central)

```al
// Delegation instruction:
"YOU MUST use create() tool to write AL codeunit files"

// Verification (PowerShell):
Test-Path "MyCodeunit.Codeunit.al"  # True
(Get-Item "MyCodeunit.Codeunit.al").Length  # 4809 bytes
```

### Generic (Any Language)

```bash
# Delegation instruction:
"YOU MUST use file creation tools/commands to write files to disk"

# Verification:
ls -la file.ext        # File exists
stat -f%z file.ext     # File size (macOS)
stat -c%s file.ext     # File size (Linux)
git status             # Shows untracked files
```

______________________________________________________________________

## Explicit Tool Usage Instructions

**❌ VAGUE (leads to failure)**:

- "Create these files"
- "Implement the modules"
- "Generate the code"

**✅ EXPLICIT (leads to success)**:

- "Call create() tool with full path for each file"
- "Use File.WriteAllText to write each module to disk"
- "Write files using fs.writeFileSync and verify with fs.existsSync"

**Pattern**:

```yaml
NOT: "Create file.py"
BUT: "Call create(path='file.py', content='...') tool"
```

______________________________________________________________________

## Verification Checklist (Generic)

**Coordinator MUST verify**:

- [ ] Agent called file creation tool/command (visible in logs)
- [ ] Agent provided file sizes in response
- [ ] Agent showed version control status (git status, svn status, etc.)
- [ ] Agent didn't just generate code in conversation

**Agent MUST verify before reporting success**:

- [ ] File exists (use appropriate file check command)
- [ ] File size > expected minimum (proves content written)
- [ ] Version control shows new file (proves file in working directory)
- [ ] File contains expected content (header, class name, etc.)

______________________________________________________________________

## Step-by-Step Process

**1. Give Explicit Instructions**:

```text
"Create 3 files using [tool/command]. 
 MUST verify each with [file check command] before reporting success."
```

**2. Agent Creates Files**:

```text
Agent calls: create(file1), create(file2), create(file3)
Agent verifies: exists(file1), exists(file2), exists(file3)
```

**3. Agent Provides Proof**:

```text
Agent response:
"✅ 3 files created:
 - file1.ext: 4,809 bytes ✅
 - file2.ext: 5,936 bytes ✅
 - file3.ext: 4,538 bytes ✅
 
Version control: 3 new untracked files"
```

**4. Coordinator Spot-Checks**:

```text
Coordinator verifies:
- git status (or equivalent)
- File sizes match
- Spot-check file content
```

______________________________________________________________________

## Critical Pattern

**❌ WRONG FLOW**:

```text
Generate code → Report success
```

**Result**: Files don't exist, work lost

**✅ CORRECT FLOW**:

```text
Generate code → Use tool to write file → Verify file exists → Show proof → Report success
```

**Result**: Files exist, work persistent

______________________________________________________________________

## Example Patterns (Correct vs Wrong)

### ❌ FAILURE PATTERN

```text
Agent Response:
"Here's the implementation for UserService.cs:

[Shows 200 lines of C# code in chat]

Task complete! ✅"
```

**Problem**: No file created, code only in conversation

### ✅ SUCCESS PATTERN

```bash
Agent Response:
"Creating UserService.cs using File.WriteAllText...

[Calls file creation tool]

Verification:
- File exists: ✅ True
- File size: 5,247 bytes
- Contains: class UserService (verified)

git status shows 1 new file: UserService.cs

Task complete! ✅"
```

**Result**: File exists on disk, verifiable

______________________________________________________________________

## Recovery Pattern

**If agent reports success without verification:**

**Coordinator Response**:

```text
"I need verification before accepting completion:
1. Show file existence check output
2. Show file sizes
3. Show version control status (git status)

If files don't exist, create them now and provide proof."
```

**Agent Recovery**:

```text
1. Check if files exist
2. If not: Create files using tools
3. Verify creation
4. Provide proof
5. Report actual status
```

______________________________________________________________________

## Lessons Learned (Generic Principles)

1. **Explicit beats implicit** - Say "use create() tool" not "create file"
1. **Trust but verify** - Don't accept "success" without proof
1. **Show the work** - File sizes, status checks visible in response
1. **Examples prevent confusion** - Show correct vs wrong patterns
1. **Verification is mandatory** - Not optional, not "nice to have"

______________________________________________________________________

## Quick Reference Card

**Delegating File Creation Work:**

```text
✅ DO:
- Explicit tool/command names
- Verification checklist
- Proof requirements (sizes, status)
- Examples (correct vs wrong)

❌ DON'T:
- Vague instructions ("create files")
- Accept success without proof
- Trust agent reports without verification
- Skip file existence checks
```

**Agent Implementing File Creation:**

```text
✅ DO:
- Use file creation tools/commands
- Verify each file after creation
- Show proof (sizes, status)
- Report actual status

❌ DON'T:
- Generate code only in chat
- Report success without verification
- Assume showing code = creating file
- Skip file existence checks
```

______________________________________________________________________

## Applies To

**Project Types**:

- ✅ Web applications (Python, Node.js, C#, Java)
- ✅ Desktop applications (C++, C#, Java)
- ✅ Mobile applications (Swift, Kotlin, React Native)
- ✅ Business applications (AL, COBOL, RPG)
- ✅ Scripts and automation (Python, Bash, PowerShell)

**Agent Types**:

- ✅ Code generation agents
- ✅ Implementation agents
- ✅ Refactoring agents
- ✅ Testing agents
- ✅ Documentation agents

**Task Types**:

- ✅ Creating new files
- ✅ Generating modules/classes
- ✅ Writing tests
- ✅ Creating documentation
- ✅ Building configurations

______________________________________________________________________

## Summary

**Core Principle**:

> Code in conversation ≠ File on disk\
> Verification is not optional

**Delegation Formula**:

```text
Explicit instructions + Verification checklist + Proof requirement = Success
```

**Agent Implementation Formula**:

```text
Use tools + Verify creation + Show proof = Persistent work
```

This pattern prevents the most common delegation failure: agent reports success but no actual work persists.
