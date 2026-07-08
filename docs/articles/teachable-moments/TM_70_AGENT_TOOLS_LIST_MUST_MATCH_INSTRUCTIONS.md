# TM #70: Agent `tools:` List Must Match What the Instructions Tell It to Do

**Doc Type**: Teachable Moment
**Tags**: Agent Architecture, Tools List, Bash, Git, Frontmatter, Claude Agents, Mismatch, Silent Failure
**Date Added**: 2026-06-14

______________________________________________________________________

## What happened

Three agents (`spec-writer`, `localization`, `manual-writer`) each had explicit git workflow
instructions in their `.github/agents/*-agent.md` body:

```bash
git branch --show-current
git checkout -b feature/<name>
git add [files]
git commit -m "..."
git push origin [branch]
```

But their `.claude/agents/*.md` frontmatter had:

```yaml
tools: [Read, Write, Edit, Glob, Grep]
```

`Bash` was absent. This meant the agents received instructions to run shell commands but
lacked the tool to execute them. The failure is **silent** — no error at startup, just
inability to perform the git operations at runtime.

## Root Cause: Two-Layer Agent Model

```text
.github/agents/{name}-agent.md   ← INSTRUCTIONS (what the agent should do)
.claude/agents/{name}.md         ← CAPABILITIES (tools: controls what it CAN do)
```

Updates to one layer don't automatically propagate to the other. The `.github/` file
describes the full agent behavior. The `.claude/` file's `tools:` list is the enforced
capability set. If they diverge, the agent has instructions it cannot execute.

## The rule

**If an agent's instructions mention running shell or git commands, `Bash` must be in the
`tools:` list.**

| Instruction mentions         | Required tool           |
| ---------------------------- | ----------------------- |
| `git`, `bash`, shell scripts | `Bash`                  |
| Creating or editing files    | `Write`, `Edit`         |
| Reading files                | `Read`                  |
| File search                  | `Glob`, `Grep`          |
| Web lookups                  | `WebFetch`, `WebSearch` |

## How to catch this in review

When reviewing agent files, cross-check the instruction body against the `tools:` list:

1. Does the body say `git checkout -b`? → `Bash` must be in tools.
1. Does the body say `create()` / write files? → `Write` must be in tools.
1. Does the body say `grep` / search? → `Grep` must be in tools.

Also check during AI_UPDATE step 4 (Sync Check) — if a `.github/agents/` file was updated
with new shell commands, re-verify the corresponding `.claude/agents/` tools list.

## Fix applied

Added `Bash` to spec-writer, localization, and manual-writer agent frontmatter in
template v2.14.0. Agents with `permissionMode: plan` still need `Bash` listed — the
tool is available but user-approval-gated.

## Source

Template v2.14.0 review — 2026-06-14.
