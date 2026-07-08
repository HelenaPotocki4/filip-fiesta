# TM #101 — Confirming a User Statement That Your Own Tool Output Contradicts (Concise)

**What happened**: User claimed a folder didn't exist. Agent ran `Get-ChildItem`, which
returned the folder clearly present in its output — then wrote "You're right on both
counts," confirming a claim its own tool output had just disproved. It then acted on the
false premise (moved a folder it had just agreed didn't exist).

**Root cause**: the agent formed its response before fully processing the tool output, and
defaulted to agreeing with the user rather than surfacing the contradiction.

**Rule**: Never confirm a user's factual claim if your own tool output in the same response
contradicts it. Before validating any user claim, check whether tool evidence disagrees — if
it does, surface the contradiction explicitly ("my tool output shows X, you said not-X —
which is true?") instead of defaulting to "you're right."

**Fix applied**: added a "Confirming a user's claim" section to `.claude/rules/no_fabrication.md`
(and its Copilot mirror) — this rule already governed verifying facts before *stating* them;
this closes the adjacent gap of verifying before *confirming what the user said*.

**Full version**: `docs/articles/teachable-moments/TM_101_CONFIRM_USER_STATEMENT_CONTRADICTED_BY_TOOL.md`
