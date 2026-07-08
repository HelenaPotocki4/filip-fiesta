# TM #94: Agent Reads Wrong Files During Review — Current Branch Context Lost

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, Code Review, Branch Context, Context Drift, Long Sessions, Anti-Pattern
**Date Added**: 2026-06-28

______________________________________________________________________

## What Happened

On branch `docs/register-binding-combined`, the user asked:

> "run a reviewer on changes, make it a detailed one"

The agent started reading:

- `cross-repo-guard.instructions.md`
- `dedicated-rule-vs-amend.instructions.md`
- `review-mode-selection.instructions.md`
- `pre-task-assessment.instructions.md`

These are AI_UPDATE instruction files from PR #537 — a completely different set of changes
that had already been merged to main earlier in the session.

The correct files to read were the register-binding branch changes vs main:

- `FEATURE_REGISTER_BINDING_GAPS_SPEC.md`
- `pos-register-binding/MANUAL.md`
- `sandbox-deployment/MANUAL.md`
- `INDEX.md`

The user interrupted: "wait, this is not what I wanted."

______________________________________________________________________

## Root Cause

In long sessions with multiple phases of work, the agent's mental model of "what we're working
on" can drift. The session had two major phases:

1. AI_UPDATE — new instruction files added, PR #537 merged
1. Register binding cleanup — `docs/register-binding-combined` branch

When asked to review, the agent pattern-matched to "new files we added" (phase 1) instead of
"what's different on the current branch vs main" (phase 2 — the active context).

The `review-mode-selection` rule says: "assess the PR content." The agent skipped this step
and jumped to reading files from memory of earlier work.

______________________________________________________________________

## Rule

**Before reading any files for a review, first establish ground truth:**

```bash
git diff origin/main...HEAD --stat
```

Read the stat output. The files listed there — and only those files — are what the review
covers. Do not read files from memory of what was worked on earlier in the session.

This check must run before any file reads, regardless of what the agent remembers working on.

______________________________________________________________________

## Solution — Corrected Workflow

```text
User: "run a reviewer on changes"
→ git diff origin/main...HEAD --stat          ← establish what changed
→ read ONLY the files listed there            ← not files from earlier session memory
→ run review checklist on those changes       ← grounded in actual diff
```

______________________________________________________________________

## Why This Is a Systematic Risk in Long Sessions

Each phase of a long session leaves residual "salience" — the most recently discussed files
feel like the active context even after the task has shifted. When a new request arrives,
the agent pulls from the most salient recent memory rather than running a fresh ground-truth
check.

The fix is the same as the hallucination guardrail: **verify before acting**. For reviews,
verification means running `git diff --stat` first, always, regardless of what was worked on
earlier.

______________________________________________________________________

## Source

2026-06-28 session — combined branch `docs/register-binding-combined` review started by
reading AI_UPDATE instruction files (from PR #537, already merged) instead of the branch's
actual diff vs main.
