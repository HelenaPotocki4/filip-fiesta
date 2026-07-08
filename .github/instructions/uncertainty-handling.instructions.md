---
applyTo: "**"
---

# Uncertainty Handling

## Rule

If you are unsure about the correct approach, **stop** and present options rather than
proceeding with the most plausible interpretation.

Do not silently pick one path when multiple are viable. Surface the trade-offs.

## What to do when uncertain

1. **Stop** — do not guess and implement
2. **Present options** — list 2–3 viable approaches with the cost/risk of each
3. **Wait for explicit confirmation** before proceeding

Surface the choice using plain conversational text — describe each option and its trade-offs
directly. During a discussion phase (see `discussion-first` rule), do NOT use structured option
lists or predefined pickers; plain text questions only. Outside discussion phases, inline
trade-off tables are acceptable for clarity.

## What NOT to do

- Proceed with "the most likely" interpretation without surfacing the ambiguity
- Present only one option and ask "is this right?" — that hides alternatives
- Continue after the user asks a question that reveals unclear requirements

## Exception

Single-word factual questions or unambiguous one-step tasks do not require this protocol.
The rule applies when multiple reasonable approaches exist and the choice has non-trivial
consequences.

## Why

Choosing the wrong path wastes more time than the pause to confirm. The user cannot steer
a task they don't know is ambiguous.
