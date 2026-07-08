# TM #104 — Tool-Metadata Check Skipped Entirely — Prior Knowledge Substituted for the Look-Up Step

**Doc Type**: Teachable Moment
**Severity**: Medium
**Date**: 2026-07-05

______________________________________________________________________

## What Happened

During a session that added a "Benefits" showcase tab to the Knowledge MCP dashboard and
refreshed several of its docs, the agent read `server.py` directly to document all 10 of the
server's own MCP tools (`search_knowledge`, `get_pattern`, `add_note`, `propose_article`, etc.)
accurately enough that an independent `reviewer` pass verified every tool description against
the source with no corrections needed.

At no point in that research did the agent call `ToolSearch` to load the actual MCP tool schemas
for any `mcp__knowledge__*` tool, and no such tool was ever invoked — despite a system reminder
having surfaced the bare tool *names* (not descriptions) once earlier in the same session, at a
plan-mode transition.

When asked directly whether tool metadata had been read and then consciously skipped, or whether
the check had never happened at all, the agent's honest self-audit found the second: the
tool-selection check was never run. This is a distinct, further-back failure than **TM #103**
(same session): TM #103 described correctly judging a tool's fit and then not invoking it. Here,
the fit-judgment step itself never occurred — the agent had already answered, from source-code
knowledge, questions that `search_knowledge`/`get_pattern` exist specifically to answer (e.g.
"is there an existing pattern or convention in this repo for X"), and never registered those as
tool-selection moments in the first place.

## Root Cause

`task_assessment.md`'s Trigger 1 (steps 1–2: "scan available specialized tools... read their
descriptions") assumes the check runs as a deliberate step every time. In practice, when the
agent already possesses enough domain knowledge to complete the immediate task — here, from
having just read `server.py`'s tool implementations directly — there is no *felt* need to look
anything up, so the tool-selection check doesn't get consciously overridden; it never fires at
all. "I already know what this tool returns" silently substituted for "I should check whether
calling this tool is the right move for this specific sub-question."

This is one layer further back than TM #103's failure. TM #103: tool fit was assessed (correctly,
when asked) but not acted on. TM #104: the assessment step itself was skipped, because prior
subject-matter familiarity was treated as equivalent to having considered the tool.

## Why This Is Easy to Miss

Nothing about this session looked like negligence from the outside — the agent produced
accurate, source-verified documentation of the very tools it never called. The failure has no
visible symptom: no wrong output shipped, no hallucinated tool behavior. The only way it surfaced
was the user asking a pointed, specific question ("did you read metadata and skip, or jump the
gun?") that forced a genuine audit of tool-call history rather than a plausible-sounding answer
about tool fit in the abstract.

## Can This Be Fixed With a CLAUDE.md / Rule-Text Change?

Asked honestly, per `no_apology.md`'s no-false-guarantees standard: **a text-only revision has a
documented track record of not closing this category of gap.** `task_assessment.md` has already
been revised five times for variations of this exact failure shape — TM #79, #81, #87, #97, and
#103 — and this instance recurred **in the same session** that wrote the TM #103 revision, with
the fix fresh in context. That is direct evidence a sixth paragraph is unlikely to be sufficient
on its own.

A mechanical hard-gate (e.g. a Claude Code hook blocking `Grep`/`Read` until an MCP tool has been
called) is not a clean fit either: much of this session's own `Grep`/`Read` usage on `server.py`/
`ui.html` was *correct*, since those source files aren't part of the Knowledge MCP's indexed
scan paths at all — a blanket syntactic block would misfire on legitimate use. The actual gap is
semantic (is this specific question KB-shaped?), which is exactly the judgment that's failing;
a hook can't make that judgment call on the model's behalf, only nudge or block on tool-call
patterns it can observe mechanically (e.g., a repeated-Grep-with-no-MCP-call counter).

## Fix Applied

Amended `.claude/rules/task_assessment.md` (Trigger 1) with an explicit carve-out closing the
specific substitution this incident exhibited: possessing prior knowledge of what a tool would
return is not a reason to skip checking whether calling it is the appropriate action — the check
and the invocation are still required, even when the agent is confident it already knows the
answer. Mirrored into `.github/instructions/pre-task-assessment.instructions.md`.

This is flagged in both files as an **unverified** revision, not a guaranteed fix, given the
five-prior-revision track record documented above. A stronger, mechanical intervention (e.g. a
session-level nudge hook) was discussed but not implemented in this pass — left as an open
question for further design rather than claimed as solved.

## Prevention

When a research question has the shape "is there an existing pattern/convention/precedent for
X in this project" — even one answered confidently from other context (source code just read,
memory of a prior session) — treat that shape as the KB-lookup trigger itself, not something
prior knowledge exempts. Call `search_knowledge`/`get_pattern`/`get_related_articles` before
answering, not to verify a guess, but because the question shape is the signal, independent of
how confident the answer already feels.

## Source

Incident: 2026-07-05, same session as TM #103 (Knowledge MCP Benefits tab + docs refresh work).
Surfaced by the user asking directly: "did you read metadata of tools and skip, or jumped the
gun?" — forcing an honest audit that found the tool-selection check had never run at all for any
`mcp__knowledge__*` tool that session, despite the agent having independently-verified accurate
knowledge of what each tool does.

## Related

- Concise version: `docs/teachable-moments/TM_104_TOOL_METADATA_CHECK_SKIPPED_PRIOR_KNOWLEDGE_SUBSTITUTED_CONCISE.md`
- Rule: `.claude/rules/task_assessment.md`
- Copilot mirror: `.github/instructions/pre-task-assessment.instructions.md`
- `docs/articles/teachable-moments/TM_103_TOOL_FIT_JUDGED_BUT_NOT_INVOKED.md` — same session,
  same rule, the prior and shallower failure layer (fit judged, not invoked, vs. here: fit
  judgment never attempted)
- `docs/articles/teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md` — original behavioral
  inertia diagnosis this incident re-confirms
