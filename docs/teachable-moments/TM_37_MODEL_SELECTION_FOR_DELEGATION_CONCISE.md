# TM #37: Use Cheaper Models for Implementation, Premium for Thinking

**Date**: 2026-03-21
**Category**: Cost Optimization / Delegation
**Impact**: 5-10x token savings on implementation tasks

______________________________________________________________________

## Problem

All delegated tasks used the same expensive model (opus/sonnet) regardless of complexity. Surgical fixes with exact code snippets consumed the same tokens as complex architecture decisions.

## Root Cause

No model selection strategy. Default model used for everything — no distinction between "thinking" tasks and "execution" tasks.

## Solution

Match model cost to task type. Specs are the bridge:

```
opus/sonnet THINKS → writes spec → haiku/gpt-4.1 EXECUTES from spec
    $$$                                    $
```

**Decision Rule**:

- Does the task require **reasoning** (trade-offs, analysis, design)? → Premium model
- Does the task have **exact instructions** (file paths, line numbers, code)? → Cheap model
- Unsure? → Check the Spec Quality Checklist below

## Model Tiers

| Tier           | Models                        | Use For                                           |
| -------------- | ----------------------------- | ------------------------------------------------- |
| **Premium**    | `claude-opus-4.6`             | Specs, reviews, architecture, root cause analysis |
| **Standard**   | `claude-sonnet-4`             | Mixed reasoning + coding, moderate complexity     |
| **Fast/Cheap** | `claude-haiku-4.5`, `gpt-4.1` | Implementation from spec, surgical fixes, docs    |

## Spec Quality = Delegation Cost

A well-specified task lets a cheap model succeed:

- ✅ Exact file paths → haiku can find them
- ✅ Line numbers → haiku knows where to edit
- ✅ Before/after code → haiku copies it
- ✅ No decisions left → haiku doesn't need to reason

Missing any of these? → Use a smarter model or fill gaps first.

## Rules

✅ **DO**:

- Default to cheapest viable model for implementation
- Write detailed specs (line numbers, code snippets) to enable cheap delegation
- Use premium for code review and spec creation
- Suggest model choice to user when delegating

❌ **DON'T**:

- Use opus for mechanical code changes
- Use haiku for architecture decisions or vague prompts
- Forget the `model` parameter exists on `task()`

## Applicability

**Agnostic** — applies to any project using Copilot CLI task delegation.

See: `.github/Agnostic Instructions/MODEL_SELECTION_FOR_DELEGATION.md`
