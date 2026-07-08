# Agent Delegation Prompt Patterns

**Category**: ⭐ Best Practice\
**Doc Type**: Pattern
**Date Added**: 2026-02-07\
**Last Updated**: 2026-02-07\
**Tags**: Agent Architecture, Copilot, Prompt Engineering, Delegation, Templates, Communication Patterns\
**Applies To**: Any project using specialized agents via task tool\
**Version**: 1.1

______________________________________________________________________

## 📋 Summary

Proven prompt templates and patterns for delegating work to specialized agents. Ensures clear context, task understanding, and consistent results through structured delegation.

______________________________________________________________________

## When to Use

Apply when delegating a task to a specialist agent and the delegation is failing — due to missing context, unclear scope, or agents misinterpreting the intent. Use these templates to structure prompts that produce consistent, verifiable results.

______________________________________________________________________

## 🎯 Problem Statement

Agent delegation fails when prompts lack context, clarity, or structure. Agents need: delegation chain history, clear intent (work vs question), task scope, and validation rules. This guide provides templates that prevent common delegation mistakes.

______________________________________________________________________

## Overview

This guide provides **proven prompt templates** for delegating work to specialized agents. These patterns ensure agents receive clear context, understand their task, and deliver consistent results.

**Key Delegation Rules**:

1. **Check 1**: Duplicate Agent - Agent already in chain? BLOCKED!
1. **Check 2**: Duplicate/Similar Question - Same question in chain OR already asked this agent? BLOCKED!
1. **Check 3**: Delegation Budget - WORK (max 5), QUESTION (max 1)
1. **Check 4**: Maximum Depth - Chain too deep (>3 arrows)? BLOCKED!

______________________________________________________________________

## Core Pattern Structure

Every delegation prompt should follow this structure:

```markdown
[AGENT_CHAIN: {current_chain}]
[INTENT: WORK or QUESTION]

{Task Title - One clear sentence}

**Spec**: {path/to/specification.md} (lines X-Y)

**Context**:
- Current branch: {branch_name} ({commits} commits, {status})
- {Key project state information}
- {Relevant file paths}
- {Dependencies or prerequisites}

**{Phase/Task Name}** (lines X-Y in spec):
{Detailed task description}

**Key Points**:
- {Important consideration 1}
- {Important consideration 2}
- {Important consideration 3}

**Testing**: {What to test and how}

**Deliverable**: {Clear success criteria}
```

______________________________________________________________________

## Intent Types

### WORK Intent

Use when agent should **implement** something.

**Characteristics**:

- Agent can delegate up to 5 times
- Agent should make changes and commit
- Agent should test and verify
- Agent should update documentation

**Example**:

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]

Implement Phase 4: Extract FillInvoicePostingBuffer logic (~100 lines)

**Spec**: docs/pending-updates/FEATURE_SPEC.md (lines 148-179)
...
```

### QUESTION Intent

Use when you need **information** or **analysis**.

**Characteristics**:

- Agent can delegate max 1 time (very limited)
- Agent should answer concisely (30-50 words)
- Agent should NOT make changes
- Agent returns immediately

**Example**:

```markdown
[AGENT_CHAIN: main]
[INTENT: QUESTION]

Can the FillInvoicePostingBuffer procedure be safely extracted without breaking existing GL posting?

**Context**:
- Spec: docs/pending-updates/FEATURE_SPEC.md (lines 148-179)
- Old code: src/Posting/RetailPostRetBET.Codeunit.al (lines 500-600)
```

______________________________________________________________________

## Templates by Agent Type

### Developer Agent (Code Implementation)

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]

Implement {Feature Name}: {Brief description}

**Spec**: docs/pending-updates/{SPEC_FILE}.md (lines {start}-{end})

**Context**:
- Current branch: {branch_name} ({X} commits, clean/dirty working tree)
- Language: {AL/Python/C#/etc.}
- Architecture: {pattern being followed}
- Files to modify: {list of files}
- Dependencies: {what this depends on}

**Task** (lines {X}-{Y} in spec):
{Detailed task description from spec}

**Key Points**:
- {Critical requirement 1}
- {Pattern to follow}
- {Edge case to handle}

**Testing**: 
- Compile and verify zero errors
- Run {specific tests}
- Verify {specific behavior}

**Deliverable**: {Feature name} complete, {specific files} updated, tests passing.
```

### Reviewer Agent (Code Review/Architecture)

```markdown
[AGENT_CHAIN: main]
[INTENT: QUESTION]

Review the architecture of {component name} and identify any violations of {pattern/principle}

**Context**:
- Files: {list of files to review}
- Pattern: {architecture pattern to validate against}
- Concerns: {specific concerns to check}

**Focus Areas**:
- {Area 1}
- {Area 2}
- {Area 3}

**Deliverable**: List of violations (if any) with line numbers and recommendations.
```

### Workflow Agent (CI/CD Issues)

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]

Fix workflow {workflow_name} failing with {error_type}

**Workflow**: .github/workflows/{file_name}.yml

**Context**:
- Error: {error message}
- Run URL: {GitHub Actions run URL}
- Last successful run: {date/commit}

**Task**:
- Debug why workflow is failing
- Fix the issue
- Verify workflow runs successfully

**Testing**: 
- Trigger workflow manually
- Verify all steps pass
- Check logs for warnings

**Deliverable**: Workflow passing, issue documented in commit message.
```

### Spec Writer Agent (Documentation)

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]

Create specification for {feature name}

**Requirements**:
- Feature: {brief description}
- Scope: {what's in scope}
- Out of scope: {what's explicitly excluded}

**Context**:
- Related files: {existing code to consider}
- Dependencies: {what this feature depends on}
- Similar features: {reference implementations}

**Deliverable**: 
- Create docs/pending-updates/{FEATURE_NAME}_SPEC.md
- Follow template in docs/pending-updates/_SPEC_TEMPLATE.md
- Include technical requirements, testing strategy, acceptance criteria

**Testing**: N/A (specification creation)
```

### Localization Agent (Translations)

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]

Add missing translations for {module/feature}

**Context**:
- Language files: {paths to translation files}
- Base language: {en-US/etc.}
- Target languages: {list}

**Task**:
- Identify all user-facing strings using tr() / Label
- Add missing keys to translation files
- Verify all strings have translations

**Testing**: 
- Run translation completeness check
- Verify no hardcoded strings remain

**Deliverable**: All languages at 100% coverage for {module}.
```

### Manual Writer Agent (User Documentation)

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]

Create user manual for {feature name}

**Feature**: {brief description}
**Audience**: {beginner/advanced/technical/non-technical}

**Requirements**:
- Step-by-step instructions (assume NO technical knowledge)
- Screenshots or ASCII art diagrams
- Common problems and solutions
- FAQ section

**Template**: docs/test-scenarios/USER_MANUAL_TEMPLATE.md

**Testing**: 
- User follows manual without help
- Manual is understandable by target audience

**Deliverable**: docs/user-guide/{FEATURE_NAME}_MANUAL.md ready for user testing.
```

______________________________________________________________________

## Context Checklist

Always include these context items when delegating:

**Project State**:

- [ ] Current branch name
- [ ] Branch status (clean/dirty, commits ahead/behind)
- [ ] Working tree status (uncommitted changes if any)

**Task Location**:

- [ ] Spec file path with line numbers
- [ ] Files to modify (with paths)
- [ ] Related files (for context)

**Dependencies**:

- [ ] Prerequisites completed
- [ ] Features this depends on
- [ ] Known blockers (if any)

**Success Criteria**:

- [ ] Clear deliverable statement
- [ ] Testing expectations
- [ ] Definition of "done"

______________________________________________________________________

## Anti-Patterns (What NOT to Do)

### ❌ Vague Task Description

```markdown
[INTENT: WORK]
Fix the posting code
```

**Problem**: Agent doesn't know WHAT to fix or WHERE

### ❌ Missing Chain Tracking

```markdown
Implement Phase 4
```

**Problem**: No AGENT_CHAIN = agent can't track loops

### ❌ Missing Intent

```markdown
[AGENT_CHAIN: main]
Can you extract this procedure?
```

**Problem**: No INTENT = agent doesn't know if this is WORK or QUESTION

### ❌ No Spec Reference

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]
Implement the new feature we discussed
```

**Problem**: Agent has to search for requirements (wastes time)

### ❌ Unclear Deliverable

```markdown
**Deliverable**: Make it work
```

**Problem**: Agent doesn't know what "work" means (tests passing? compilation? deployment?)

### ❌ Missing Testing Instructions

```markdown
[INTENT: WORK]
Extract procedure X
```

**Problem**: Agent doesn't know HOW to verify the extraction worked

______________________________________________________________________

## Best Practices

### 1. **Be Specific with Line Numbers**

✅ **Good**: "Extract lines 500-600 from RetailPostRetBET.Codeunit.al"\
❌ **Bad**: "Extract the posting logic"

### 2. **Reference Spec Sections**

✅ **Good**: "See Phase 4 (lines 148-179 in spec)"\
❌ **Bad**: "Read the spec and find the part about posting"

### 3. **State Current Branch**

✅ **Good**: "Current branch: feature/phase4 (9 commits, clean)"\
❌ **Bad**: "We're working on the feature"

### 4. **Clear Success Criteria**

✅ **Good**: "Deliverable: Phase 4 complete, compilation successful, 0 errors"\
❌ **Bad**: "Deliverable: Done"

### 5. **Limit Scope**

✅ **Good**: "Extract ONLY FillInvoicePostingBuffer (~100 lines). Do NOT extract validation logic."\
❌ **Bad**: "Extract posting logic"

### 6. **Specify Testing**

✅ **Good**: "Testing: Compile with alc.exe, run RetailPostTestsRetBET, verify GL entries created"\
❌ **Bad**: "Testing: Test it"

______________________________________________________________________

## Chain Tracking Examples

### Simple Delegation (Main → Developer)

```markdown
[AGENT_CHAIN: main]
[INTENT: WORK]
...
```

### Nested Delegation (Main → Developer → Reviewer)

Developer agent delegates to reviewer:

```markdown
[AGENT_CHAIN: main → developer]
[INTENT: QUESTION]

Review the architecture of extracted procedure before I commit
...
```

### Blocked Delegation (Loop Detection)

Developer tries to delegate back to main:

```markdown
[AGENT_CHAIN: main → developer]
[INTENT: WORK]

Delegate to main...  ❌ BLOCKED! (main is in chain)
```

______________________________________________________________________

## Language-Specific Patterns

### AL Language (Business Central)

```markdown
**Task**:
- Extract procedure from RetailPostRetBET.Codeunit.al
- Use Context.Get*() pattern (no globals)
- Add XML documentation
- Use Labels for all user-facing text
- Set DataClassification for any new fields

**Testing**:
- Compile with alc.exe (zero errors required)
- Run AL Test Tool for RetailPostTestsRetBET
- Verify no LockTable() (use ReadIsolation instead)
```

### Python

```markdown
**Task**:
- Extract function to services/posting.py
- Use dependency injection (no globals)
- Add type hints and docstrings
- Use tr() for all user-facing strings

**Testing**:
- Run pytest tests/test_posting.py
- Verify 100% code coverage for new function
- Run mypy for type checking
```

### C\#

```markdown
**Task**:
- Extract method to PostingService.cs
- Use dependency injection via constructor
- Add XML documentation
- Use IStringLocalizer for user-facing strings

**Testing**:
- Run xUnit tests (PostingServiceTests.cs)
- Verify no compiler warnings
- Run SonarQube analysis
```

______________________________________________________________________

## Agent Delegation Safety Checks

**CRITICAL**: Agents perform FOUR mandatory checks before delegating to prevent infinite loops and wasted work.

### ✅ Check 1: Duplicate Agent in Chain

```yaml
Extract chain: "[AGENT_CHAIN: main → developer → reviewer]"
Target: "reviewer"

if "reviewer" in chain:
    ❌ BLOCKED - Agent already in chain!
```

**Why**: Prevents circular delegation (Main → Dev → Reviewer → Dev ← LOOP!)

### ✅ Check 2: Duplicate/Similar Question (CRITICAL!)

```text
BEFORE delegating, check TWO things:

1. Was this question ALREADY ASKED anywhere in chain?
2. Have I ALREADY ASKED this specific agent this question before?

Examples of SAME/SIMILAR (❌ BLOCK):
  "Can I extract X?" ≈ "Is it safe to extract X?"
  "Should I use Pattern A?" ≈ "Is Pattern A correct?"
  
Examples of DIFFERENT (✅ ALLOW):
  "Can I extract X?" ≠ "Where should I put X after extraction?"
  "Should I use Pattern A?" ≠ "How long will Pattern A take?"

if similar_question_in_chain OR i_already_asked_this_agent:
    ❌ BLOCKED - Use previous answer!
```

**Why**: Prevents:

1. Circular question loops (Main asks Dev "Can I?" → Dev asks Reviewer "Can I?" ← SAME QUESTION!)
1. Re-asking same agent (Dev asks Reviewer → gets answer → asks again ← WASTEFUL!)

**CRITICAL RULE**: Once you've asked Agent X a question and got an answer, you CANNOT ask Agent X the same/similar question again!

### ✅ Check 3: Delegation Budget

```text
Count delegations THIS session:
- WORK intent: MAX 5 delegations per session
- QUESTION intent: MAX 1 delegation per session

if intent == "QUESTION" and delegation_count >= 1:
    ❌ BLOCKED - Questions can only delegate ONCE!
    
if intent == "WORK" and delegation_count >= 5:
    ❌ BLOCKED - Too many delegations (max 5)!
```

**Why**: Prevents runaway delegation chains (agent calls agent calls agent... forever)

### ✅ Check 4: Maximum Chain Depth

```text
Count arrows: "[AGENT_CHAIN: main → dev → reviewer]" = 2 arrows
MAX_DEPTH = 3

if arrow_count >= 3:
    ❌ BLOCKED - Chain too deep!
```

**Why**: Limits nesting to 3 levels (prevents deeply nested complexity)

______________________________________________________________________

## Delegation Decision Matrix

| Scenario                | Intent   | Max Delegations | Example                     |
| ----------------------- | -------- | --------------- | --------------------------- |
| Implement feature       | WORK     | 5               | Extract posting logic       |
| Quick answer            | QUESTION | 1               | Can I safely extract this?  |
| Review code             | QUESTION | 1               | Are there any violations?   |
| Create spec             | WORK     | 5               | Write Phase 4 specification |
| Fix bug                 | WORK     | 5               | Fix compilation error in X  |
| Architecture validation | QUESTION | 1               | Does this follow pattern Y? |

______________________________________________________________________

## Summary

**Good Delegation Prompt Checklist**:

- [ ] AGENT_CHAIN included (loop prevention)
- [ ] INTENT specified (WORK or QUESTION)
- [ ] Clear task title (one sentence)
- [ ] Spec reference with line numbers
- [ ] Current project state (branch, status)
- [ ] Detailed task description
- [ ] Key points highlighted
- [ ] Testing instructions clear
- [ ] Deliverable well-defined
- [ ] Scope limited (what NOT to do)

**Result**: Agent knows exactly what to do, how to test, and what success looks like.

______________________________________________________________________

**For project-specific examples, see**: `SESSION_LOG.md` and relevant files in the `docs/` folder (for example, `docs/pending-updates/` and `docs/test-scenarios/`).
