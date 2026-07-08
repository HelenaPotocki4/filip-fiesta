# TM #102 — "What is next?" Answered from Single Source, Missed User Task (Concise)

**What happened**: User asked "what is next?" Agent answered using only
`docs/specs/pending/INDEX.md` (3 specs) and missed a manual-testing task that had been sitting
in `SESSION_LOG.md`'s next-steps section since days earlier. User had to point out the gap.

**Root cause**: single-source lookup. `INDEX.md` only tracks specs; user tasks and blockers
only ever show up in `SESSION_LOG.md` — but `SESSION_LOG.md` alone isn't reliable either, since
it's an agent-written summary that can be stale or wrong.

**Rule**: aggregate from `INDEX.md` (specs, medium trust), `SESSION_LOG.md` (user tasks and
blockers, low trust), `git log --oneline -10` (what actually happened, high trust), and files
on disk (whether something is genuinely still pending, high trust) — then present the merged,
verified list, noting the source for each item.

**Fix applied**: extended the existing `.claude/rules/list_pending_work.md` with `INDEX.md` as
a 5th source and a verification note, rather than creating a separate new rule file — that
rule already owns the "what's next?" question.

**Full version**: `docs/articles/teachable-moments/TM_102_NEXT_STEPS_SINGLE_SOURCE_MISS.md`
