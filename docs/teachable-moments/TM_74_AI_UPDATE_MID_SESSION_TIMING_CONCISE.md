# TM #74: AI_UPDATE.md Must Be Applied at Session Start, Not Mid-Session

**Doc Type**: Teachable Moment
**Tags**: AI_UPDATE, session-start, instruction-following, template-propagation, Claude, Copilot
**Date Added**: 2026-06-16

## What Happened

A Copilot agent in another project was not following the KB-first response loop (TM #73). The
user asked it to read `AI_UPDATE.md` and apply the v2.17.0 template changes mid-session. The
agent applied the changes correctly but still had to be reminded to run `search_knowledge` and
`sequentialthinking` in that same session.

## Root Cause

Applying `AI_UPDATE.md` mid-session patches files on disk but does not retroactively change the
agent's behavior in the current session. The agent's earlier decisions were already made under
the old context, and the active session does not reload `CLAUDE.md`/`copilot-instructions.md`
after the patch — the agent continues with the behavior pattern established at session open. The
full effect only materializes at the next session start.

## Rule

Apply `AI_UPDATE.md` at the start of a new session, not mid-session: end the current session
(`/shutdown`), start a new one, and the agent reads the updated `CLAUDE.md` fresh at session
open with the new behavioral gates active from turn one. Mid-session application is better than
never (files on disk are correct) but does not fix the current session's behavior — do not expect
self-correction immediately after applying the update. Note also that this gate's reliability
differs by model: Claude's CLAUDE.md stub fires reliably at session start though it fades late-
session, while Copilot's instruction-following for behavioral gates is comparatively weaker.

## Links

- Full article: `docs/articles/teachable-moments/TM_74_AI_UPDATE_MID_SESSION_TIMING.md`
