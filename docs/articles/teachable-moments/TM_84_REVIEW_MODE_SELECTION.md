# TM #84 — Review Mode Selection: Workflow vs. Inline vs. Quick Check

**Doc Type**: Teachable Moment
**Tags**: review, code-review, inline review, workflow review, /review skill, pure-doc PR, review mode, doc-only PR
**Date Added**: 2026-06-26

______________________________________________________________________

## What Happened

PR #317 was a pure-doc PR: one new TM article, one INDEX update, and version file bumps — no
source code changed in any file. The user said:

> "run a last review on changes before merge"

The agent invoked the multi-agent Workflow code-review pipeline, spawning reviewer sub-agents
with a five-category checklist (security, correctness, design, testing, documentation). The user
interrupted before the workflow completed:

> "is workflow review needed?"

The agent confirmed no — inline review was sufficient for a doc-only PR. The user followed up:

> "ok, then why are you suggesting it? There was a note to fix this."

"The note" was an entry in `docs/specs/pending/INDEX.md` (High Priority) that had been logged
but not yet implemented.

The workflow was stopped and inline review was used instead.

______________________________________________________________________

## Root Cause

Three gaps:

**1. No behavioral rule for review mode selection.** Nothing defined when to use workflow review
vs. inline review vs. quick check. The implicit phrasing "run a last review" was treated
identically to an explicit `/review` invocation.

**2. The `/review` SKILL.md is content-unaware and was not the trigger.** `SKILL.md` runs an
inline checklist using `Read Glob Grep Bash` only — it does not spawn sub-agents or invoke the
Workflow pipeline. The incident occurred because the agent reached for the `Workflow` tool
directly, bypassing SKILL.md entirely. No gate existed at the point of that decision. The same
five-category checklist (security, correctness, design, testing, documentation) applies
regardless of PR content, producing no meaningful signal on documentation-only changes.

**3. No cost-benefit check at the trigger point.** The multi-agent workflow is significantly more
expensive and slower than an inline review. For a pure-doc PR the cost is pure overhead with no
benefit — but no gate existed to prevent it from being triggered.

______________________________________________________________________

## Fix

Companion rule: `.claude/rules/review_mode_selection.md`

**Workflow review** = multi-agent code-review pipeline (spawning reviewer sub-agents). Appropriate
for code PRs where security, correctness, and testing checklist items apply.

**Inline review** = read the diff in the current session and apply the review checklist without
spawning sub-agents. Appropriate for pure-doc PRs.

**Decision boundary**:

| Condition                                                     | Mode                                        |
| ------------------------------------------------------------- | ------------------------------------------- |
| Pure-doc PR (only .md, config, static files — no source code) | Inline review                               |
| Code PR (any source file changed)                             | Workflow review                             |
| User says "inline", "review the diff", "look at the diff"     | Inline (overrides content check)            |
| User explicitly invokes `/review`                             | Workflow (always, regardless of PR content) |
| Quick factual check ("is X correct")                          | Quick check — no review mode                |

**Pure-doc definition**: ALL changed files are `.md`, version files (AI_INIT.md, AI_UPDATE.md,
TEMPLATE_CHANGELOG.md), or static config (`.json`, `.yml`, `.yaml`, `.toml` with no executable
logic). Any `.al`, `.cs`, `.py`, `.ts`, `.js`, `.go`, `.ps1`, or other source file → code PR.

When the PR type is ambiguous, ask before defaulting to workflow:

> "This looks like a doc-only PR — inline review or full workflow?"

______________________________________________________________________

## Related

- `.claude/rules/review_mode_selection.md` — companion rule (decision table + pure-doc definition)
- `.claude/skills/review/SKILL.md` — the `/review` skill (inline checklist via `Read Glob Grep Bash`; does not invoke the Workflow pipeline)
- `TM_79_PRE_TASK_ASSESSMENT_GATE.md` — related: behavioral gates that fail to fire at the right moment

______________________________________________________________________

## Source

Observed: 2026-06-26 — PR #317 review mode incident.
Template version: v2.30.0.
