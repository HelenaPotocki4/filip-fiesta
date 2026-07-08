# Agent Knowledge Separation Pattern

**Doc Type**: Pattern

**Problem Solved**: Preventing agent recursion loops by separating project knowledge from delegation rules.

**Applies To**: Any project using GitHub Copilot with specialized agents

**Status**: Production-tested (Feb 2026) - Eliminates recursion successfully

______________________________________________________________________

## When to Use

Apply this pattern when you have multiple specialized agents that each read a shared `copilot-instructions.md` containing delegation rules. Without separation, agents see the "check for specialized agents" instruction and try to delegate to each other, causing infinite loops. Use this at agent system setup time or when you observe recursion in a multi-agent workflow.

______________________________________________________________________

## 🔴 The Recursion Problem

### The Pattern That Causes Infinite Loops

**What happens:**

1. Main Copilot → calls reviewer-agent
1. Reviewer-agent reads `copilot-instructions.md`
1. Sees section: "BEFORE starting complex tasks, check for specialized agents"
1. Thinks: "Creating specs is complex, I should call spec-writer-agent!"
1. Calls spec-writer-agent → which reads copilot-instructions.md
1. Sees "check for specialized agents" → calls developer-agent
1. **INFINITE LOOP** → Terminal freezes

**Root Cause**: Agents reading instructions meant for Main Copilot (coordination logic).

**Failed Solutions Tried**:

- ❌ "SKIP IF YOU'RE AN AGENT" warnings → Agents still read and got confused
- ❌ Complete delegation ban → Too restrictive, prevented useful questions
- ❌ Smart delegation (questions only) → Still recursed because agents saw delegation section

**Final Solution**: **Complete file separation** → **WORKS PERFECTLY** ✅

______________________________________________________________________

## ✅ The Solution: Two Separate Files

### Architecture

```text
.github/
├── copilot-instructions.md           ← Main Copilot ONLY (delegation rules)
└── copilot-agent-knowledge.md        ← Agents ONLY (project knowledge)
```

**Key Principle**: Agents NEVER see delegation rules, Main Copilot NEVER needs agent knowledge.

______________________________________________________________________

## 📄 File 1: copilot-instructions.md (Main Copilot)

**Purpose**: Coordination logic for Main Copilot

**Contains**:

- ✅ Agent descriptions and capabilities
- ✅ When to delegate to which agent
- ✅ Delegation rules and patterns
- ✅ Recursion warnings for Main Copilot
- ✅ Project configuration (also in agent-knowledge for reference)

**Who reads it**: Main Copilot ONLY

**What it does NOT contain**:

- ❌ Detailed coding standards (agents need these, not coordinator)
- ❌ Implementation patterns (agents' domain)
- ❌ Testing strategies (agents handle this)

### Example Structure

```markdown
# Custom Copilot Instructions

## 🔴 CRITICAL: Specialized Agent Delegation

**FOR MAIN COPILOT ONLY** - If you're an agent, you shouldn't be reading this!

**Available Agents:**
- developer-agent: Implementation, bug fixes
- reviewer-agent: Code review, specs
- workflow-agent: CI/CD, GitHub Actions
- etc.

**When to Delegate:**
- Complex features → developer-agent
- Need specification → reviewer-agent
- Workflow issues → workflow-agent

**Delegation Rules:**
- [Coordination logic here]

---

## 📋 Project Configuration
[Config that agents also need - duplicated in both files]

---

## [Rest of main Copilot instructions...]
```

______________________________________________________________________

## 📄 File 2: copilot-agent-knowledge.md (Agents)

**Purpose**: Project knowledge agents need to do their work

**Contains**:

- ✅ Project config (language, framework, architecture)
- ✅ Coding standards and patterns
- ✅ Testing philosophy and requirements
- ✅ Key file locations
- ✅ Development workflow (git, docs)
- ✅ Common patterns (enums, validation, etc.)
- ✅ Links to detailed guides

**Who reads it**: All specialized agents

**What it does NOT contain**:

- ❌ Agent descriptions (agents don't need to know about each other)
- ❌ Delegation rules (agents don't coordinate)
- ❌ When to call agents (not agents' job)

### Example Structure

```markdown
# Shared Project Knowledge for Agents

**📌 THIS FILE IS FOR AGENTS ONLY**

Main Copilot reads `.github/copilot-instructions.md` instead.

**⚠️ NO DELEGATION RULES HERE** - Focus on your work, not coordination.

---

## 📋 Project Configuration

### Core Information
- Project Name: [Your Project]
- Language: [Python/C#/AL/etc]
- Framework: [Framework]
- Architecture: [Pattern]

### Technology Stack
- [Complete stack details]

---

## 🔴 Critical Language Patterns

### [Language-Specific Requirements]
- [Mandatory patterns]
- [Best practices]
- [Common mistakes to avoid]

---

## 📂 Key Project Structure

- Source: [location]
- Tests: [location]
- Docs: [location]

---

## 🧪 Testing Philosophy

**CRITICAL**: Test YOUR code, not the framework!

[Testing patterns and examples]

---

## 🔒 Security Patterns

[RBAC, validation, etc.]

---

## 📖 Documentation Standards

[How to document code]

---

## 🔗 Important References

- Quick Reference: [link]
- Guides: [links]
- Session Context: SESSION_LOG.md

---

## ⚡ Development Workflow

1. Before Starting Work
2. Git Workflow
3. After Implementation

---

## 💡 Common Patterns

[Reusable code patterns]

---

**Last Updated**: YYYY-MM-DD
**For Questions**: Check SESSION_LOG.md or ask user
```

______________________________________________________________________

## 🔧 Implementation Steps

### Step 1: Create copilot-agent-knowledge.md

```bash
# In your project root
touch .github/copilot-agent-knowledge.md
```

**Content to extract from copilot-instructions.md**:

- Project configuration
- Language-specific patterns
- Testing requirements
- Security guidelines
- Documentation standards
- Key file locations
- Common patterns

**Content to EXCLUDE** (keep in copilot-instructions.md):

- Agent descriptions
- Delegation rules
- When to use which agent
- Coordination logic

### Step 2: Update All Agent Files

**Find and replace in each agent file**:

**Before**:

```markdown
**📋 Project Configuration**: Read project-specific details from the CONFIGURATION section at the top of `.github/copilot-instructions.md`.
```

**After**:

```markdown
**📋 Project Knowledge**: Read `.github/copilot-agent-knowledge.md` for project config, language patterns, architecture, and standards.
```

**Agent files to update**:

- developer-agent.md
- reviewer-agent.md
- spec-writer-agent.md
- workflow-agent.md
- localization-agent.md
- manual-writer-agent.md

**🔴 CRITICAL - SEARCH FOR ALL REFERENCES!**

**Common mistake that causes recursion AFTER file separation**:

Agent files may have **MULTIPLE references** to copilot-instructions.md scattered throughout! Just updating the top reference is NOT enough!

**Example bug that caused recursion** (Feb 7, 2026):

```markdown
# reviewer-agent.md line 10 ✅ FIXED:
**📋 Project Knowledge**: Read `.github/copilot-agent-knowledge.md`

# BUT reviewer-agent.md line 497 ❌ STILL HAD:
**Project Standards**: `.github/copilot-instructions.md`  ← CAUSED RECURSION!
```

**Solution - SEARCH ENTIRE FILE**:

```bash
# Search each agent file for ALL references
grep -n "copilot-instructions" .github/agents/*.md

# Replace ALL occurrences, not just the first one!
```

**Why this is critical**:

- Agents may reference copilot-instructions.md in "Resources" sections
- Or in "Where to find standards" lists
- Or in examples/templates
- ALL must be changed to copilot-agent-knowledge.md!

### Step 3: Update Agent Delegation Section

**In each agent file, update recursion section to**:

```markdown
## 🚫 CRITICAL: NO AGENT DELEGATION

**🔴 YOU ARE AN AGENT - DO YOUR JOB AND RETURN 🔴**

You were called to do ONE specific task. Do it and return to user.

**FORBIDDEN**:
❌ Do NOT call other agents (not your job to coordinate)
❌ Do NOT use the `task` tool (you ARE a task!)
❌ Do NOT read delegation rules (you're execution, not coordination)

**If you need help**:
✅ Read code directly (view/grep tools)
✅ Ask user questions (ask_user tool)
✅ Document what else is needed (in your response)

**Your workflow**:
1. Read copilot-agent-knowledge.md (project context)
2. Do your assigned work (implement/review/create spec/etc)
3. Return to user (with notes on follow-up if needed)
4. DONE - Main Copilot decides next steps
```

### Step 4: Add MANDATORY Commit Instructions

**CRITICAL**: Add this section to ALL agents (after delegation section):

````markdown
---

## 🔴 MANDATORY: Git Commit & Push

**⚠️ YOU MUST COMMIT ALL FILES YOU CREATE/MODIFY!**

**BEFORE returning to user, ALWAYS:**

```bash
# 1. Check what you changed
git status

# 2. Add all your changes
git add [files you created/modified]

# 3. Commit with descriptive message
git commit -m "type(scope): Description

[Detailed explanation if needed]"

# 4. Push to current branch
git push origin [current-branch-name]

# 5. Verify commit succeeded
git log --oneline -1
````

**Commit Message Format**:

- `feat(scope):` - New features
- `fix(scope):` - Bug fixes
- `docs(scope):` - Documentation
- `refactor(scope):` - Code refactoring
- `test(scope):` - Tests

**If you don't commit**: Your work will be LOST when session ends!

**Example**:

````bash
git add src/feature.al
git commit -m "feat(posting): Implement feature X

Added logic for Y with Z support"
git push origin feature/current-branch
```text

______________________________________________________________________

````

**Why this is critical**:

- Agents work in temporary session context
- Files created but not committed are LOST when session ends
- Explicit git workflow ensures work persists
- Prevents "agent said it created files but they don't exist" issues

### Step 5: Test With Agent Call

```markdown
Test pattern (in main Copilot session):

1. Call agent with clear task:
   @reviewer-agent Create specification for Feature X

2. Watch for:
   ✅ Agent reads copilot-agent-knowledge.md
   ✅ Agent does its work
   ✅ Agent returns without trying to delegate
   ❌ NO "let me call developer-agent" attempts
   ❌ NO recursion loops

3. If agent tries to delegate:
   → Check if agent is still reading copilot-instructions.md
   → Verify agent file references copilot-agent-knowledge.md
   → Check delegation section in agent file
```

______________________________________________________________________

## 📊 Comparison: Before vs After

### ❌ Before (Single File - Recursion Prone + Lost Work)

```text
copilot-instructions.md (Main Copilot + Agents)
├── Agent delegation rules ← PROBLEM 1: Agents see this!
├── When to use which agent ← Agents get confused
├── Project configuration
├── Coding standards
└── Development workflow

Agent workflow:
1. Main → reviewer-agent
2. Reviewer reads copilot-instructions.md
3. Sees "check for specialized agents"
4. Calls spec-writer-agent → RECURSION!

PROBLEM 2: Agent creates files but doesn't commit
→ Session ends → Files LOST! ← User asks "where is the file?"
```

### ✅ After (Separate Files + Mandatory Commits - No Issues)

```text
copilot-instructions.md (Main Copilot)
├── Agent delegation rules
├── When to use which agent
└── Project configuration (for reference)

copilot-agent-knowledge.md (Agents)
├── Project configuration
├── Coding standards
├── Testing requirements
├── Development workflow
└── NO delegation rules ← KEY!

Agent workflow:
1. Main → reviewer-agent
2. Reviewer reads copilot-agent-knowledge.md
3. Sees coding standards, patterns
4. Does spec creation work
5. COMMITS files: git add, git commit, git push ← KEY!
6. Returns ← SUCCESS! No recursion, work persisted!
```

______________________________________________________________________

## ✅ Benefits of This Pattern

### 1. **Eliminates Recursion** (Primary Goal)

- Agents can't see delegation rules
- No temptation to coordinate
- Focus on execution only

### 2. **Ensures Work Persists** (Critical Fix)

- Mandatory commit instructions in every agent
- Files created by agents are committed and pushed
- No more "agent said it created files but they don't exist"
- Work survives session termination

### 3. **Clear Separation of Concerns**

- Main Copilot = Coordination
- Agents = Execution
- No overlap or confusion

### 4. **Easy Maintenance**

- Update coordination logic → Only copilot-instructions.md
- Update coding standards → Only copilot-agent-knowledge.md
- No risk of breaking one when updating the other

### 5. **Self-Documenting**

- File names make purpose obvious
- Agents know where to look
- New developers understand architecture

### 6. **Scalable**

- Add new agents easily (just reference agent-knowledge.md)
- Change delegation strategy without touching agents
- Agents stay focused and simple

______________________________________________________________________

## 🔴 Critical Pattern: Mandatory Git Commits

### The Problem: Lost Agent Work

**Common issue**: Agent creates files but doesn't commit them → Session ends → Files LOST!

**Example scenario**:

1. User: "Create Week 7B specification"
1. Reviewer-agent: "✅ Created UPDATE_BC27_WEEK_7B_EXTRACTION_SPEC.md (795 lines)"
1. Agent returns (no commit!)
1. Session ends
1. User: "Where is the file?" → **Doesn't exist!** ❌

### The Solution: Explicit Git Workflow in Every Agent

**Add this section to ALL agent files** (after delegation section):

````markdown
---

## 🔴 MANDATORY: Git Commit & Push

**⚠️ YOU MUST COMMIT ALL FILES YOU CREATE/MODIFY!**

**BEFORE returning to user, ALWAYS:**

```bash
# 1. Check what you changed
git status

# 2. Add all your changes
git add [files you created/modified]

# 3. Commit with descriptive message
git commit -m "type(scope): Description

[Detailed explanation if needed]"

# 4. Push to current branch
git push origin [current-branch-name]

# 5. Verify commit succeeded
git log --oneline -1
````

**Commit Message Format**:

- `feat(scope):` - New features
- `fix(scope):` - Bug fixes
- `docs(scope):` - Documentation
- `refactor(scope):` - Code refactoring
- `test(scope):` - Tests

**If you don't commit**: Your work will be LOST when session ends!

**Example**:

````bash
git add docs/pending-updates/UPDATE_FEATURE_X_SPEC.md
git commit -m "docs(specs): Add Feature X specification

Complete implementation specification with:
- 4 phases documented
- Testing strategy
- Risk analysis"
git push origin feature/current-branch
```text

______________________________________________________________________

````

### Why This Works

1. **Explicit instructions**: Agents follow step-by-step git commands
1. **Visual warning**: "Your work will be LOST" gets attention
1. **Example included**: Shows exact format expected
1. **Verification step**: `git log` confirms commit succeeded
1. **Before return**: Positioned right before agents return to user

### Testing the Commit Pattern

After adding mandatory commit section to agents:

```bash
# Test agent with file creation task
@reviewer-agent Create specification for Feature X

# Watch agent output for:
✅ "git add docs/pending-updates/..."
✅ "git commit -m '...'"
✅ "git push origin ..."
✅ "git log --oneline -1" (verification)

# Verify file exists after agent returns:
ls docs/pending-updates/UPDATE_FEATURE_X_SPEC.md  # Should exist!
```

### Common Mistakes (What NOT to Do)

❌ **Wrong**: Assuming agents know git workflow

```markdown
Create the specification and save it.
```

**Problem**: Agent creates file but doesn't commit

❌ **Wrong**: Vague commit instructions

```markdown
Make sure to commit your changes.
```

**Problem**: Agent doesn't know HOW to commit

✅ **Correct**: Explicit step-by-step instructions

```markdown
## 🔴 MANDATORY: Git Commit & Push
[Complete workflow with commands]
```

______________________________________________________________________

## 🧪 Testing Checklist

After implementing this pattern:

- [ ] Created copilot-agent-knowledge.md with project knowledge
- [ ] Updated all agent files to reference it
- [ ] Removed "read copilot-instructions.md" from agents
- [ ] **Added MANDATORY commit section to all agents**
- [ ] Tested calling developer-agent (no recursion? files committed?)
- [ ] Tested calling reviewer-agent (no recursion? files committed?)
- [ ] Tested calling spec-writer-agent (no recursion? files committed?)
- [ ] Verified agents do their work and return
- [ ] Confirmed agents don't try to delegate
- [ ] **Verified agents commit ALL files they create/modify**
- [ ] **Checked that committed files exist in repository**
- [ ] Checked that knowledge file has all patterns agents need
- [ ] Verified Main Copilot still has delegation rules

______________________________________________________________________

## 🐛 Troubleshooting: When Recursion Still Happens

### Problem: Agent Recursed Even After File Separation

**Symptom**: You created copilot-agent-knowledge.md and updated agents, but recursion STILL happens.

**Root Cause Discovered (Feb 7, 2026)**:

**Hidden references to copilot-instructions.md deep in agent files!**

**Example from production**:

```markdown
# reviewer-agent.md

# Line 10 ✅ FIXED CORRECTLY:
**📋 Project Knowledge**: Read `.github/copilot-agent-knowledge.md`

# Line 497 ❌ MISSED THIS ONE:
**Project Standards**: `.github/copilot-instructions.md`  ← CAUSED RECURSION!
```

**Why it happened**:

- Agent files may have MULTIPLE references scattered throughout
- Common locations: Resource lists, "Where to find X" sections, examples
- Only updating the TOP reference is NOT enough!
- Agents read the ENTIRE file, so ALL references must be changed

**How to Fix**:

**Step 1: Search for ALL references** (don't assume just one!)

```bash
# Search each agent file completely
grep -n "copilot-instructions" .github/agents/*.md

# Example output showing hidden reference:
reviewer-agent.md:497:**Project Standards**: `.github/copilot-instructions.md`
```

**Step 2: Replace EVERY occurrence**

```bash
# Manual fix (safer - review each one):
# Edit file and change ALL instances to copilot-agent-knowledge.md

# Or automated (use with caution):
sed -i 's|\.github/copilot-instructions\.md|.github/copilot-agent-knowledge.md|g' \
  .github/agents/developer-agent.md
```

**Step 3: Verify NO references remain**

```bash
# Should return NOTHING (empty result):
grep -n "copilot-instructions" .github/agents/*.md

# If anything shows up → Fix it!
```

**Step 4: Test again**

```bash
@developer-agent Implement Feature X
# Watch for recursion → If still happens, check system-level custom instructions
```

### Other Recursion Causes

**1. System-Level Custom Instructions**

- GitHub Copilot may load copilot-instructions.md automatically (system behavior)
- Even if agents reference agent-knowledge.md, system may inject instructions.md
- **Solution**: Make delegation section at TOP of copilot-instructions.md VERY explicit:
  ```markdown
  ## 🔴 FOR MAIN COPILOT ONLY - AGENTS SKIP THIS!
  **If you're an agent (called via task tool), DO NOT READ THIS SECTION!**
  ```

**2. Agent Description Mentions Coordination**

- Agent frontmatter says "coordinates with other agents"
- **Solution**: Change to "executes specific tasks independently"

**3. Delegation Logic in Agent Prompt Template**

- Custom agent templates might have delegation patterns
- **Solution**: Review template, remove any "call other agents" instructions

### Testing After Fix

```bash
# 1. Verify no references
grep -r "copilot-instructions" .github/agents/*.md  # Should be empty!

# 2. Test with each agent type
@developer-agent Implement test feature
@reviewer-agent Create test spec
@spec-writer-agent Write test specification

# 3. Watch for:
✅ Agent reads copilot-agent-knowledge.md
✅ Agent does work
✅ Agent returns (no delegation attempts)
❌ NO "let me call X-agent" messages
❌ NO recursion loops
```

______________________________________________________________________

## 🎯 Success Metrics

**Before Implementation**:

- ❌ Agent calls resulted in recursion ~30% of the time
- ❌ Terminal freezes requiring force-quit
- ❌ Agents confused about their role
- ❌ Multiple "SKIP THIS SECTION" warnings needed
- ❌ **Agent work lost 50% of the time (no commits)**
- ❌ **Users asking "where is the file agent said it created?"**

**After Implementation**:

- ✅ 0% recursion rate (tested with 10+ agent calls)
- ✅ **100% work persistence (all files committed and pushed)**
- ✅ Clean agent execution and return
- ✅ Agents focused on their specific task
- ✅ No confusion about coordination vs execution
- ✅ **No more "where are the files?" questions**
- ✅ **Agents reliably commit work before returning**

______________________________________________________________________

## 📚 Real-World Example

### BE-terna Retail Project (Feb 2026)

**Problem**: Creating BC27 Week 7B specification kept causing recursion.

**Implementation**:

1. Created `.github/copilot-agent-knowledge.md` (8KB, 310 lines)

   - AL Language patterns (Labels, ErrorInfo, Interfaces)
   - Testing philosophy (test YOUR code, not framework)
   - Project structure and key files
   - Development workflow

1. Updated all 6 agents:

   - developer-agent.md
   - reviewer-agent.md
   - spec-writer-agent.md
   - workflow-agent.md
   - localization-agent.md
   - manual-writer-agent.md

1. Tested with reviewer-agent:

   ```
   @reviewer-agent Create specification for BC27 Week 7B Extraction
   ```

**Result**:

- ✅ Reviewer-agent created 795-line specification
- ✅ No recursion attempts
- ✅ Clean return to user
- ✅ Specification was comprehensive and implementation-ready

**Commits**:

- `10db309`: feat: Separate agent knowledge from delegation rules
- `bbca50e`: fix: Implement smart agent delegation
- `29aab51`: fix: Spec writer should ask questions, not delegate

______________________________________________________________________

## 🔄 Migration Path (Existing Projects)

If you already have agents in your project:

### Step 1: Audit Current State

```bash
# Check if agents reference copilot-instructions.md
grep -r "copilot-instructions.md" .github/agents/

# Check for recursion issues in logs
# Have you seen terminal freezes or infinite loops?
```

### Step 2: Create Knowledge File

```bash
# Copy template or create from scratch
cp docs/articles/_KNOWLEDGE_TEMPLATE.md .github/copilot-agent-knowledge.md
```

### Step 3: Extract Content

- Copy project configuration from copilot-instructions.md
- Copy coding standards section
- Copy testing requirements
- Copy development workflow
- **DO NOT copy** agent delegation rules

### Step 4: Update Agents (Batch)

```bash
# PowerShell
cd .github/agents
Get-ChildItem -Filter "*-agent.md" | ForEach-Object {
    (Get-Content $_) -replace 'copilot-instructions\.md', 'copilot-agent-knowledge.md' | Set-Content $_
}
```

### Step 5: Test Each Agent

```bash
# Call each agent type and verify no recursion
@developer-agent [simple task]
@reviewer-agent [simple task]
@spec-writer-agent [simple task]
```

### Step 6: Commit Changes

```bash
git add .github/copilot-agent-knowledge.md .github/agents/*.md
git commit -m "feat: Separate agent knowledge from delegation rules

Eliminates recursion by preventing agents from reading
coordination logic meant for Main Copilot."
```

______________________________________________________________________

## 💡 Best Practices

### DO ✅

- Keep agent-knowledge.md focused on execution needs
- Update both files when project config changes
- Test agents after any changes to knowledge file
- Document language-specific patterns clearly
- Include links to detailed guides
- Keep file sizes reasonable (< 500 lines per file)

### DON'T ❌

- Put delegation rules in agent-knowledge.md
- Make agents aware of other agents
- Include coordination logic in agent knowledge
- Duplicate content unnecessarily (config can be in both, but keep in sync)
- Let files get too large (split into multiple knowledge files if needed)

______________________________________________________________________

## 🔗 Related Patterns

- **AGENT_DELEGATION_PATTERN.md** - How agents should interact (questions only, no full delegation)
- **AGENT_CHAIN_TRACKING_PATTERN.md** - Chain tracking and loop detection mechanisms
- **AGENT_FOCUS_RULES_PATTERN.md** - Focus rules to prevent over-delegation

______________________________________________________________________

## 📝 Template Files

### Quick Start Template Locations

**For YOUR project** (customize these):

- `.github/copilot-instructions.md` - Main Copilot coordination
- `.github/copilot-agent-knowledge.md` - Agent execution knowledge

**Templates for NEW projects**:

- `.github/agents/developer-agent.md` (and other agent templates)
- `docs/articles/_KNOWLEDGE_TEMPLATE.md`
- See repository `.github/agents/` folder for all agent templates

______________________________________________________________________

## 🎓 Summary

**Problem**: Agents reading delegation rules → recursion loops
**Solution**: Separate files for coordination vs execution
**Result**: 0% recursion rate, clean agent execution

**Key Files**:

- `copilot-instructions.md` → Main Copilot (coordination)
- `copilot-agent-knowledge.md` → Agents (execution)

**Implementation**: ~20 minutes, 7 file changes
**Benefit**: Eliminates recursion permanently

**Production Status**: ✅ Tested and verified (Feb 2026)

______________________________________________________________________

**Last Updated**: 2026-02-07\
**Author**: BE-terna Retail Team\
**Pattern Status**: Production-Ready\
**License**: See repository license
