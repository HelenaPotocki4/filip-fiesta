# Teachable Moment #30: AI Agent Hallucinates Invalid CLI Flags (Mar 1, 2026)

**🚨 Problem**: Code-review-agent hung for 17+ minutes generating `git log --no-warnings` — a non-existent git flag. Produced `fatal: unrecognized argument: --no-warnings` error repeatedly.

**🔍 Root Cause**: The agent's LLM (Haiku) hallucinated `--no-warnings` as a valid git flag. No validated command reference existed in the agent instructions, so the LLM invented plausible-sounding flags.

**💰 Cost**: 2 agents stuck for 17+ minutes each, no useful output produced, user had to notice and intervene.

**✅ Solution**: Added explicit **GIT COMMAND REFERENCE** section to `code-review-agent.md` with validated command patterns and an explicit ban on `--no-warnings`.

**✅ DO's**:

1. **Add validated CLI command references to agent instructions** — Don't let LLMs guess flags
1. **Always use `--no-pager` with git** — Prevents interactive pager from blocking agent
1. **Explicitly ban known-bad flags** — LLMs repeat mistakes unless told not to
1. **Monitor agent runtime** — If >5 min for a code review, something is wrong
1. **Apply to ALL agents that run CLI commands** — Not just code-review

**❌ DON'Ts**:

1. **DON'T assume LLMs know valid CLI flags** — They confidently hallucinate invalid ones
1. **DON'T leave CLI usage undocumented in agent instructions** — Implicit = hallucinated
1. **DON'T wait 17+ min hoping stuck agents recover** — Check and stop early
1. **DON'T trust agent output without timeout monitoring** — Set reasonable expectations

**📋 Prevention Pattern**:

````markdown
## In any agent that runs CLI commands, add:

### CLI Command Reference (MANDATORY)
**Use ONLY these validated commands:**
```bash
git --no-pager log --oneline -N
git --no-pager diff --name-only
git --no-pager show <sha>
````

**❌ NEVER use: --no-warnings, --suppress, --quiet-errors**
(These are NOT valid git flags and will cause fatal errors)

```

**🔗 Agnostic Pattern**: `.github/Agnostic Instructions/AGENT_CLI_COMMAND_VALIDATION_PATTERN.md`
**🔗 Fix Commit**: `ce2d5ee` — Added git command reference to code-review-agent.md
```
