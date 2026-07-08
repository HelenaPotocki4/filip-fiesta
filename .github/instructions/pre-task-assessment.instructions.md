---
applyTo: "**"
---

# Pre-Task Assessment Gate

## Rule

Before starting any non-trivial task, stop and run this check — at task start, not after
you are already doing inline work.

### Trigger 1: Pre-Task Check (fires at task start)

1. **Scan available specialized tools** — check what tools, extensions, and MCPs are available
2. **Read their descriptions** — identify if any tool is designed for this type of operation.
   **Already knowing what a tool would probably return is not a reason to skip this step.** A
   question shaped like "is there an existing pattern/convention/precedent for X in this
   project" is the trigger for a KB-lookup tool regardless of how confident the answer already
   feels from other context. See TM #104. *(Flagged as an unverified revision, not a guaranteed
   fix — see TM #104's own honest assessment of this rule's track record.)*
3. **Try the matching tool first** — fall back to inline work (grep, raw file reads) only if no specialized tool fits or it doesn't help
4. **For complex or multi-step work** — use structured reasoning (sequentialthinking or
   equivalent) before forming a plan. **Judging that the tool fits is not the same as invoking
   it.** If asked afterward whether structured reasoning would have applied and the honest
   answer is yes, that is the gate failing, not a retrospective observation — the rule is
   satisfied only by the tool call itself, never by an internal judgment that it would have
   been appropriate. See TM #103.

**For implementation and design tasks**: multiple tool categories may apply simultaneously.
Tools described as "search or retrieve patterns, articles, or knowledge" answer a different
question than tools described as "find or navigate code symbols, references, or definitions."
Both categories should be consulted. Running one does not substitute for the other.
Read all descriptions — apply any that address a distinct aspect of the task.

This check is tool-agnostic. When new tools are added, their descriptions tell you when to use them — no rule update needed.

A task is trivial (skip the gate) only for: **single-line/typo changes** or **direct one-sentence factual answers**. Everything else — code investigation, discovery, implementation, multi-file work — hits the gate.

Tasks described in SESSION_LOG.md, a session summary, or a compaction note are **not** trivial — the gate fires regardless of how well the agent already knows the task. See TM #97.

### Plan agent vs. plan mode

| Condition | Action |
|-----------|--------|
| Plan needs session context — investigation already done in this session | Use plan mode — same context window, no author-bias loss |
| Plan needs independent perspective — fresh eyes, no author bias | Use Plan agent — blank context, returns unbiased breakdown |

Plan mode is correct for: "I've already investigated files X, Y, Z — now plan the change."
Plan agent is correct for: "I want an independent assessment of this system before I've formed a view."

### Trigger 2: Mid-Task Escalation (fires when complexity grows)

If a task assessed as "quick" hits unexpected complexity (something not understood, more
than ~3 files involved, unexpected dependencies):
→ STOP. The task is no longer quick. Re-run the pre-task check before continuing.

## Why

Three documented failures (TM #73, #75, #79) all tried text-based fixes that didn't intercept
the actual moment of reaching for inline tools. The root cause was behavioral inertia — inline
tools have zero friction; specialized tools require a conscious choice. Reading tool descriptions
at task start creates that conscious moment without requiring specific tool names. See TM #81.

## Source

TM #79 — June 2026. Revised via TM #81 — June 2026 (description-based routing). Revised via
TM #87 — June 2026 (KB lookup and code navigation are complementary; both categories apply to
implementation tasks). Revised via TM #97 — June 2026 (session summary descriptions do not
bypass the gate). Revised via TM #103 — 2026-07-05 (recognizing that structured reasoning fits
a task is not the same as invoking it — internal reasoning was substituted for the tool call it
names). Revised via TM #104 — 2026-07-05, same session as TM #103 (the tool-selection check
itself was skipped entirely, not overridden — prior subject-matter knowledge substituted for
even considering whether a KB-lookup tool applied). TM #104 notes this rule has now been
revised five times for variations of this same category and the failure recurred within the
very session that added the #103 revision — treat further text-only revisions with
corresponding skepticism, not as a closed loop.
See also: `.github/instructions/task-start-docs-scan.instructions.md` for the companion docs-scan gate.
Claude Code equivalent: `.claude/rules/task_assessment.md` — keep in sync.
