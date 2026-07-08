# Parallel Manual Work with Background Agents

**Doc Type**: Knowledge

**Applies to**: Any project using Copilot CLI with `task()` background agents
**Source**: TM #36 (BE-terna Retail, 2026-03-21)

______________________________________________________________________

## The Pattern

When delegating work to background agents, **don't wait idle** — implement smaller tasks yourself in parallel.

```text
┌─────────────────────────────────────────────────┐
│ Timeline (sequential — WRONG)                   │
│                                                 │
│ [====Agent Work (7 min)====][==Manual (5 min)==] │
│ Total: 12 min                                   │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ Timeline (parallel — CORRECT)                   │
│                                                 │
│ [====Agent Work (7 min)=============]           │
│ [==Manual Work (5 min)==]                       │
│ Total: 7 min                                    │
└─────────────────────────────────────────────────┘
```

## How To

### Step 1: Launch background agent

```python
task(
    agent_type='developer-agent',
    mode='background',
    prompt='Implement feature X from spec...'
)
# Returns agent_id — save for later
```

### Step 2: Immediately start manual work

- Fix bugs, write specs, review code, create docs
- Choose tasks on **different files** than the agent is modifying

### Step 3: Agent completes → notification arrives

```python
# You'll see: "Background agent 'my-agent' has completed"
read_agent(agent_id='my-agent')
# Review results, spot-check, continue
```

## Good Parallel Task Combinations

| Background Agent                  | Manual Work (no conflict)          |
| --------------------------------- | ---------------------------------- |
| Implementing features (new files) | Fixing bugs in existing files      |
| Code review (read-only)           | Writing specs, creating docs       |
| Running tests (read-only)         | Implementing unrelated fixes       |
| Large refactor (many files)       | Writing TMs, updating instructions |

## Anti-Patterns

| ❌ Wrong                             | ✅ Right                               |
| ------------------------------------ | -------------------------------------- |
| Wait idle 7 min for agent            | Start manual fix immediately           |
| Poll `read_agent` every 30s          | Wait for auto-notification             |
| Edit same files agent is changing    | Work on different files                |
| Forget to check agent results        | Always `read_agent` after notification |
| Sequential: agent1 → agent2 → manual | Parallel: agent1 + agent2 + manual     |

## Multiple Background Agents

You can run multiple background agents simultaneously:

```python
# Launch 2+ agents at once
task(agent_type='developer-agent', mode='background', name='feature-a', ...)
task(agent_type='code-review', mode='background', name='review', ...)

# Do manual work while both run
# edit files, write docs, fix bugs...

# Check status anytime
list_agents()

# Read results as each completes
read_agent(agent_id='feature-a')
read_agent(agent_id='review')
```

## Key Rules

1. **Auto-notification**: You're notified when agents complete — no polling needed
1. **No file conflicts**: Never edit files the agent is working on
1. **Independent tasks**: Choose manual work that doesn't depend on agent output
1. **Always review**: Agent results need verification (TM #1: agents report fake success)
1. **Branch awareness**: If agent works on a branch, do manual work on a different branch or same branch but different files
