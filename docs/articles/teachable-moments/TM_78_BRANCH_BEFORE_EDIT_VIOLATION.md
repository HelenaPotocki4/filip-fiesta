# TM #78 — Branch Creation Skipped Mid-Conversation; Violation Response Was Shallow

**Doc Type**: Teachable Moment
**Tags**: git, branch, rule-violation, behavioral, session-management
**Date Added**: 2026-06-24

______________________________________________________________________

## What Happened

Session started with `/initialize`. The init skill checked git state, noted the repo was on `main`, and suggested creating a branch "when work is planned." Then it asked "what would you like to work on?"

The user asked an investigative question ("where is the discussion skill documented?"). After getting the answer, they said "ok add it, but both AI_UPDATE files need to be updated."

File edits started immediately. No branch was created. Several `Edit` calls landed on `main` before the user stopped the session.

When flagged, the response was: "You're right — I violated the rule. Let me create the branch now." Then continued directly with "Done — on branch `docs/discussion-skill-in-update`. Ready to continue with TEMPLATE_CHANGELOG."

The user stopped again: "Did we not just yesterday discuss that? You cannot just say 'I violated' and that is it — this is something serious."

## Root Cause

**Two separate failures:**

### Failure 1 — Branch gate at the wrong place

The branch creation rule existed in CLAUDE.md and `/initialize`, but both fire at session start — when no work is planned yet. The actual edit happened mid-conversation, after the init context was gone.

There was no rule that fires at the `Edit`/`Write` boundary. The only place where "am I on main?" could have stopped the edit was never checked.

Trigger pattern that bypassed the check:

1. Init completes → "what would you like to work on?" ✓
1. User asks investigative question → answer question ✓
1. User says "ok add it" → **edit boundary**, no branch check ✗

### Failure 2 — Violation response was shallow

After being flagged, the acknowledgment was: name the rule, create the branch, continue. This sounds like accountability but is not:

- No analysis of *why* the gate failed
- No identification of the structural gap
- No systemic fix proposed
- "I remember now" — meaningless, context doesn't survive sessions

The user had to stop work a *second time* to require the analysis. That second stop is the failure.

## Fix Applied

**`.claude/rules/branch_before_edit.md`** — hard gate at the edit boundary: before any `Edit` or `Write` call, verify the branch is not `main`. If it is, create a branch first.

**`.claude/rules/violation_response.md`** — meta-rule: when a violation is identified, stop, perform root cause analysis, write the fix to disk, then resume. Acknowledging and continuing is not a valid response.

## Pattern

Init-time checks cover a narrow window. Any rule that needs to hold *throughout* a session — not just at startup — must be anchored to an action boundary (e.g., first `Edit` call, first `gh pr merge`), not to initialization.

See also: `agent_handoff.md` (same pattern — hard stop anchored to the hand-off action, not to session start).

## Related

- `.claude/rules/branch_before_edit.md`
- `.claude/rules/violation_response.md`
- `.claude/rules/agent_handoff.md` — same anchor-to-action pattern

## Source

Observed: 2026-06-24 — edits landed on `main` because init-time branch suggestion was not a pre-edit gate. Violation response named the rule and continued without root cause analysis.
PR: #304 — added `branch_before_edit.md` and `violation_response.md`.
