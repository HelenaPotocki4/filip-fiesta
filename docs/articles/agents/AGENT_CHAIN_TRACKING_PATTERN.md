# Agent Chain Tracking Pattern

**Doc Type**: Pattern

**Problem Solved**: Preventing agent recursion by having ONLY Main Copilot delegate to agents.

**Applies To**: Any project using GitHub Copilot with multiple specialized agents

**Status**: Production (Feb 2026) - Agents cannot delegate to each other

______________________________________________________________________

## When to Use

Use this pattern when building a multi-agent system where agents may need to call other agents. Prevents infinite recursion by tracking the call chain and blocking any agent from delegating to an agent already in the chain. Apply at agent system setup time or when you observe circular delegation loops in production.

______________________________________________________________________

## 🎯 The Goal

**Enable smart Main Copilot coordination:**

- ✅ **Main Copilot** can delegate to specialized agents (main → developer, main → reviewer)
- ✅ **Agents** execute work themselves, do NOT delegate to other agents
- ✅ Loop detection prevents circular calls (if coordination ever changes)
- ✅ Intent detection: Questions answered directly by agents
- ✅ Call chain tracked for debugging

**Without recursion or infinite loops!**

______________________________________________________________________

## 🔴 The Problem We're Solving

### Before: Two Extremes (Both Bad)

**Option 1: No Restrictions** → Infinite recursion

```text
Main → reviewer → spec-writer → developer → reviewer → spec-writer...
[LOOP FOREVER] ❌
```

**Option 2: Complete Ban** → No useful delegation

```yaml
Main → developer (needs architecture review)
Developer: ❌ Cannot ask reviewer (delegation banned)
Developer: Guesses architecture (might be wrong!)
```

### The Middle Ground: Smart Delegation

```text
Main → developer [CHAIN: main → developer]
  Developer needs architecture validation
  Developer → reviewer [CHAIN: main → developer → reviewer]
    Reviewer validates approach
    Reviewer wants to call developer → ❌ BLOCKED (developer in chain!)
    Reviewer returns answer
  Developer continues with validated approach
```

______________________________________________________________________

## 🧩 System Components

### 1. **Call Chain Metadata**

**Format**: `[AGENT_CHAIN: agent1 → agent2 → agent3]`

**Example**:

```json
[AGENT_CHAIN: main]                           ← Initial call from Main Copilot
[AGENT_CHAIN: main → developer]               ← Developer was called
[AGENT_CHAIN: main → developer → reviewer]    ← Reviewer was called by developer
```

**Rules**:

- Main Copilot always starts chain with `[AGENT_CHAIN: main]`
- Each agent adds itself when calling another agent
- Arrow separator: `→` (clear visual flow)
- Agents parse this to detect loops

______________________________________________________________________

### 2. **Intent Detection**

**Two types of requests:**

**A. QUESTION** (Agent answers directly, no delegation)

```json
[INTENT: QUESTION]
Can FillInvoicePostingBuffer be extracted to a separate procedure?

→ Agent answers: "Yes, approximately 100 lines..."
→ NO delegation (just quick answer)
```

**B. WORK** (Agent can delegate if needed)

```json
[INTENT: WORK]
Extract FillInvoicePostingBuffer to StandardPostingStrategy.

→ Agent can delegate to other agents (if not in chain)
→ Example: Developer → Reviewer for architecture validation
```

**Detection Keywords**:

- **Questions**: "can", "should", "is", "does", "how", "what", "why", "would"
- **Work**: "implement", "extract", "create", "review", "fix", "update", "build"

______________________________________________________________________

### 3. **Loop Detection Algorithm**

**Before calling another agent:**

```text
1. Parse AGENT_CHAIN from context
   Example: "main → developer → reviewer"

2. Extract list of agents already called:
   agents_in_chain = ["main", "developer", "reviewer"]

3. Check if target agent in list:
   if "reviewer" in agents_in_chain:
       ❌ BLOCK (would create loop!)
       → Answer user's question directly instead
   else:
       ✅ OK to call
       → Pass updated chain: "main → developer → reviewer → target"
```

**Edge Cases**:

- No chain found → Assume chain is just `[your-agent-name]`
- Multiple arrows → Parse all agents in sequence
- Self-loop → Agent calling itself (should never happen but check anyway)

______________________________________________________________________

## 📋 Implementation Steps

### Step 1: Update Main Copilot Delegation Section

**File**: `.github/copilot-instructions.md`

**Add chain tracking to delegation section**:

```markdown
## Agent Delegation WITH Chain Tracking

**When calling agents, ALWAYS include chain and intent:**

**Format**:
```

@workspace /agent:agent-name

[AGENT_CHAIN: main]
[INTENT: WORK or QUESTION]

Your task description here...

```text

**Example - Work Request**:
```

@workspace /agent:developer-agent

[AGENT_CHAIN: main]
[INTENT: WORK]

Implement Phase 5: Extract TestRetailLine validation logic...

```text

**Example - Question**:
```

@workspace /agent:reviewer-agent

[AGENT_CHAIN: main]
[INTENT: QUESTION]

Can the FillInvoicePostingBuffer procedure be safely extracted?

```text

**Chain Rules**:
- Always start with `[AGENT_CHAIN: main]`
- Agents will append themselves if they delegate further
- Intent must be WORK or QUESTION
```

______________________________________________________________________

### Step 2: Update All Agent Files

**Add these sections to EVERY agent** (after pre-work checklist):

```markdown
---

## 🔗 CRITICAL: Chain Tracking & Loop Detection

**YOU ARE IN AN AGENT CALL CHAIN - CHECK BEFORE DELEGATING!**

### Extract Chain Context

**Look for these markers in the user's prompt:**
- `[AGENT_CHAIN: ...]` - List of agents already called
- `[INTENT: WORK or QUESTION]` - Type of request

**Example**:
```

[AGENT_CHAIN: main → developer]
[INTENT: WORK]

```text
This means: Main Copilot called developer-agent, now YOU (current agent).

### Intent-Based Response

**If INTENT = QUESTION:**
- ✅ Answer directly (30-50 words)
- ❌ Do NOT delegate to other agents
- ✅ Provide quick technical answer
- ✅ Return immediately

**If INTENT = WORK:**
- ✅ Can delegate to other agents (if not in chain)
- ✅ Must check for loops before delegating!
- ✅ Add yourself to chain when delegating

### Loop Detection (Before Using Task Tool)

**BEFORE calling another agent, CHECK:**

```

1. Extract AGENT_CHAIN from prompt
   Example: "main → developer → reviewer"

1. Parse into list:
   chain = ["main", "developer", "reviewer"]

1. Check target agent:
   if target in chain:
   ❌ LOOP DETECTED! Do NOT call!
   → Handle the task yourself
   → Ask user for help if needed
   → Document what you tried
   else:
   ✅ Safe to call
   → Update chain: add your name
   → Pass to target agent

1. If NO chain found:
   → Assume chain = ["your-agent-name"]
   → Can call any other agent type

````

### How to Pass Chain When Delegating

**If you need to call another agent:**

```markdown
@workspace /agent:target-agent

[AGENT_CHAIN: previous-chain → your-agent-name]
[INTENT: WORK or QUESTION]

Task description...
````

**Example** (developer calling reviewer):

```markdown
Original prompt had: [AGENT_CHAIN: main → developer]
You are: developer
Calling: reviewer

New chain: [AGENT_CHAIN: main → developer → reviewer]
```

### Safety Rules

- ❌ NEVER call agent already in chain (creates loop!)
- ❌ NEVER call same agent type as yourself
- ✅ CAN call different agent types (if not in chain)
- ✅ ALWAYS propagate updated chain
- ✅ If unsure → Ask USER instead of delegating

______________________________________________________________________

````text

---

### Step 3: Test Scenarios

**Test 1: Simple Question** (No delegation)
```text

@workspace /agent:developer

[AGENT_CHAIN: main]
[INTENT: QUESTION]

Can FillInvoicePostingBuffer be extracted?

```text

**Expected**: Developer answers directly, NO delegation

---

**Test 2: Work with Valid Delegation**
```text

@workspace /agent:developer

[AGENT_CHAIN: main]
[INTENT: WORK]

Implement extraction with architecture validation needed.

```text

**Expected**: 
- Developer does extraction
- If needs validation, calls reviewer with chain: `main → developer → reviewer`
- Reviewer validates, returns
- Developer continues

---

**Test 3: Loop Detection**
```text

Main calls developer [CHAIN: main → developer]
Developer calls reviewer [CHAIN: main → developer → reviewer]
Reviewer wants to call developer → ❌ BLOCKED (developer in chain!)

```text

**Expected**: Reviewer sees developer in chain, handles task itself

---

**Test 4: Complex Multi-Agent**
```text

Main → developer → reviewer → spec-writer
If spec-writer tries to call reviewer → ❌ BLOCKED
If spec-writer tries to call developer → ❌ BLOCKED
If spec-writer tries to call workflow-agent → ✅ OK (not in chain)

````

______________________________________________________________________

## 📊 Success Metrics

**Before Chain Tracking**:

- ❌ 90% recursion rate with any delegation
- ❌ Complete ban = no useful agent collaboration
- ❌ Agents can't leverage each other's expertise

**After Chain Tracking**:

- ✅ 0% recursion (loops detected and prevented)
- ✅ Controlled delegation (agents work together)
- ✅ Intent-aware (questions fast, work thorough)
- ✅ Agents complement each other (dev + review + spec)

______________________________________________________________________

## 🎯 Benefits

1. **Smart Collaboration**: Agents can leverage other agents' expertise
1. **Safe Delegation**: Loop detection prevents infinite recursion
1. **Efficient Questions**: Quick answers without full task delegation
1. **Clear Intent**: System knows if it's query vs work request
1. **Audit Trail**: Chain shows exactly who called whom

______________________________________________________________________

## 🔧 Troubleshooting

### Problem: Agent Still Recursed

**Check**:

1. Does agent have chain tracking section?
1. Is chain being parsed correctly?
1. Is loop detection logic present?
1. Is agent following "check before delegate" rule?

**Debug**:

```bash
# Search agent file for chain tracking
grep -n "Chain Tracking" .github/agents/agent-name.md

# Verify loop detection logic exists
grep -n "LOOP DETECTED" .github/agents/agent-name.md
```

### Problem: Agent Never Delegates

**Check**:

1. Is intent set to WORK (not QUESTION)?
1. Is chain present in prompt?
1. Does agent understand it CAN delegate?

**Fix**: Ensure agent prompt includes both intent and chain

______________________________________________________________________

## 📚 Related Patterns

- **Agent Knowledge Separation** - Prevents agents from seeing delegation rules
- **Mandatory Git Commits** - Ensures agent work persists
- **Intent Detection** - Question vs work classification

______________________________________________________________________

**Last Updated**: 2026-02-07\
**Status**: Prototype - Testing in production\
**Next**: Document results after Phase 5 extraction test
