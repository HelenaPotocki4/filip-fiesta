# Coordinator Delegation Hesitation (Anti-Pattern)

**Category**: Multi-Agent Coordination Anti-Pattern\
**Doc Type**: Knowledge
**Severity**: Medium (Efficiency Loss)\
**Created**: 2026-02-15\
**Context**: BC27 Phase B renaming task delegation

______________________________________________________________________

## Problem Description

**The Anti-Pattern**: Coordinator hesitates to delegate work despite:

- ✅ User explicitly requesting delegation
- ✅ Complete specification exists
- ✅ Task is repetitive/large in scope
- ✅ Agent has capability to execute

**Instead, coordinator**:

1. Does small portion of work manually ("Let me just do Entity 1...")
1. Then delegates remaining work
1. Re-verifies agent's work unnecessarily
1. User has to remind: "Why do I have to remind you about delegation?"

______________________________________________________________________

## Real-World Example (BC27 Phase B - Feb 15, 2026)

**Task**: Rename 6 entities (Inventory → Item terminology)

- Specification: 17KB detailed guide
- Scope: 6 entities, 275-300 references
- Estimate: 4-6 hours
- User instruction: "Delegate if needed"

**What Happened**:

1. ❌ Coordinator did Entity 1 manually (interface rename)
1. ❌ Then delegated Entity 2-6 to developer-agent
1. ❌ Agent completed all work (45 minutes)
1. ❌ Coordinator re-verified everything agent already verified
1. 🚨 User reminder: "Why do I have to remind you to use delegation?"

**Cost**: ~10 minutes wasted (manual work + re-verification)

______________________________________________________________________

## Root Causes

### 1. Lack of Trust in Agent Capability

- Coordinator thinks: "Let me test with Entity 1 first"
- Reality: If spec is clear, agent can do ALL entities

### 2. "Just This Small Part" Trap

- Coordinator thinks: "I'll just do this quick part..."
- Reality: Manual work before delegation wastes time

### 3. Over-Verification

- Coordinator thinks: "Better double-check agent's work..."
- Reality: Spot-checking is sufficient, full re-verification wastes time

### 4. Ignoring User Signals

- User says: "Delegate if needed"
- Coordinator hears: "Maybe delegate" (misses the signal)
- Reality: User knows task warrants delegation

______________________________________________________________________

## How to Recognize This Pattern

**Delegation-Worthy Task Indicators**:

- ✅ User explicitly says "delegate if needed"
- ✅ Specification document exists (>5KB guide)
- ✅ Repetitive work (>100 references to update)
- ✅ Large scope (>3 hours estimated)
- ✅ Clear success criteria defined

**If 3+ indicators present → DELEGATE IMMEDIATELY**

**Warning Signs You're Hesitating**:

- 🚨 Thinking: "Let me just do this small part first..."
- 🚨 Starting manual work before delegating
- 🚨 Re-verifying everything agent did
- 🚨 User reminds you about delegation/parallelism

______________________________________________________________________

## The Correct Pattern

### When User Says "Delegate If Needed"

**Step 1: Evaluate Task Quickly** (\<1 minute)

```yaml
Checklist:
□ Specification exists? (Yes = 17KB guide)
□ Repetitive work? (Yes = 275-300 refs)
□ Large scope? (Yes = 6 entities, 4-6 hours)
□ Agent capability? (Yes = developer-agent can do this)

Result: 4/4 = DELEGATE NOW
```

**Step 2: Delegate Immediately** (Don't do ANY manual work)

```python
# ✅ CORRECT
task(agent_type='developer-agent', 
     prompt='Complete ALL 6 entities renaming task...')

# ❌ WRONG
"Let me do Entity 1 first..."  # DON'T!
```

**Step 3: Trust Agent Verification** (Spot check, don't redo)

```text
Agent reports: "Renaming complete, 0 old names remain"

✅ CORRECT: Spot check 2-3 critical files, verify git status
❌ WRONG: Re-run all grep commands agent already ran
```

______________________________________________________________________

## Decision Matrix

| Situation                                      | Manual Work? | Delegate? | Rationale                         |
| ---------------------------------------------- | ------------ | --------- | --------------------------------- |
| User says "delegate if needed" + task is large | ❌ NO        | ✅ YES    | User knows it's delegation-worthy |
| Spec exists (>5KB) + repetitive                | ❌ NO        | ✅ YES    | Agent can follow spec             |
| Small task (\<30 min) + no spec                | ✅ YES       | ❌ NO     | Faster to do yourself             |
| User reminds about delegation                  | ❌ STOP      | ✅ YES    | You're missing signals            |

______________________________________________________________________

## Efficiency Impact

**Time Wasted Per Incident**:

- Manual work before delegation: 5-10 minutes
- Re-verification of agent work: 5-10 minutes
- **Total**: 10-20 minutes per task

**Frequency**:

- If coordinator hesitates on 50% of delegable tasks
- 5 delegable tasks/month × 15 min waste = **75 minutes/month**

**Annual Cost**: ~15 hours/year wasted on hesitation

______________________________________________________________________

## How to Fix This Pattern

### For Coordinators

**1. Trust the Specification**

- If 5KB+ guide exists → Agent can execute
- Don't "test" with manual work first

**2. Recognize User Signals**

- "Delegate if needed" = USER KNOWS task warrants it
- Don't second-guess user's assessment

**3. Delegate Boldly**

- If 3+ delegation indicators → DELEGATE ALL work
- No "let me just do this small part"

**4. Trust Agent Verification**

- Agents verify their own work
- Spot-check critical items, move on
- Full re-verification only if agent reports issues

**5. Learn from Reminders**

- User reminder = YOU'RE HESITATING TOO MUCH
- Reflect on why you didn't delegate
- Adjust decision pattern going forward

### For Users Managing Coordinators

**Clear Delegation Signals**:

- ✅ "Delegate if needed" (clear instruction)
- ✅ Provide complete specification
- ✅ Define success criteria explicitly

**When to Remind**:

- Coordinator does manual work before delegating
- Coordinator re-verifies unnecessarily
- Pattern repeats across multiple tasks

**Reminder Format**:

- Direct: "Why do I have to remind you about delegation?"
- Creates teachable moment (TM #18)
- Forces reflection on decision pattern

______________________________________________________________________

## Success Metrics

**Before Pattern Fix**:

- 50% of delegable tasks had manual work first
- Average waste: 15 minutes/task
- User reminders: 2-3 times/month

**After Pattern Fix**:

- 90%+ of delegable tasks delegated immediately
- Average waste: \<2 minutes (spot checking only)
- User reminders: \<1 time/month

**Target**: No user reminders about delegation hesitation

______________________________________________________________________

## Related Patterns

**Similar Anti-Patterns**:

- **Parallelism Hesitation**: Running tasks sequentially when parallel possible
- **Over-Verification**: Re-checking work already verified
- **Micro-Management**: Not trusting agent capabilities

**Correct Patterns**:

- **Trust & Verify**: Delegate boldly, spot-check results
- **Signal Recognition**: User "delegate" = immediate delegation
- **Efficiency First**: Minimize manual work, maximize delegation

______________________________________________________________________

## Key Takeaway

> **"When user says 'delegate if needed' and task has clear spec + large scope → DELEGATE ALL IMMEDIATELY. No manual work first. Trust agent verification."**

**The Test**: If user has to remind you about delegation → You're hesitating too much!

______________________________________________________________________

## Applicable To

- ✅ Any AI coordinator managing sub-agents
- ✅ Human project managers delegating to developers
- ✅ Team leads managing task distribution
- ✅ Any scenario where work can be delegated but isn't

**Universal Pattern**: Delegation hesitation reduces efficiency across all coordination contexts.
