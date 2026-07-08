# TM #97: Session Summary Does Not Bypass the Pre-Task MCP Gate (June 2026)

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, MCP, Pre-Task Gate, search_knowledge, Serena, Rule Violation, Workflow Discipline
**Date Added**: 2026-06-28

## What Happened

A Copilot agent resumed a task ("continue with NI-4") described in a session summary and
went straight to `git branch`, grep, and file reads — never calling `search_knowledge` or a
Serena symbol lookup. The task was treated as already fully specified because it was named
in the session summary, so the pre-task MCP scan gate was skipped entirely.

## Root Cause

Agents conflate "task is described in SESSION_LOG.md / a session summary" with "task is
fully specified with exact code" — one of the two legitimate exceptions to the pre-task
assessment gate. A task named in a summary (e.g. "add `force=True` parameter") is neither a
typo fix nor exact code supplied by the user, so the gate should still fire, but nothing
enforced that distinction.

## Rule

A task described in a session summary or SESSION_LOG.md is not fully specified and does not
bypass the pre-task assessment gate. The only valid exceptions remain: single-line/typo
changes, or tasks where the user provides exact code inline. "Continue with NI-X" is neither
— run `search_knowledge` and relevant Serena lookups (find_symbol, get_diagnostics_for_file)
before reading/editing files.

## Links

- Full article: `docs/articles/teachable-moments/TM_97_SESSION_SUMMARY_DOES_NOT_BYPASS_MCP_GATE.md`
