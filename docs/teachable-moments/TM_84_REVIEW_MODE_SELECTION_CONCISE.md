# TM #84: Review Mode Selection — Workflow vs. Inline vs. Quick Check (June 2026)

**Doc Type**: Teachable Moment
**Tags**: review, code-review, inline review, workflow review, /review skill, pure-doc PR, review mode, doc-only PR
**Date Added**: 2026-06-26

## What Happened

PR #317 was a pure-doc PR (one new TM article, an INDEX update, version bumps — no source
code). The user asked to "run a last review on changes before merge." The agent invoked the
multi-agent Workflow code-review pipeline with its full five-category checklist. The user
interrupted mid-run ("is workflow review needed?"), the agent conceded inline review would
have sufficed, and the workflow was stopped in favor of inline review.

## Root Cause

No rule defined when to use workflow vs. inline vs. quick-check review — implicit phrasing
("run a review") was treated the same as an explicit `/review` invocation. The `/review`
SKILL.md itself is content-unaware and wasn't even the trigger; the agent reached for the
Workflow tool directly, with no gate to catch that the five-category checklist produces no
meaningful signal on a documentation-only diff.

## Rule

Pure-doc PRs (only `.md`, version files, or static config with no executable logic) get
inline review; any PR touching source code gets workflow review; explicit `/review` always
runs the workflow pipeline regardless of content; "review the diff" phrasing overrides to
inline. If PR type is ambiguous, ask — don't default to workflow "to be safe."

## Fix

Companion rule: `.claude/rules/review_mode_selection.md`

## Links

- Full article: `docs/articles/teachable-moments/TM_84_REVIEW_MODE_SELECTION.md`
