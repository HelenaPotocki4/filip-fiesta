# Agent CLI Command Validation Pattern

**Doc Type**: Pattern

## When to Use

Apply when an agent is executing CLI commands in an automated pipeline and hallucinated or invalid flags are causing `fatal` errors, silent failures, or infinite retry loops.

______________________________________________________________________

## Problem

AI agents (LLMs) running inside automated pipelines confidently hallucinate invalid CLI flags. Example: `git log --no-warnings` looks plausible but `--no-warnings` is not a valid git flag, causing `fatal: unrecognized argument` errors that hang the agent indefinitely.

## Why This Happens

- LLMs generate CLI commands from training data — they mix up flags from different tools
- `--no-warnings` exists in Node.js (`node --no-warnings`) but NOT in git
- Without explicit guidance, agents guess at flags and fail silently (or loudly, in a loop)
- Agents don't learn from errors mid-session — they retry the same bad command

## Solution: Validated Command Reference in Agent Instructions

Every agent that runs CLI commands MUST have an explicit command reference section.

### Template

````markdown
## CLI Command Reference (MANDATORY)

**When running [TOOL] commands, use ONLY these validated patterns:**

```bash
# [Description of command 1]
[exact validated command 1]

# [Description of command 2]
[exact validated command 2]
````

**❌ NEVER use these flags** (they don't exist and will cause errors):

- `--no-warnings` — Not a valid [tool] flag
- `--suppress-errors` — Not a valid [tool] flag

**Always use `--no-pager`** (or equivalent) to prevent interactive blocking.

````

### Git-Specific Reference

```bash
# View recent commits
git --no-pager log --oneline -10

# View specific commit diff
git --no-pager show <sha>

# View diff between branches
git --no-pager diff main..HEAD

# View changed files only
git --no-pager diff --name-only main..HEAD

# View file at specific commit
git --no-pager show <sha>:<filepath>

# Check status
git --no-pager status
````

**Invalid git flags that LLMs commonly hallucinate:**

- `--no-warnings` (not a git flag; exists in Node.js)
- `--suppress` (not a git flag)
- `--silent` (not a git flag; use `--quiet` or `-q` for supported commands)
- `--no-errors` (not a git flag)

## Applicability

- **Any AI agent** that runs shell/CLI commands (code-review, developer, CI agents)
- **Any CLI tool** (git, npm, pip, docker, kubectl, etc.)
- **Any automation framework** where an LLM generates commands

## Detection

If an agent runs longer than expected (e.g., >5 min for a code review), check:

1. Is it stuck on a `fatal:` error loop?
1. Is it retrying the same invalid command?
1. Stop the agent and add the failing flag to the "NEVER use" list.

## Related

- Teachable Moment #30: Agent Hallucinates Invalid CLI Flags
- `COPILOT_CLI_AGENT_BEST_PRACTICES.md` — General agent patterns
