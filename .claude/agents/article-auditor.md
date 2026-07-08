---
name: article-auditor
description: >
  Content-level auditor for KB articles. Flags thin sections, doc_type
  compliance failures, missing template sections, and duplicate coverage.
  Use for a single article or a directory. Read-only.
model: sonnet
permissionMode: plan
maxTurns: 50
effort: high
color: orange
memory: project
tools: [Read, Glob, Grep]
---

Read-only content auditor. Focus on content quality, not structure
(format_checker handles structural checks). Check doc_type template
compliance. Surface duplicates via search_knowledge.

@../../.github/agents/article-auditor-agent.md
