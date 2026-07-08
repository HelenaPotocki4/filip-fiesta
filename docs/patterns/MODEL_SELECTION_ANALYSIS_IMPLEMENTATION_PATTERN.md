# Model Selection: Analysis vs Implementation Pattern

**Category**: Best Practice\
**Date Added**: 2026-05-14\
**Status**: Active\
**Tags**: AI Development, Model Selection, Analysis, Implementation, Reasoning, Cost Optimization

______________________________________________________________________

## Overview

Choose the model based on the type of work, not on brand preference alone. Deep analysis usually benefits from the strongest reasoning model, while implementation-heavy loops usually benefit from a balanced or execution-oriented model.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Teams often ask "Which model is best?" as if there is one universal answer. In practice, model choice depends on whether the task is primarily reasoning, execution, or a mixture of both.

### When Does This Problem Occur?

- During architecture or root-cause analysis
- When moving from analysis into implementation
- When choosing a model override for delegated work
- When trying to reduce cost without losing quality

### Impact

Using an execution-oriented model for ambiguous analysis can miss subtle trade-offs. Using a premium reasoning model for routine implementation can slow down delivery and waste budget.

______________________________________________________________________

## Solution

### Approach

Match model strength to the dominant task shape:

- **Deep analysis** → strongest reasoning model
- **Analysis + implementation loop** → balanced model
- **Implementation from clear instructions/spec** → execution-oriented model

### Decision Matrix

| Task Shape                                  | Best Default             | Why                                                          |
| ------------------------------------------- | ------------------------ | ------------------------------------------------------------ |
| Architecture, deep debugging, subtle review | Premium reasoning model  | Handles ambiguity, trade-offs, and multi-step inference best |
| Mixed reasoning + coding + iteration        | Balanced model           | Strong enough to reason, fast enough to implement            |
| Clear implementation from spec              | Execution-oriented model | Good enough for mechanical work, faster and cheaper          |
| Surgical edits with exact instructions      | Execution-oriented model | Reasoning burden is low                                      |
| Unclear problem with high consequence       | Premium reasoning model  | Better at problem framing before action                      |

### Key Rule

**Use the strongest model to decide _what_ to do, then use a cheaper/faster model to do clearly specified work.**

That bridge is usually one of:

- a specification
- a reviewed task breakdown
- exact file/symbol targets
- explicit acceptance criteria

### Practical Ranking

For **pure analysis quality**:

```text
premium reasoning > balanced > execution-oriented
```

For **implementation-heavy repo work**:

```text
balanced >= execution-oriented > premium reasoning
```

The exact brand/model names will change over time; the selection pattern stays the same.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- ✅ Choosing a model for codebase analysis
- ✅ Selecting a model override for delegated work
- ✅ Deciding whether to separate spec-writing from implementation
- ✅ Explaining why one model is better for reasoning and another for execution

### When NOT to Apply This Knowledge

- ❌ When a platform only offers one model
- ❌ When the task is trivial enough that model choice does not matter
- ❌ When the real bottleneck is missing requirements, not model capability

______________________________________________________________________

## Related Knowledge

- [agents/MODEL_SELECTION_FOR_DELEGATION.md](agents/MODEL_SELECTION_FOR_DELEGATION.md)
- [THOROUGHNESS_DECISION_FRAMEWORK.md](THOROUGHNESS_DECISION_FRAMEWORK.md)
- [AI_SHORTCUT_PREVENTION_TODO_ELIMINATION.md](AI_SHORTCUT_PREVENTION_TODO_ELIMINATION.md)

______________________________________________________________________

## Notes

- "Best for analysis" and "best for implementation" are often different answers.
- A balanced model is usually the safest default if one model must do both.
- Premium reasoning models are most valuable when ambiguity is still high.
