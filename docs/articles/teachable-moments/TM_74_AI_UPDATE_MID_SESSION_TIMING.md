# TM #74 — AI_UPDATE.md Must Be Applied at Session Start, Not Mid-Session

**Doc Type**: Teachable Moment
**Tags**: AI_UPDATE, session-start, instruction-following, template-propagation, Claude, Copilot
**Date Added**: 2026-06-16

______________________________________________________________________

## What Happened

A Copilot agent in another project was not following the KB-first response loop (TM #73). The user asked it to read `AI_UPDATE.md` and apply the v2.17.0 template changes (KB-first SOP stub in CLAUDE.md / copilot-instructions.md). The agent read the file and applied the changes — but then still had to be reminded to run `search_knowledge` and `sequentialthinking` in the same session.

______________________________________________________________________

## Root Cause

Applying AI_UPDATE.md mid-session patches the files on disk but does NOT retroactively change the agent's behavior in the current session.

By the time the update was applied, the session was already underway. The agent's earlier decisions — using Explore agents instead of Serena, skipping KB-first — were already made under the old context. The CLAUDE.md or copilot-instructions.md stub now exists on disk, but the active session context does not reload those files. The agent continues with the behavior pattern it established at session open.

The full effect of an AI_UPDATE only materialises at the **next session start**, when the updated CLAUDE.md is loaded fresh into context.

______________________________________________________________________

## Fix

**Apply AI_UPDATE.md at the start of a new session, not mid-session.**

Correct workflow:

1. End the current session (`/shutdown`)
1. Start a new session
1. The agent reads the updated CLAUDE.md at session open → new behavioral gates are active from turn 1

Mid-session application is better than never (the files on disk are correct), but it does not fix the current session's behavior. Do not expect the agent to self-correct immediately after applying the update.

______________________________________________________________________

## Signal That Mid-Session Application Happened

If you see this pattern, mid-session application occurred:

- Agent acknowledged the update ("I've applied the changes")
- Agent was then reminded to use KB-first / Serena / other gated tool
- Agent responded "Good catch — I skipped that. Let me run it now."

This is the expected behavior for mid-session application. The agent knows the rule when prompted but did not reach for it autonomously. The fix is a new session.

______________________________________________________________________

## Related Observation: Model Differences

The same behavioral gate (CLAUDE.md stub or copilot-instructions.md §3a) does not have equal enforcement strength across models:

| Model                | Mechanism                        | Reliability                                                  |
| -------------------- | -------------------------------- | ------------------------------------------------------------ |
| Claude (Sonnet/Opus) | CLAUDE.md session-anchored stub  | High — fades late-session but fires reliably at start        |
| Copilot (GPT-based)  | copilot-instructions.md §3a stub | Lower — instruction-following for behavioral gates is weaker |

If slippage is frequent on Copilot agents even after session-start application, that is a model characteristic, not a rules file problem. The only additional mitigation is a `UserPromptSubmit` hook that injects a reminder on every turn.

______________________________________________________________________

## Related

- `TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md` — why CLAUDE.md stubs are needed in the first place
- `CLAUDE.md §Knowledge-First Response Protocol` — the session-start gate this TM is about preserving
- `.claude/AI_UPDATE.md` and `docs/instructions/AI_UPDATE.md` — the files users run to apply template changes

______________________________________________________________________

## Source

Observed: 2026-06-16 discussion session.
Pattern: agent correctly applied AI_UPDATE.md mid-session but still required manual reminders for KB-first behavior within that session.

______________________________________________________________________

## Superseded by TM #81

The `CLAUDE.md §Knowledge-First Response Protocol` stub referenced throughout this TM was removed in June 2026. **TM #81** replaced the KB-First loop and stub approach with a tool-agnostic description-based check in `task_assessment.md`. The mid-session timing lesson in this TM (apply AI_UPDATE at session start, not mid-session) still applies to any behavioral rule change. This TM remains as a historical record.
