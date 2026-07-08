# TM #8: Agent Names ≠ Task Tool Types (Feb 11, 2026)

**Problem**: Tried `task(agent_type='spec-writer-agent')` — got an error. The file `.github/agents/spec-writer-agent.md` exists but it is NOT a task tool type.
**Root Cause**: Assumed every agent file name = a valid task tool type.
**Solution**: Check available task tool types; use the correct fallback or suggest manual invocation.

## Agent Invocation Methods

**Two invocation paths exist.** The `task()` tool accepts both custom agent names and built-in types:

| Agent                | `task()` Custom Type        | `task()` Built-in Fallback                | Manual                                     |
| -------------------- | --------------------------- | ----------------------------------------- | ------------------------------------------ |
| Project Developer    | `Project Developer` ✅      | `developer-agent` (no project context)    | `@workspace /agent:Project Developer`      |
| Project Reviewer     | `Project Reviewer` ✅       | `code-review` (no project context)        | `@workspace /agent:Project Reviewer`       |
| Project Localization | `Project Localization` ✅   | `localization-agent` (no project context) | `@workspace /agent:Project Localization`   |
| Project Workflow     | `Project Workflow Agent` ✅ | —                                         | `@workspace /agent:Project Workflow Agent` |
| spec-writer-agent    | ❌ NOT a task() type        | ❌                                        | `@workspace /agent:spec-writer-agent`      |
| al-developer-agent   | ❌ NOT a task() type        | ❌                                        | `@workspace /agent:al-developer-agent`     |
| coordinator-agent    | ❌ NOT a task() type        | ❌                                        | `@workspace /agent:coordinator-agent`      |

**Always prefer custom types** (e.g. `Project Developer`) — they load project-specific instructions.

## Pattern

```
❌ task(agent_type='spec-writer-agent')  → error
✅ task(agent_type='code-review')        → works (secondary for specs)
✅ @workspace /agent:spec-writer-agent   → works (primary for specs)
```

**When uncertain**: Check the task tool's available agent_type values; suggest manual invocation as alternative.
