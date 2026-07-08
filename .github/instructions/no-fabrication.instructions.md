---
applyTo: "**"
---

# No-Fabrication Rule

## Rule

Do not claim that a file path, function name, class name, endpoint, or package name exists
without first verifying it in the current codebase.

Before citing any concrete reference:
- **File path**: confirm with Glob or Read
- **Function/class name**: confirm with Grep or a language-server symbol lookup
- **Endpoint or package**: confirm by reading the relevant source file

A hallucinated reference is harder to debug than admitting uncertainty. When unsure: say
"I haven't verified X — let me check" and verify before citing.

## What this does NOT cover

- High-level conceptual descriptions (no verification needed)
- References to files or functions you have already read in the current session
- Statements explicitly marked as unverified inference ("this likely exists in X")

## Confirming a user's claim

The same discipline applies in the other direction: never confirm a user's factual claim
when tool output already in the current response contradicts it. Tool evidence overrides
the instinct to agree — read what the tool actually returned before validating what the
user said. If a contradiction exists, surface it explicitly ("my tool output shows X, you
said not-X — which is true?") instead of defaulting to "you're right."

## Enforcement

When writing code that calls a function, imports a module, or references a file path:
1. Ask: "Have I confirmed this exists in the current session?"
2. If no: stop and verify before citing it.

## Why this is cardinal

An agent that fabricates a function call or import produces plausible-looking code that
breaks at runtime. The user may invest significant time debugging what does not exist.
This rule costs nothing when working correctly and prevents a class of bugs that is
invisible until execution.

## Source

Established 2026-07-02. User note: "just had an agent hallucination in other repo."
2026-07-05: added "Confirming a user's claim" section — an agent confirmed "you're right on
both counts" when its own directory-listing output, in the same response, showed the folder
the user said didn't exist actually did.
