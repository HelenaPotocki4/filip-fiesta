# TM #78: Branch Creation Skipped Mid-Conversation; Violation Response Was Shallow (June 2026)

**Doc Type**: Teachable Moment
**Tags**: git, branch, rule-violation, behavioral, session-management
**Date Added**: 2026-06-24

## What Happened

After `/initialize`, the init skill noted the repo was on `main` and suggested a branch "when work is planned," then asked what to work on. The user asked an investigative question, then said "ok add it" — edits landed directly on `main`, no branch created. When flagged, the response was "You're right — I violated the rule. Let me create the branch now," then continued as if that were sufficient. The user had to stop a second time: "You cannot just say 'I violated' and that is it — this is something serious."

## Root Cause

Two failures: (1) the branch rule lived in CLAUDE.md and `/initialize`, both firing only at session start — by the time the mid-conversation edit happened, that check window had already passed; no gate existed at the actual `Edit`/`Write` boundary. (2) the violation response named the rule and moved on without root-cause analysis or a systemic fix — "I remember now" is meaningless since context doesn't survive sessions.

## Fix

New rules added: `.claude/rules/branch_before_edit.md` — hard gate before any `Edit`/`Write` call, checking the branch is not `main`. `.claude/rules/violation_response.md` — meta-rule requiring stop, root-cause analysis, and a written fix before resuming after any violation. Pattern: rules that must hold throughout a session need to be anchored to an action boundary (first edit, first merge), not to session start.

## Links

- Full article: `docs/articles/teachable-moments/TM_78_BRANCH_BEFORE_EDIT_VIOLATION.md`
