# Discussion-First Rule: Discuss the Problem With the User Before Anything Else

## Rule

For any non-trivial feature or change, **discuss the problem with the user first** — before researching the system, before forming a plan, before writing a spec or any code.

The discussion has two phases that must happen in order:

### Phase 1: Understand the problem (with the user)
Ask what they are trying to solve. Not "what should I build" but "what problem exists?" Surface the question in plain terms. Let the user explain what feels wrong, what they want to be different, what they are uncertain about. Do not jump to solutions.

Example from June 2026: the user asked "four hardcoded tools, is there a need for them?" — that is a problem question. The right response was to explore the problem with them, not to immediately research the codebase.

### Phase 2: Research and explore (together)
Once the problem is understood, research the system to answer specific questions that arise in the conversation. Share findings as you go — not as a summary at the end. Use `search_knowledge`, Explore agents, and code lookups to answer questions the user raises. Surface trade-offs with `AskUserQuestion`. Let the user redirect.

Only after both phases: write the spec.

## Invoke as a skill

Use `/discussion <topic>` to enter discussion mode for a topic. The skill enforces the rules below.

## What this looks like in practice

1. **Stop and ask about the problem** — plain text question, free response. Not predefined options.
2. **Listen and clarify** — ask follow-up questions, do not assume you know the direction
3. **Research to answer specific questions** — not to build a complete picture before talking
4. **Share findings incrementally** — one question answered, then the next
5. **Surface design trade-offs as options** — present each option and what it costs; let the user choose
6. **Use `sequentialthinking`** — reason openly, the user can redirect at any step
7. **Confirm direction** — summarize what was decided before writing the spec
8. **Write the spec**

## DO NOT use `AskUserQuestion` with predefined options during a discussion

`AskUserQuestion` constrains the user to what you already thought of. The whole point of a discussion is that the user can say something you did not anticipate and change the direction entirely. Ask all questions as plain conversational text. Wait for a free-form response.

## Why the problem discussion comes first

In the June 2026 session, the user redirected scope several times during the discussion:
- "Description is enough for routing" — reframed the whole filtering question
- "More complex the better, I would like both" — expanded scope when shown the options
- "If uncertain article, also add in edit for user to pick" — added a feature not in any plan

These all came from understanding what the user actually wanted, not from system research. System research answered "how does it work" — the user's answers determined "what should change and why."

## What counts as a multi-system change

Any change where the concept being modified appears in more than one of:
- Database schema (tables, columns, constraints)
- Indexer/classifier logic
- Search filters (FTS or semantic)
- Quality checks
- Organization/folder logic
- Ollama prompts or parsers
- Seed or migration functions
- UI pickers, dropdowns, or fallback constants

A field that drives behavior in 3+ of these categories is a **spine concept** — see `SPINE_CONCEPT_PROPAGATION_PATTERN.md`.

## Exception

Single-file bug fixes, typo/cosmetic changes, and changes explicitly scoped to one function by the user do not require a discussion phase.

## What counts as a multi-system change

Any change where the concept being modified appears in more than one of:
- Database schema (tables, columns, constraints)
- Indexer/classifier logic
- Search filters (FTS or semantic)
- Quality checks
- Organization/folder logic
- Ollama prompts or parsers
- Seed or migration functions
- UI pickers, dropdowns, or fallback constants

A field that drives behavior in 3+ of these categories is a **spine concept** — changing its taxonomy breaks silent consumers you haven't thought of yet.

## Why the user must be in the loop

Research alone surfaces what exists. The user decides what matters. In the June 2026 session that produced this rule, the user redirected the direction several times during the discussion:
- "description is enough for routing" — reframed the whole filtering question
- "more complex the better, I would like both" — expanded scope when shown the options
- "if uncertain article, also add in edit for user to pick" — added a feature that wasn't in the solo plan

These would all have been missed by solo research and a finished spec presented for approval.

## Exception

Single-file bug fixes, typo/cosmetic changes, and changes explicitly scoped to one function by the user do not require a discussion phase.

## Source

Established June 2026 — Knowledge MCP topic card design session.
`docs/knowledge/patterns/SPINE_CONCEPT_PROPAGATION_PATTERN.md` — the general pattern.
`docs/teachable-moments/TM_66_RESEARCH_SPINE_BEFORE_SPEC.md` — the specific incident.
