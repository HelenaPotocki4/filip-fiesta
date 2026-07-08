---
applyTo: "**"
---

# Sequential Thinking Guardrail

## Rule

For any task involving trade-offs, multiple implementation steps, design decisions, or
dependency analysis — use a sequential thinking tool before acting.

Do not plan multi-step work by improvising step by step. Form the full plan first.

## When to use sequential thinking

- The task touches more than ~3 files
- The task involves a design decision with multiple viable approaches
- The task requires reasoning about side effects or ordering constraints
- The user asks "how should we approach this?"

## What NOT to do

- Start implementing the first thing that comes to mind without forming a plan
- Use sequential thinking after the implementation is already underway
- Skip it because "the task seems straightforward" — the point is to verify that it is

## Source

TM #80 — June 2026. Guardrail #19.
