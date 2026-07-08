# TM #70 — Agent `tools:` List Must Match What the Instructions Tell It to Do (Concise)

**Doc Type**: Teachable Moment
**Tags**: Agent Architecture, Tools List, Bash, Git, Frontmatter, Claude Agents, Mismatch, Silent Failure
**Date Added**: 2026-06-14

## What Happened

Three agents (`spec-writer`, `localization`, `manual-writer`) had explicit git workflow
instructions (`git branch`, `checkout -b`, `add`, `commit`, `push`) in their
`.github/agents/*-agent.md` bodies, but their `.claude/agents/*.md` frontmatter `tools:` list
omitted `Bash`. The agents had instructions to run shell commands but lacked the tool to
execute them — a silent failure with no error at startup.

## Root Cause

Agents have two layers: `.github/agents/{name}-agent.md` describes what the agent should do,
while `.claude/agents/{name}.md`'s `tools:` list is the enforced capability set. Updates to one
layer don't automatically propagate to the other, so instructions and capabilities can diverge
silently.

## Rule

If an agent's instructions mention `git`/shell commands, `Bash` must be in its `tools:` list;
similarly `Write`/`Edit` for file creation, `Read` for reading, `Glob`/`Grep` for search. When
reviewing agent files, cross-check the instruction body against the `tools:` list for these
mismatches — including during the AI_UPDATE sync-check step whenever a `.github/agents/` file
gains new shell commands. `Bash` was added to spec-writer, localization, and manual-writer in
template v2.14.0.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_70_AGENT_TOOLS_LIST_MUST_MATCH_INSTRUCTIONS.md`
