# Agent Delegation Pattern & Recursion Safeguards

**Doc Type**: Pattern

**Applies To**: Any project using specialized Copilot agents\
**Purpose**: Enable intelligent agent collaboration while preventing infinite recursion loops\
**Last Updated**: February 2026

______________________________________________________________________

## When to Use

Apply when building a multi-agent system where a base agent delegates to specialists — specifically when you need to prevent infinite recursion (agents spawning themselves) and establish clear delegation rules and safeguards.

______________________________________________________________________

## 📋 Overview

When using multiple specialized agents (developer, reviewer, workflow, etc.), you need a clear delegation pattern to:

1. ✅ Allow main Copilot to route complex tasks to specialists
1. ✅ Allow agents to collaborate (cross-delegation)
1. ❌ Prevent agents from calling themselves (infinite recursion)
1. ❌ Prevent circular delegation chains

______________________________________________________________________

## 🚨 The Problem: Infinite Recursion

**What Happened**: We discovered agents were spawning themselves infinitely.

**Root Cause**:

1. Main Copilot reads `copilot-instructions.md`
1. Instructions say "use agents for complex tasks"
1. Agent is spawned (e.g., developer-agent)
1. Agent reads SAME `copilot-instructions.md`
1. Agent thinks "I should use an agent for this!"
1. Agent calls developer-agent (itself!)
1. **INFINITE LOOP** 🔄

**Terminal Output**:

```text
Calling developer-agent...
  Calling developer-agent...
    Calling developer-agent...
      Calling developer-agent...
        (infinite recursion, terminal freezes)
```

______________________________________________________________________

## ✅ The Solution: Smart Recursion Safeguards

### Pattern: Allow Cross-Delegation, Prevent Self-Calls

**Key Insight**: Agents calling OTHER agent types is useful! Agents calling THEMSELVES is recursion!

**Examples**:

- ✅ `developer-agent` → `reviewer-agent` (OK: different types, useful collaboration)
- ✅ `reviewer-agent` → `spec-writer-agent` (OK: different types, useful workflow)
- ✅ `spec-writer-agent` → `developer-agent` (OK: different types, feasibility check)
- ❌ `developer-agent` → `developer-agent` (FORBIDDEN: same type = recursion!)
- ❌ `reviewer-agent` → `reviewer-agent` (FORBIDDEN: same type = recursion!)

**Rule**: **NEVER call an agent of the same type you already are!**

______________________________________________________________________

## 🔧 Implementation

### Step 1: Add CRITICAL Section to `copilot-instructions.md`

Place this **at the TOP** (immediately after title, before project configuration):

```markdown
# Custom Copilot Instructions

## 🔴 CRITICAL: Specialized Agent Delegation

**⚠️ ARE YOU AN AGENT? If you were called via the `task` tool, SKIP THIS ENTIRE SECTION!**

**This section is for MAIN COPILOT ONLY. If you're an agent, go straight to your work!**

---

**⚠️ RECURSION SAFEGUARD (for agents): NEVER call an agent of the same type you already are!**
- If you ARE developer-agent → Do NOT call developer-agent (recursion!)
- If you ARE reviewer-agent → Do NOT call reviewer-agent (recursion!)
- **BUT** you CAN call DIFFERENT agent types (cross-delegation allowed, use sparingly!)

**Example:**
- ✅ developer-agent → reviewer-agent (OK: different types, only if really needed!)
- ✅ reviewer-agent → developer-agent (OK: different types, to implement fixes)
- ❌ developer-agent → developer-agent (FORBIDDEN: same type = recursion!)
- ❌ reviewer-agent → reviewer-agent (FORBIDDEN: same type = recursion!)

---

**FOR MAIN COPILOT: BEFORE starting any complex task, check for specialized agents in `.github/agents/`**

**Available Specialized Agents:**
- **developer-agent** - Feature implementation, bug fixes, code writing
- **reviewer-agent** - Code review, specification creation, architecture validation
- **workflow-agent** - GitHub Actions workflows, CI/CD pipelines, YAML debugging
- **spec-writer-agent** - Feature specification writing, requirements gathering
- **localization-agent** - Translation management, multi-language support
- **manual-writer-agent** - User manual creation, step-by-step guides

**When to Delegate to Agents:**
✅ **Complex multi-step features** - Use developer-agent for implementation
✅ **Feature specifications needed** - Use spec-writer-agent or reviewer-agent
✅ **Workflow issues** - Use workflow-agent for GitHub Actions problems
✅ **Translation work** - Use localization-agent for multi-language support
✅ **User documentation** - Use manual-writer-agent for beginner-friendly guides
✅ **Code quality concerns** - Use reviewer-agent for architecture review

**When NOT to Delegate:**
❌ Simple one-line fixes (typos, quick edits)
❌ File viewing or reading
❌ Simple git operations
❌ Questions that just need answers (not implementation)
❌ **Calling the SAME agent type you already are** - This causes recursion!

**How to Delegate (check your current agent type first!):**
```

Use the 'task' tool with appropriate agent_type:

- agent_type: "developer-agent" for implementation
- agent_type: "reviewer-agent" for specs/review
- agent_type: "workflow-agent" for CI/CD
- etc.

BUT: If you ARE developer-agent, do NOT call developer-agent!
Cross-delegation is OK: developer → reviewer, reviewer → spec-writer, etc.

```text

**Rule: Specialized agents are EXPERTS in their domain - leverage them for quality work!**

---
```

### Step 2: Add Safeguard to Each Agent

Replace generic "NO SUB-AGENT DELEGATION" with specific "NO SAME-TYPE RECURSION":

**Example: `developer-agent.md`**

```markdown
## 🚫 CRITICAL: NO SAME-TYPE AGENT RECURSION

**YOU ARE THE DEVELOPER AGENT - DO NOT CALL DEVELOPER AGENT AGAIN!**

**NEVER call `agent_type: "developer-agent"` - This causes infinite recursion!**

**Cross-delegation IS allowed:**
✅ **You CAN call OTHER agent types** (when truly needed):
- `reviewer-agent` - To get code review or create specifications
- `spec-writer-agent` - To create detailed feature specifications
- `workflow-agent` - To fix GitHub Actions workflows
- `localization-agent` - To add translations
- `manual-writer-agent` - To create user manuals

❌ **You CANNOT call**:
- `developer-agent` - You ARE the developer agent! (recursion!)

**When to use cross-delegation:**
- ✅ Need a spec written → Call spec-writer-agent
- ✅ Need code reviewed → Call reviewer-agent  
- ✅ Need workflow fixed → Call workflow-agent
- ❌ Need code implemented → DO IT YOURSELF (you're the developer!)
- ❌ Need bugs fixed → DO IT YOURSELF (that's your job!)

**If you encounter something you can't handle**: Ask the user for clarification, don't call developer-agent!

---
```

**Example: `reviewer-agent.md`**

```markdown
## 🚫 CRITICAL: NO SAME-TYPE AGENT RECURSION

**YOU ARE THE REVIEWER AGENT - DO NOT CALL REVIEWER AGENT AGAIN!**

**NEVER call `agent_type: "reviewer-agent"` - This causes infinite recursion!**

**Cross-delegation IS allowed:**
✅ **You CAN call OTHER agent types** (when truly needed):
- `developer-agent` - To implement fixes you've identified
- `spec-writer-agent` - To create detailed specifications
- `workflow-agent` - To fix CI/CD issues you've found
- `localization-agent` - To add missing translations
- `manual-writer-agent` - To create documentation

❌ **You CANNOT call**:
- `reviewer-agent` - You ARE the reviewer agent! (recursion!)

**When to use cross-delegation:**
- ✅ Found bugs during review → Call developer-agent to fix
- ✅ Need detailed spec → Call spec-writer-agent
- ✅ Need workflow fixed → Call workflow-agent
- ❌ Need code review → DO IT YOURSELF (you're the reviewer!)
- ❌ Need specs created → DO IT YOURSELF (that's your job!)

**If you encounter something you can't handle**: Ask the user for clarification, don't call reviewer-agent!

---
```

**Repeat for all agents**: workflow-agent, spec-writer-agent, localization-agent, manual-writer-agent

______________________________________________________________________

## 📊 Agent Hierarchy & Flow

```text
┌─────────────────────────────────────────────────────────┐
│ Main Copilot (reads copilot-instructions.md)           │
│ • Routes complex tasks to specialists                   │
│ • Can call ANY agent type                               │
└─────────────────────┬───────────────────────────────────┘
                      │
          ┌───────────┴───────────┐
          │                       │
          ▼                       ▼
┌──────────────────┐    ┌──────────────────┐
│ developer-agent  │    │ reviewer-agent   │
│ • Do code work   │◄──►│ • Do reviews     │
│ • CAN call:      │    │ • CAN call:      │
│   - reviewer     │    │   - developer    │
│   - spec-writer  │    │   - spec-writer  │
│   - workflow     │    │   - workflow     │
│ • CANNOT call:   │    │ • CANNOT call:   │
│   - developer ❌ │    │   - reviewer ❌  │
└──────────────────┘    └──────────────────┘
          │                       │
          └───────────┬───────────┘
                      │
                      ▼
            ┌──────────────────┐
            │ spec-writer-agent│
            │ • Write specs    │
            │ • CAN call:      │
            │   - developer    │
            │   - reviewer     │
            │ • CANNOT call:   │
            │   - spec-writer❌│
            └──────────────────┘
```

**Key Rules**:

1. **Main Copilot** → Can call ANY agent (tier 1 router)
1. **Agents** → Can call OTHER agent types (cross-delegation)
1. **Agents** → CANNOT call SAME agent type (prevents recursion)

______________________________________________________________________

## 🧪 Testing the Safeguard

**Test 1: Verify main Copilot delegates correctly**

```yaml
User: "Implement feature X with database schema Y"
Expected: Main Copilot calls developer-agent
Result: ✅ developer-agent spawns, implements code
```

**Test 2: Verify agent doesn't call itself**

```powershell
Developer-agent receives task: "Fix this bug"
Expected: Developer-agent fixes bug directly (no sub-agent call)
Result: ✅ No developer-agent → developer-agent call
```

**Test 3: Verify cross-delegation works**

```powershell
Developer-agent receives task: "Implement feature, need spec first"
Expected: Developer-agent calls spec-writer-agent
Result: ✅ spec-writer-agent spawns, writes spec, returns to developer-agent
```

**Test 4: Verify recursion prevention**

```powershell
Developer-agent tries to call developer-agent (hypothetically)
Expected: Should NOT happen (safeguard prevents it)
Result: ✅ Agent reads "YOU ARE THE DEVELOPER AGENT - DO NOT CALL DEVELOPER AGENT"
```

______________________________________________________________________

## 💡 Benefits of This Pattern

1. **✅ No Infinite Loops** - Agents can't call themselves
1. **✅ Healthy Collaboration** - Agents CAN call other specialists when needed
1. **✅ Flexible Workflows** - Developer → Reviewer → Spec-writer chains work
1. **✅ Clear Boundaries** - Each agent knows exactly what they can/cannot do
1. **✅ Efficient Routing** - Main Copilot delegates to right specialist
1. **✅ Maintainable** - Clear rules easy to understand and enforce

______________________________________________________________________

## 🔍 Debugging Recursion Issues

**Symptom**: Terminal freezes, infinite agent spawning

**Check**:

1. **Is agent calling itself?** - Look for `agent_type: "X"` from within X-agent
1. **Is circular chain happening?** - A → B → A (less common)
1. **Is main instructions too aggressive?** - "Always use agents" can trigger loops

**Fix**:

1. Add/verify "NO SAME-TYPE RECURSION" section in agent file
1. Add recursion safeguard examples to copilot-instructions.md
1. Test with simple task to verify agent doesn't spawn itself

______________________________________________________________________

## 📝 Checklist for New Projects

When setting up agents in a new project:

- [ ] Create `.github/agents/` directory
- [ ] Create agent files (developer, reviewer, workflow, etc.)
- [ ] Add "NO SAME-TYPE RECURSION" safeguard to EACH agent
- [ ] Add "CRITICAL: Agent Delegation" section at TOP of copilot-instructions.md
- [ ] List all available agents in copilot-instructions.md
- [ ] Test that main Copilot delegates correctly
- [ ] Test that agents don't call themselves
- [ ] Test that cross-delegation works (developer → reviewer)
- [ ] Document agent hierarchy in project README

______________________________________________________________________

## 🎯 Real-World Example

**Scenario**: User asks "Implement new discount engine"

**Ideal Flow**:

```yaml
User: "Implement discount engine with specs"
  ↓
Main Copilot: "This is complex, use spec-writer-agent first"
  ↓
spec-writer-agent: Creates DISCOUNT_ENGINE_SPEC.md
  ↓ (spec-writer calls developer-agent)
developer-agent: Implements code from spec
  ↓ (developer calls reviewer-agent)
reviewer-agent: Reviews code, suggests improvements
  ↓ (reviewer returns to developer)
developer-agent: Makes improvements
  ↓
Main Copilot: "Feature complete!"
```

**What DOESN'T happen** (thanks to safeguards):

- ❌ developer-agent → developer-agent (recursion prevented!)
- ❌ reviewer-agent → reviewer-agent (recursion prevented!)
- ❌ Main Copilot directly in agent context (hierarchy preserved!)

______________________________________________________________________

## 🚀 Advanced: Multi-Agent Workflows

**Possible with cross-delegation**:

1. **Spec → Implement → Review → Document**:

   ```
   spec-writer → developer → reviewer → manual-writer
   ```

1. **Review → Fix → Re-review**:

   ```
   reviewer (finds bugs) → developer (fixes) → reviewer (verifies)
   ```

1. **Implement → Translate → Document**:

   ```
   developer → localization-agent → manual-writer
   ```

**The key**: Each agent knows its boundaries and when to delegate!

______________________________________________________________________

## 📚 Related Patterns

- **AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md** - Transaction control patterns
- **AL_INTERFACE_PATTERNS.md** - Interface composition (similar delegation concept)
- **Session Log Management** - Context preservation across sessions

______________________________________________________________________

## ✨ Summary

**The Pattern**:

1. Main Copilot routes to specialists
1. Agents do their specialized work
1. Agents CAN collaborate with OTHER agents
1. Agents CANNOT call themselves
1. Clean hierarchy, no loops!

**Remember**:

- **Cross-delegation = Good** (developer → reviewer)
- **Self-delegation = Bad** (developer → developer)
- **Always check agent type before delegating!**

______________________________________________________________________

**Last Updated**: February 7, 2026\
**Pattern Discovered During**: BC27 Phase 3.3 Week 7B Posting Refactor\
**Issue That Led to Discovery**: Infinite agent spawning when developer-agent tried calling developer-agent\
**Solution Credit**: Smart recursion safeguard with cross-delegation allowed
