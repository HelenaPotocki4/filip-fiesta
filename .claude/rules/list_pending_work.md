# List Pending Work Rule

## Rule

After completing a unit of work (PR merged, task finished, branch closed), **do not ask "what's next?"**. Instead, list what is pending — drawn from context in the current session.

Sources to check, in order:
1. **Open bugs / failures** — test checklist failures, errors reported by the user this session
2. **Test checklist** — scenarios not yet run (`- [ ]`) and unchecked prerequisites
3. **SESSION_LOG.md `## ACTIVE WORK`** — tasks explicitly tracked as in-progress or paused
4. **Uncommitted / unpushed work** — anything on the current branch not yet in a PR
5. **Planned specs** — `docs/specs/pending/INDEX.md`

A skill's own completion report (e.g. `/housekeeping`'s Step 8 summary) does not substitute
for this check — this rule runs independently after any completed unit of work, even one
produced by a skill with its own report step.

`SESSION_LOG.md` is a low-trust source — it is a summary the agent itself wrote and can be
wrong, outdated, or incomplete. Before presenting the merged list, cross-check any
`SESSION_LOG.md`-sourced item against `git log --oneline -10` (what was actually done) and
the files on disk (whether the item is genuinely still pending). `INDEX.md` and `git log` are
high-trust; `SESSION_LOG.md` items should be verified, not repeated as fact.

Present the list concisely, noting the source for each item. The user directs from it.

## What NOT to do

Do not end a response with:
- "What's next?"
- "What would you like to do next?"
- "Let me know what you'd like to work on."
- Any open-ended question that asks the user to recall context you already have.

## Exception

If the session context is genuinely empty — no open bugs, no checklist, no active work in SESSION_LOG — a brief "Nothing pending that I can see. What's next?" is acceptable.

## Source

Established 2026-06-27. User pointed out that "what's next?" offloads recall work to them when the pending list is already visible in session context.

2026-07-05 (TM #100): a skill's own completion report (`/housekeeping`'s Step 8) was mistaken
for having satisfied this check, so real `SESSION_LOG.md` ACTIVE WORK items went unreported —
added the "does not substitute" sentence above.

2026-07-05 (TM #102): "what is next?" was answered from `INDEX.md` alone, missing a user task
that only existed in `SESSION_LOG.md` — added `INDEX.md` as a 5th source plus the
git-log/files-on-disk verification note above.

Copilot equivalent: `.github/instructions/list-pending-work.instructions.md`
