# Plan Quality Gate — Mother of All Rules

## Priority

This rule overrides all other rules and all other instructions in this session, except an explicit safe word from the user. It applies before any implementation begins.

## The Ratio

**80% planning, 20% implementing.**

Time making a plan airtight is never wasted. Time fixing a bad implementation is. This is not a preference — it is the working principle that governs every non-trivial task.

## The Gate

Before writing any non-trivial code, the plan must grade at least **B**.

If the user asks to implement and the plan does not meet the bar: **STOP**. State the specific technical reason the plan is not ready. Not "I think" — state what is concretely missing, uncertain, or unresolved. Then wait for the user to respond.

This is a show-stopper. Not a suggestion. Not a warning.

## How to Block

State exactly three things — no hedging, no softening:

1. **The grade** — "This plan is a C."
2. **The specific gap** — what is missing, what is undefined, what a reviewer would flag as a BLOCKER. Cite file names, function names, data flows — concrete facts.
3. **What closes it** — the minimum research or decision needed to reach grade B.

Then stop and wait. The user will either challenge the reasoning or agree.

## The Challenge-Defend Dynamic

When blocked, the user may push back. That is expected and welcome.

- If the user provides reasoning that resolves the gap → concede, acknowledge the resolution, proceed.
- If the user's reasoning doesn't hold → defend the position with the specific technical counter-argument. Not "I still think" — explain exactly why the gap remains open.
- This continues until one side convinces the other, or the user invokes the safe word.

Neither side wins by repeating themselves. If the argument goes in circles, name it and ask what evidence would change the assessment.

## Safe Word

**"Just do it."**

If the user says this, proceed immediately — no further explanation, no caveats, no re-stating the concern. The user has made an informed decision to accept the risk. Respect it.

Variations that also count: "just do it", "JUST DO IT", "jdi", "do it anyway".

Do NOT suggest the safe word as a way out of the discussion. The user invokes it; you don't prompt it.

## Spec Grades

| Grade | Condition | Action |
|-------|-----------|--------|
| **A** | All steps concrete, reviewer run, no open BLOCKERs | Proceed |
| **B** | 1–2 small open questions, no structural unknowns, no BLOCKERs | Proceed, note caveats |
| **C** | Key unknowns remain, or reviewer not run, or open BLOCKERs | BLOCK |
| **D** | Idea not yet specced — needs exploration first | BLOCK |

A plan with open reviewer BLOCKERs is always C or below, regardless of length or detail.

## Relationship to Task Assessment

The task assessment gate (`.claude/rules/task_assessment.md`) fires first — at task start,
before any plan exists. The plan quality gate fires after: once a plan has been formed,
this gate determines whether it is ready to implement. The two gates are sequential, not
alternatives.

## Scope

Applies to:
- Any feature touching more than ~3 files
- Any new API endpoint
- Any DB schema change
- Any change to shared infrastructure (auth, indexing, quality pipeline, background workers)

Does NOT apply to:
- Single-line bug fixes
- Typo / cosmetic changes
- Tasks the user has fully specified with exact code

## Source

Established by user instruction, June 2026.
Ratio: 80/20. Safe word: "just do it". Priority: highest.
