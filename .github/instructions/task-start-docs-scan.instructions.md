---
applyTo: "**"
---

# Task-Start Documentation Scan

## Rule

Before starting any non-trivial task, scan the project's documentation to understand the
current state. Do not begin implementation cold.

## What to check at task start

1. **Pending specs** — `docs/specs/pending/INDEX.md`: is there a spec for this feature?
   If yes, the spec is the source of truth for requirements.
2. **Session log** — `SESSION_LOG.md`: any paused tasks, recent decisions, or in-progress work?
3. **Knowledge base** — search for patterns or articles relevant to the task domain.

## Why

Skipping this scan causes: re-implementing already-specced features differently, resuming
tasks that were intentionally paused, missing established patterns that avoid known pitfalls.

## Exception

Single-line fixes, typo corrections, and tasks explicitly scoped by the user to a single
known file do not require a docs scan.

## Source

TM #80 — June 2026. Guardrail #17.
