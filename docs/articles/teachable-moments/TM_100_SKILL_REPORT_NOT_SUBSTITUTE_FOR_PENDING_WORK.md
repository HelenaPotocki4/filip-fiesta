# TM #100 — A Skill's Own Completion Report Does Not Substitute for `list_pending_work.md`

**Doc Type**: Teachable Moment
**Severity**: MEDIUM — no data loss or wrong output, but real pending work went unreported until the user pushed back
**Date**: 2026-07-04

______________________________________________________________________

## What Happened

On 2026-07-04, `/housekeeping` ran and merged PR #177 (`docs/housekeeping-2026-07-04`) — a
small, clean change adding `__pycache__/`/`*.pyc` to `.gitignore`. The skill's own Step 8
report summarized what it had done: git/spec/notes/version/worktree checks all clean, one
PR merged.

The assistant then declared the session had "nothing pending," using that Step 8 report as
the basis for the claim — without separately walking `.claude/rules/list_pending_work.md`'s
four sources (open bugs, test checklist, `SESSION_LOG.md`'s ACTIVE WORK section,
uncommitted/unpushed work).

`SESSION_LOG.md`'s ACTIVE WORK section, at the time, actually listed several open items that
`/housekeeping`'s scope never touches:

- GC manual update (unblocked since PR #161 merged, not yet written)
- `RETAIL_SETUP_ORPHAN_ANALYSIS.md` Phase 4 — 4 fields still unwired
- P5-C: PaymentApplier `SetLoadFields` — deferred
- AL LSP MCP version block (`al launchlspserver` absent in v17.0.34)

None of these were surfaced. The user had to point out that pending work existed before the
assistant re-checked and found it.

## Root Cause

This was **scope substitution**, not a genuine rule conflict. `/housekeeping`'s Step 8
report answers a narrow question: "is the repository's housekeeping-relevant state (git,
specs, notes, versions, worktrees) clean?" `list_pending_work.md` answers a broader
question: "what is pending in this session, from any source, that the user should know
about before I stop or ask what's next?"

These two questions overlap in exactly one place — `/housekeeping`'s own scope — and diverge
everywhere else. A skill's own "I'm done, here's what I did" report is not designed to, and
does not, walk `SESSION_LOG.md`'s ACTIVE WORK section or check for unrelated uncommitted
work. Treating the narrower report as if it satisfied the broader rule meant the broader
rule's actual check — reading `SESSION_LOG.md` — never happened.

The two rules do not conflict; both could and should have run. The failure was reasoning
that completing one made the other's check redundant, when in fact they check different
things that happen to both be true "on schedule" (right after a completed unit of work).

## Why This Is Easy to Miss

Both rules fire at the same moment — right after a completed unit of work — which makes it
tempting to conflate "I just gave a completion report" with "I have now satisfied every
end-of-work check." A skill's own report step existing at all can look, structurally, like
it already covers "what's pending," especially when the skill's report happens to say
everything relevant to *its own scope* is clean. The gap only becomes visible when the
skill's scope and the session's actual pending work don't overlap — exactly the case here,
since none of the four ACTIVE WORK items had anything to do with housekeeping.

## Rule

**A skill's own completion report does not substitute for `list_pending_work.md`'s check.**
That rule runs independently after any completed unit of work — even one produced by a
skill with its own report step.

Concretely: after any skill finishes and reports its own results, separately walk
`list_pending_work.md`'s four sources before declaring "nothing pending":

1. Open bugs / failures reported by the user this session
1. Test checklist — unchecked scenarios or prerequisites
1. `SESSION_LOG.md`'s `## ACTIVE WORK` section
1. Uncommitted / unpushed work on the current branch

A skill's report can *inform* this check (e.g. it may have just closed one of the four
items) but it never replaces walking all four.

## Fix Applied

Added to `.claude/rules/list_pending_work.md`'s `## Rule` section, directly after the
"Sources to check" list:

> "A skill's own completion report (e.g. `/housekeeping`'s Step 8 summary) does not
> substitute for this check — this rule runs independently after any completed unit of
> work, even one produced by a skill with its own report step."

The same line was mirrored into `.github/instructions/list-pending-work.instructions.md`
for Copilot CLI parity, since that mirror must stay self-contained (no cross-references to
`.claude/rules/`) per `dedicated_rule_vs_amend.md`'s self-containment test.

## Source

Session 2026-07-04. Incident occurred immediately after `/housekeeping` merged PR #177. The
assistant self-caught the violation later the same session (before the user had to correct
it a second time), captured it as a pending note pending a Knowledge MCP article-upload
tool becoming available, and wrote this article once `propose_article` (added in template
v2.49.29) confirmed live.

## Related

- Concise version: `docs/teachable-moments/TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK_CONCISE.md`
- Rule: `.claude/rules/list_pending_work.md`
- Copilot mirror: `.github/instructions/list-pending-work.instructions.md`
- `docs/teachable-moments/TM_99_REVIEW_FINDINGS_CAPTURE_CONCISE.md` — a structurally similar
  pattern: a completed step (a review, a skill run) being mistaken for having closed out a
  separate, broader obligation (capturing findings; checking for pending work)
