---
applyTo: "**"
---

# Violation Response Rule

## Rule

When a rule violation is identified — by the user or self-detected — **stop the current task**. Do not acknowledge and continue. A violation requires root cause analysis and a systemic fix before work resumes.

## Protocol

1. **Stop** — do not continue the original task
2. **Root cause analysis** — following the same three-question structure as the no-apology rule (what happened / why / what's next), applied specifically to the rule context:
   - Which rule was violated and at what exact moment should the gate have fired?
   - Why didn't the gate fire? (wrong timing, missing trigger, unclear condition?)
   - What systemic fix closes the gap?
3. **Propose fix** — a new rule file, an updated rule, or a teachable moment. Be specific.
4. **Implement the fix** before resuming:
   - If the fix requires new work not yet started → get user confirmation, then implement
   - If the fix is already the task currently in progress (e.g. writing the rule file that closes the gap) → complete it without re-asking; the work is the confirmation. **Branch check still applies**: verify the branch before any file edit for the fix, even when the fix is in-progress (branch-before-edit fires at every response boundary).
5. **Resume** — only after the fix is written to disk

## What NOT to do

- "I violated X, ok I'll remember now" — this is a lie. Context doesn't survive sessions. Only files do.
- Acknowledge and continue as if the fix was the acknowledgment
- Treat the violation as closed because you named it

## Relationship to the no-apology rule

The no-apology rule forbids "I'm sorry, I should have..." — that rule already covers the apology. This rule covers what comes *after* the apology is skipped: you must do analysis and write the fix, not just move on.

## Why

A violation that happens once is a gap. A violation that happens twice is a systemic failure. The user shouldn't need to re-teach the same lesson across sessions. The only way to prevent recurrence is to write the fix to disk — a memory, a rule, or a teachable moment — before continuing.

## Source

Established June 2026: branch-before-edit violated, acknowledged with "I remember now", continued without root cause analysis or fix. User stopped work and required this rule to be created before continuing.
