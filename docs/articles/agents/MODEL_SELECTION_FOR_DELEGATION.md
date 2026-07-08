# Model Selection for Agent Delegation

**Doc Type**: Knowledge

**Applies to**: Any project using Copilot CLI `task()` with model override
**Principle**: Expensive models think, cheap models execute

______________________________________________________________________

## The Pattern

Match model cost to task complexity:

```text
Thinking / Design / Review  →  Premium model (opus)
Mixed reasoning + coding    →  Standard model (sonnet)  
Execution from clear spec   →  Fast/cheap model (haiku, gpt-4.1)
```

## Decision Matrix

| Task Type                       | Recommended Model | Why                                                |
| ------------------------------- | ----------------- | -------------------------------------------------- |
| **Spec creation**               | opus / sonnet     | Needs architecture reasoning, trade-off analysis   |
| **Code review**                 | opus / sonnet     | Must understand intent, find subtle bugs           |
| **Architecture decisions**      | opus              | Complex trade-offs, system-wide impact             |
| **Root cause analysis**         | opus / sonnet     | Requires deep investigation                        |
| **Implementation from spec**    | haiku / gpt-4.1   | Spec provides exact code, just follow instructions |
| **Surgical bug fixes**          | haiku / gpt-4.1   | Line numbers + fix code given, mechanical work     |
| **Refactoring (pattern-based)** | haiku / sonnet    | Repetitive transformations, clear pattern          |
| **Test writing from examples**  | haiku / sonnet    | Follow existing test patterns                      |
| **Documentation updates**       | haiku / gpt-4.1   | Straightforward content changes                    |

## Usage

```python
# Spec creation — needs reasoning
task(agent_type='code-review', model='claude-opus-4.6',
     prompt='Analyze codebase and create spec for...')

# Code review — needs understanding  
task(agent_type='code-review', model='claude-sonnet-4',
     prompt='Review these changes for bugs...')

# Implementation — spec provides all details
task(agent_type='developer-agent', model='claude-haiku-4.5',
     prompt='Implement from spec at docs/pending-updates/FEATURE_X_SPEC.md...')

# Surgical fixes — exact code given
task(agent_type='developer-agent', model='gpt-4.1',
     prompt='Change line 42 from X to Y...')
```

## Key Insight

The **spec is the bridge** between expensive and cheap:

```text
opus creates spec (thinks)  →  spec file  →  haiku implements (executes)
         $$$                                        $
```

A well-written spec (exact file paths, line numbers, code snippets) lets a cheap
model do the mechanical work. A vague spec forces an expensive model to reason
about what to do — defeating the cost savings.

## Spec Quality Checklist (for cheap model delegation)

A spec is "cheap-model ready" when it has:

- [ ] Exact file paths
- [ ] Line numbers or symbol names
- [ ] Before/after code snippets
- [ ] Clear acceptance criteria
- [ ] No ambiguous decisions left

If any of these are missing → use a smarter model or fill gaps first.

## Available Models (as of 2026-03)

**Premium** (deep reasoning): `claude-opus-4.6`, `claude-opus-4.5`
**Standard** (balanced): `claude-sonnet-4.6`, `claude-sonnet-4`, `gpt-5.1`
**Fast/Cheap** (execution): `claude-haiku-4.5`, `gpt-4.1`, `gpt-5-mini`
