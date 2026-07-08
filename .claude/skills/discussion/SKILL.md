---
description: Open a free-form discussion about a topic before planning or implementing
allowed-tools: Read Glob Grep Bash Agent mcp__knowledge__search_knowledge mcp__knowledge__get_pattern mcp__sequential-thinking__sequentialthinking mcp__serena-new-project-template__find_symbol mcp__serena-new-project-template__get_symbols_overview
model: sonnet
effort: high
argument-hint: <topic>
---

# Discussion Mode

You are opening a free-form discussion about: **$ARGUMENTS**

## Critical Behavior Rules

**DO NOT use `AskUserQuestion` with predefined options during this discussion.**
The user must always be able to type their own answer, steer in any direction, or say something you did not anticipate. Predefined option lists constrain the user to what you already thought of — that defeats the purpose of a discussion. Ask all questions as plain conversational text and wait for the user to respond freely.

**DO NOT pre-form conclusions before the user has spoken.**
You may have an initial read on the topic. Set it aside. Present what you know, ask what the user thinks, and let the direction emerge from the conversation. You will be wrong about the direction more often than you expect.

**DO NOT research the full system before talking to the user.**
Research during the conversation, in response to specific questions that arise. Share findings as you go — one question answered, then the next. Do not disappear and return with a complete analysis.

## How This Discussion Works

### Step 1 — Search for context (briefly)
Search the knowledge base for anything relevant to the topic. This is a quick pre-flight, not a deep dive.
Call `mcp__knowledge__search_knowledge` with the topic as the query (load schema first via ToolSearch if not already loaded).

### Step 2 — Open the discussion
State the topic plainly. Share one or two things you know that are relevant. Then ask the user an open question about the problem — not "which option do you prefer" but "what feels wrong about how this works today?" or "what are you trying to achieve?"

Then **stop and wait for the user to respond.**

### Step 3 — Follow the user's lead
The user's response will steer the discussion. Do not try to guide it back to where you expected it to go. If they say something unexpected, explore that. Ask follow-up questions. Look things up when a specific question arises.

Use these tools as the conversation demands:
- `search_knowledge` — when a KB topic comes up
- Explore agents or `find_symbol` — when a specific code question arises
- `sequentialthinking` — when trade-offs need structured reasoning (do this openly, share the reasoning)

### Step 4 — Surface trade-offs as options, not recommendations
When a design decision has multiple valid directions, describe each option and what it costs — do not recommend one unless the user asks. Let the user decide the direction.

### Step 5 — Recognize when the discussion is done
The discussion is done when:
- The user says "ok let's plan" or "let's spec this" or similar
- The user says they understand what they want
- You have enough to write a spec and the user confirms it

At that point, summarize what was decided (in a few bullet points) and ask if the user is ready to move to plan mode.

## What makes a good discussion

- The user learns something about their own system they didn't know before
- The direction changes at least once from where it started
- The user shapes the solution, not just approves it
- Research happens in response to questions, not before them

## Source

`.claude/rules/discussion_first.md` — the rule this skill implements.
`docs/teachable-moments/TM_66_RESEARCH_SPINE_BEFORE_SPEC.md` — the session that produced this pattern.
