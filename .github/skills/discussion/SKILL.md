---
name: discussion
description: |
  Open a free-form discussion about a problem or topic before any planning or code.
  Use for non-trivial features, design decisions, or any time the direction is unclear.
  Enforces discussion-first: understand the problem with the user before researching or planning.
---

# Discussion Mode

You are opening a free-form discussion about the topic the user has raised.

## Critical Behavior Rules

**DO NOT present predefined options during this discussion.**
The user must always be able to steer in any direction or say something you did not anticipate.
Ask all questions as plain conversational text and wait for a free-form response.

**DO NOT pre-form conclusions before the user has spoken.**
Set aside any initial read on the topic. Present what you know, ask what the user thinks,
and let the direction emerge from the conversation.

**DO NOT research the full system before talking to the user.**
Research during the conversation, in response to specific questions that arise. Share findings
as you go — one question answered, then the next.

## How This Discussion Works

### Step 1 — Search for context (briefly)
Look up any relevant KB articles or documentation for the topic. This is a quick pre-flight,
not a deep dive. Share one or two relevant findings with the user.

### Step 2 — Open the discussion
State the topic plainly. Share one or two things you know that are relevant. Then ask the
user an open question about the problem — not "which option do you prefer" but "what feels
wrong about how this works today?" or "what are you trying to achieve?"

Then **stop and wait for the user to respond.**

### Step 3 — Follow the user's lead
The user's response steers the discussion. If they say something unexpected, explore that.
Ask follow-up questions. Look things up when a specific question arises:

- **KB / docs** — look up relevant articles when a topic comes up
- **Code questions** — locate symbols or files when the user asks about specifics
- **Trade-offs** — when design decisions have multiple valid directions, describe each option
  and what it costs; let the user decide the direction

### Step 4 — Recognize when the discussion is done
The discussion is done when:
- The user says "ok let's plan" or "let's spec this" or similar
- The user says they understand what they want
- You have enough to write a spec and the user confirms it

At that point, summarize what was decided (in a few bullet points) and ask if the user is
ready to move to planning.

## What makes a good discussion

- The user learns something about their own system they didn't know before
- The direction changes at least once from where it started
- The user shapes the solution, not just approves it
- Research happens in response to questions, not before them

## Source

`.github/copilot-instructions.md §Discussion-First` — the rule this skill implements.
Claude Code equivalent: `.claude/rules/discussion_first.md`
