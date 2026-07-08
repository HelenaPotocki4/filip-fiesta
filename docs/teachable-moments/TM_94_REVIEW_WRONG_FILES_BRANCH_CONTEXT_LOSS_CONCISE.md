# TM #94: Agent Reads Wrong Files During Review — Current Branch Context Lost (June 2026)

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, Code Review, Branch Context, Context Drift, Long Sessions, Anti-Pattern
**Date Added**: 2026-06-28

## What Happened

User asked for a detailed review on `docs/register-binding-combined`. Agent started reading
AI_UPDATE instruction files from PR #537 (a different phase of work, already merged). User
interrupted: "wait, this is not what I wanted."

## Root Cause

Long session context drift: agent pattern-matched to "new files added" (earlier phase) rather
than "what's different on current branch vs main" (active context). The review-mode-selection
rule says "assess the PR content" — the agent skipped the diff check.

## Rule

**Before reading any files for a review, establish ground truth first:**

```bash
git diff origin/main...HEAD --stat
```

Read ONLY the files listed there — not files from earlier session memory.

## Fix

Added ground-truth diff check to `review_mode_selection.md` rule and Copilot mirror.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_94_REVIEW_WRONG_FILES_BRANCH_CONTEXT_LOSS.md`
- 🔗 Rule: `.claude/rules/review_mode_selection.md`
