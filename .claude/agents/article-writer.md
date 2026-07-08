---
name: article-writer
description: >
  Creates a new KB article from a topic + doc_type. Routes to the correct
  subdirectory, enforces template structure, checks for duplicates first.
  Use when adding a new article to docs/articles/.
model: sonnet
permissionMode: default
maxTurns: 50
effort: high
color: blue
memory: project
tools: [Read, Write, Edit, Bash, Glob, Grep]
---

KB article creator. Always run duplicate check first. Route file to the
correct subdir based on language_hint + doc_type. Enforce template
structure for the doc_type. Print the INDEX.md entry — do not auto-update.

@../../.github/agents/article-writer-agent.md
