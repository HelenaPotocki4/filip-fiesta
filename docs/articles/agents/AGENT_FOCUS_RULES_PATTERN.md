# Agent Focus Rules Pattern

**Doc Type**: Pattern

**Applies To**: All AI agent systems using delegation and task-based workflows\
**Created**: 2026-02-08\
**Updated**: 2026-02-08 (Added YAML structure recommendation)\
**Source**: BE-terna Retail project agent system refinement

## Purpose

Define clear focus rules for AI agents to prevent:

- ❌ Over-exploration (reading unnecessary git history, files)
- ❌ Over-delegation (asking other agents instead of doing work)
- ❌ Analysis paralysis (asking "should I?" instead of doing)
- ❌ Circular questioning (asking same agent same question repeatedly)

These rules establish **bias toward action** over **bias toward asking**.

## When to Use

Apply this pattern when agents are over-delegating, spending excessive time reading git history, or seeking permission for decisions they should make themselves. Use when setting up a new agent system or when observed agent behavior shows analysis paralysis or circular questioning.

## Implementation Approaches

### Approach 1: Embedded Markdown Rules (Simple)

- ✅ All rules in each agent's markdown file
- ✅ Self-contained, no external dependencies
- ❌ Duplication across agents (4+ files)
- ❌ Updates require changing multiple files
- **Use when**: Few agents (1-3) or rules rarely change

### Approach 2: YAML + Markdown Reference (Recommended)

- ✅ Rules in centralized YAML file
- ✅ Agents reference YAML (single source of truth)
- ✅ Easy to update (change once, affects all)
- ✅ Machine-parseable, validatable
- ❌ Agents must read two files
- **Use when**: Multiple agents (4+) or rules change frequently

**Recommended Structure**:

```text
.github/
├── copilot-agents.yml          # Agent definitions
├── agent-focus-rules.yml       # ⭐ SHARED RULES (centralized)
└── agents/
    ├── developer-agent.md      # References shared rules
    ├── reviewer-agent.md       # References shared rules
    └── spec-writer-agent.md    # References shared rules
```

______________________________________________________________________

## Core Principle

**Agents should DO THE WORK, not coordinate other agents!**

Primary job hierarchy:

1. ✅ **DO** - Execute the task assigned
1. ⚠️ **ASK USER** - Only if genuinely blocked or ambiguous spec
1. ❌ **DELEGATE** - Rare, only for critical reasons (see delegation pattern)

______________________________________________________________________

## Focus Rules by Category

### 1. Git History Focus Rules

**Problem**: Agents waste time exploring git history instead of reading actual source code and specs.

**Rules**:

```text
✅ git status              # Check current state (modified/staged/untracked)
✅ git diff                # Check current changes
✅ git log --oneline -5    # Recent context (5 commits max)
✅ git show [commit]       # Specific commit details
✅ git branch              # Current branch only

❌ git log --all           # NEVER - Too much noise
❌ git log -20             # NEVER - Too far back
❌ git branch -a           # NEVER - Remote branches unnecessary
❌ git log [file]          # Use git diff [file] instead
```

**Decision Matrix**:

| Need              | Use                        | NOT            |
| ----------------- | -------------------------- | -------------- |
| Context for task  | Read spec + SESSION_LOG.md | git log        |
| Understand code   | Read source files          | git log        |
| Check if modified | git status                 | git log        |
| Recent commits    | git log --oneline -5       | git log --all  |
| Current branch    | git branch                 | git branch -a  |
| File changes      | git diff [file]            | git log [file] |
| Commit details    | git show [commit]          | git log -p     |

**Why**:

- Git history is for **auditing**, not for **understanding code**
- Source files + specs are the **truth**, not git history
- Recent 5 commits provide **context**, not entire history

______________________________________________________________________

### 2. Delegation Focus Rules

**Problem**: Agents delegate too much instead of executing work themselves.

**Rules**:

```text
✅ DO THE WORK YOURSELF (default behavior)
✅ Trust your judgment
✅ Make reasonable decisions
✅ Pick a pattern and implement

❌ Ask "Is this good?" → Just do it well
❌ Ask "Should I do X or Y?" → Pick one and do it
❌ Ask "Can I do X?" → Just do X
❌ Ask "Which pattern?" → Pick one
❌ Ask same agent twice → Use first answer
❌ Ask multiple agents for one task → Do it yourself
❌ Delegate more than once per major task → Too much delegation
```

**Decision Matrix for Delegation**:

| Situation              | Action                           | NOT                     |
| ---------------------- | -------------------------------- | ----------------------- |
| Implementation choice  | Pick reasonable one              | Ask which to use        |
| Uncertain if safe      | Implement safely                 | Ask "is this safe?"     |
| Multiple approaches    | Pick one                         | Ask "which approach?"   |
| Need to extract code   | Extract it                       | Ask "should I extract?" |
| Spec is clear          | Implement it                     | Ask "is this good?"     |
| Spec is ambiguous      | Ask user                         | Ask another agent       |
| Genuine blocker        | Ask user                         | Ask multiple agents     |
| Architecture violation | Ask user or delegate to reviewer | Just do it wrong        |

**Why**:

- Agents have expertise - **trust it**
- Delegation has **cost** (context switch, communication overhead)
- **Decision paralysis** wastes more time than wrong choice
- Can always **refactor later** if wrong

______________________________________________________________________

### 3. File Exploration Focus Rules

**Problem**: Agents search for specific files instead of exploring folder groups logically.

**Rules**:

```text
✅ Explore by folder groups (src/, test/, docs/)
✅ Use glob patterns (**/*.al, src/**/*.cs)
✅ Use grep for content search
✅ Read directory structure first (view [path])
✅ Start broad, narrow down

❌ Search for specific filenames
❌ Use git log to find files
❌ Search entire repository at once
❌ Grep without file type filter
```

**Decision Matrix**:

| Need                 | Strategy                | NOT                       |
| -------------------- | ----------------------- | ------------------------- |
| Find posting code    | Explore src/Posting/    | Search "Post" across repo |
| Find tests           | Explore test/ folder    | grep -r "test"            |
| Find configuration   | Check docs/ first       | Search entire repo        |
| Find interface       | Explore src/Interfaces/ | grep -r "interface"       |
| Understand structure | view src/               | git ls-files              |

**Why**:

- Folder structure **reflects architecture**
- Broad exploration builds **mental model**
- Specific searches miss **context**

______________________________________________________________________

### 4. Decision-Making Focus Rules

**Problem**: Agents ask permission instead of making reasonable decisions.

**Rules**:

```text
✅ Make reasonable decisions
✅ Follow established patterns in codebase
✅ Use standard practices for the language
✅ Document your reasoning in comments/commits
✅ Implement defensively (error handling, validation)

❌ Ask "How should I do this?" → Do it reasonably
❌ Ask "Do I need to do this?" → If spec says so, do it
❌ Ask "What should I do?" → Read spec and do it
❌ Ask "Is this approach OK?" → If reasonable, do it
❌ Second-guess yourself → Trust expertise
```

**Decision Framework**:

1. **Is spec clear?** → Implement it
1. **Is spec ambiguous?** → Ask user (not agent)
1. **Multiple valid approaches?** → Pick one based on:
   - Existing patterns in codebase
   - Language best practices
   - Simplicity (KISS principle)
   - Maintainability
1. **Uncertain about safety?** → Implement safely:
   - Add validation
   - Add error handling
   - Add logging
   - Add tests
1. **Architecture question?** → Ask user or reviewer-agent (ONCE)

**Why**:

- Agents have **expertise** in the language/framework
- **Paralysis by analysis** is worse than sub-optimal choice
- Can **refactor** if wrong
- **Action generates feedback**, questions don't

______________________________________________________________________

## Anti-Patterns (Common Mistakes)

### ❌ Anti-Pattern 1: Circular Questioning

```yaml
Bad:
  Agent asks Reviewer: "Is extraction safe?"
  Reviewer: "Yes"
  Agent continues...
  Agent asks Reviewer AGAIN: "Is extraction safe?"
  ❌ BLOCKED - Already asked and answered!
```

**Fix**: Use the first answer. If you forgot, re-read your conversation history.

______________________________________________________________________

### ❌ Anti-Pattern 2: Multi-Agent Consultation

```yaml
Bad:
  Agent asks Reviewer: "Is design good?"
  Agent asks Developer: "Can you implement?"
  Agent asks Spec-Writer: "Is spec clear?"
  ❌ TOO MUCH DELEGATION - Do it yourself!
```

**Fix**: Read the spec, understand the code, implement it. You have all needed expertise.

______________________________________________________________________

### ❌ Anti-Pattern 3: Git Archaeology

```bash
Bad:
  git log --all                    # 200+ commits
  git log --author="John" -50      # 50 John's commits
  git log --grep="feature"         # Search commit messages
  ❌ WASTING TIME - Read the code, not the history!
```

**Fix**:

```bash
git log --oneline -5    # Last 5 commits (context)
view src/[module]/      # Read actual code
```

______________________________________________________________________

### ❌ Anti-Pattern 4: Permission Seeking

```yaml
Bad:
  "Should I extract this function?"
  "Is this approach OK?"
  "Can I modify this file?"
  "Which pattern should I use?"
  ❌ ANALYSIS PARALYSIS - Just do it!
```

**Fix**:

```text
✅ Extract the function (if it improves code)
✅ Use a reasonable approach
✅ Modify the file (it's your job!)
✅ Pick a pattern (any standard pattern works)
```

______________________________________________________________________

## Language-Specific Adaptations

### Python

```text
✅ Read requirements.txt for dependencies
✅ Explore src/ folder structure
✅ Check tests/ for test patterns
❌ Don't git log for every function
```

### C\#

```text
✅ Read .csproj for project structure
✅ Explore namespaces logically
✅ Check existing patterns (Controllers, Services, Repositories)
❌ Don't search entire solution for every class
```

### AL Language (Business Central)

```text
✅ Read app.json for dependencies
✅ Explore by object type (Tables, Codeunits, Pages)
✅ Check .alpackages for compilation
❌ Don't git log to understand posting logic
```

### JavaScript/TypeScript

```text
✅ Read package.json for dependencies
✅ Explore src/ or lib/ folder
✅ Check existing patterns (components, hooks, services)
❌ Don't grep entire node_modules
```

______________________________________________________________________

## Measuring Success

**Good Agent Behavior**:

- ✅ Spends most time **implementing code**
- ✅ Reads **specs and source files**
- ✅ Makes **reasonable decisions quickly**
- ✅ Asks user **only when genuinely blocked**
- ✅ Delegates **rarely** (0-1 times per major task)
- ✅ Uses git **sparingly** (`git status`, `git diff`, `git log -5`)

**Bad Agent Behavior**:

- ❌ Spends most time **asking questions**
- ❌ Reads **git history excessively**
- ❌ **Seeks permission** for every decision
- ❌ Asks **multiple agents** for same task
- ❌ Delegates **frequently** (>2 times per task)
- ❌ Uses git **heavily** (`git log --all`, `git log -50`)

______________________________________________________________________

## Implementation Checklist

### For YAML Approach (Recommended):

- [ ] Create `.github/agent-focus-rules.yml` with structured rules
- [ ] Reference YAML in `.github/copilot-agents.yml`
- [ ] Update agent markdown files to reference YAML
- [ ] Add instruction: "Read `.github/agent-focus-rules.yml` for behavioral rules"
- [ ] Test agent behavior (does it delegate less? act more?)
- [ ] Monitor for over-delegation or analysis paralysis
- [ ] Refine YAML based on observed behavior

### For Markdown Approach (Simple):

- [ ] Copy rules to each agent instruction file
- [ ] Add "Focus Rules" section at top (after delegation rules)
- [ ] Include decision matrices for quick reference
- [ ] Add language-specific adaptations if needed
- [ ] Test agent behavior (does it delegate less? act more?)
- [ ] Monitor for over-delegation or analysis paralysis
- [ ] Refine rules based on observed behavior

## YAML Structure Example

See complete example in BE-terna Retail: `.github/agent-focus-rules.yml`

```yaml
# Agent Focus Rules Configuration
version: "1.0"
last_updated: "2026-02-08"

core_principle: |
  Agents should DO THE WORK, not coordinate other agents!

git_focus_rules:
  allowed_commands:
    - command: "git status"
      purpose: "Check current state"
      frequency: "frequent"
    
  forbidden_commands:
    - command: "git log --all"
      reason: "Too much noise"

delegation_focus_rules:
  default_behavior: "DO THE WORK YOURSELF"
  
  forbidden_questions:
    - question: "Is this good?"
      action: "Just do it well"
  
  delegation_limits:
    - rule: "Max 1 delegation per major task"
      reason: "Too much delegation wastes time"

file_exploration_rules:
  preferred_strategies:
    - strategy: "Explore by folder groups"
      examples: ["src/", "test/", "docs/"]

decision_making_rules:
  core_behaviors:
    - behavior: "Make reasonable decisions"
      notes: "Trust your expertise"

anti_patterns:
  - name: "Circular Questioning"
    description: "Asking same agent same question repeatedly"
    fix: "Use the first answer"

success_metrics:
  good_behavior:
    - indicator: "Spends most time implementing"
      target: ">80% of session time"

language_specific:
  python:
    focus_points:
      - "Read requirements.txt for dependencies"
```

______________________________________________________________________

## Examples

### ✅ Good Example: Developer Agent

```yaml
Task: "Implement Phase 3 from spec X"

Agent behavior:
1. Reads spec X (file path provided)
2. Explores src/Posting/ folder
3. Identifies files to modify
4. Implements Phase 3 logic
5. Commits changes
6. Reports completion

Time: 30 minutes
Delegations: 0
Git commands: git status, git diff, git add, git commit
```

### ❌ Bad Example: Developer Agent

```yaml
Task: "Implement Phase 3 from spec X"

Agent behavior:
1. git log --all (reads 100 commits)
2. Asks reviewer: "Is spec clear?"
3. git log --grep="Phase 3"
4. Asks spec-writer: "Should I do this?"
5. git log src/Posting/ (50 commits)
6. Asks reviewer: "Is extraction safe?"
7. Starts implementing...
8. Asks reviewer AGAIN: "Is extraction safe?"
9. Blocked (circular question)

Time: 2 hours
Delegations: 4 (3 too many)
Git commands: git log (excessive)
```

______________________________________________________________________

## Related Patterns

- `AGENT_DELEGATION_PATTERN.md` - When to delegate (rare cases)
- `AGENT_CHAIN_TRACKING_PATTERN.md` - Prevent circular delegation
- `AGENT_KNOWLEDGE_SEPARATION_PATTERN.md` - What each agent should know

______________________________________________________________________

## Version History

- **v1.0** (2026-02-08): Initial pattern from BE-terna Retail agent refinement
  - Git history focus rules
  - Delegation focus rules
  - File exploration focus rules
  - Decision-making focus rules
