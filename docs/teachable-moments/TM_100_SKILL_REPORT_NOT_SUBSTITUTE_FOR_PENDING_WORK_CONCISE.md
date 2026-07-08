# TM #100 — A Skill's Own Completion Report Does Not Substitute for `list_pending_work.md` (Concise)

**What happened**: `/housekeeping` merged a small PR and reported its own Step 8 summary as
clean. The assistant used that report to declare "nothing pending" — without separately
walking `list_pending_work.md`'s four sources. `SESSION_LOG.md`'s ACTIVE WORK section actually
listed several open items `/housekeeping` never touches (a manual doc, an orphan-field
analysis phase, a deferred method, an MCP version block). None were surfaced until the user
pushed back.

**Root cause**: scope substitution — a skill's narrow "is my own scope clean?" report was
treated as if it satisfied the broader "what's pending from any source?" check. The two
questions overlap only in the skill's own scope.

**Rule**: A skill's own completion report never substitutes for `list_pending_work.md`'s
check. After any completed unit of work — even one produced by a skill with its own report —
separately walk: open bugs, test checklist, `SESSION_LOG.md` ACTIVE WORK, uncommitted/unpushed
work, and planned specs (`INDEX.md`).

**Full version**: `docs/articles/teachable-moments/TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK.md`
