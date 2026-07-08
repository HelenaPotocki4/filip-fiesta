# TM #29: Serena Memories — Read at Start, Update at End (Mar 1, 2026)

**Problem**: Session completed full feature (CTA v2.6 compliance). Serena memories (`current_work_phase_f`, `pending_work_roadmap`, `fiscalization/*`) were outdated — pointed to old Phase F work. Next session would get wrong context.

**Root Cause**: No mandatory habit of updating Serena memories at end of session. They were treated as "optional documentation" rather than the primary cross-session knowledge source for the AI agent.

**Solution**: Added to MANDATORY_READ_BEFORE_STARTING.md:

- **Session START** → `serena-list_memories` + `serena-read_memory` for relevant memories
- **Session END** → Update `current_work_phase_f`, `pending_work_roadmap`, and any feature-specific memories

## What Are Serena Memories?

Persistent markdown files in `.serena/memories/` (committed to git). Organized by topic:

```
current_work_phase_f          ← ALWAYS update at session end
pending_work_roadmap          ← Update when features complete/start
fiscalization/cta-v26-compliance  ← Feature-specific, created when starting a major feature
al_coding_patterns            ← Language patterns discovered
```

## Session Memory Workflow

```
SESSION START:
  serena-list_memories()              → see what exists
  serena-read_memory("current_work_phase_f")    → what was I doing?
  serena-read_memory("<relevant topic>")        → feature-specific context

SESSION END:
  serena-write_memory("current_work_phase_f", ...)   → status, what done, next steps
  serena-edit_memory("pending_work_roadmap", ...)    → mark completed, add new items
  serena-write_memory("feature/new-topic", ...)      → create if major feature started/done
```

## When to Create a New Memory

| Trigger                      | Memory Name Pattern    | Content                                 |
| ---------------------------- | ---------------------- | --------------------------------------- |
| Major feature started        | `feature/feature-name` | Architecture, key decisions, files      |
| Major feature completed      | `feature/feature-name` | What was done, key findings, API quirks |
| New AL/BC pattern discovered | `al_patterns/topic`    | Pattern, why it matters, example        |
| Architecture decision made   | `architecture/topic`   | Decision, rationale, implications       |

## ✅ DO

- Read `current_work_phase_f` at every session start — it's the primary context
- Update within the same commit as the work (`git add .serena/memories/ && git commit`)
- Create feature-specific memories for anything with >3 non-obvious decisions
- Include "What's Next" section in `current_work_phase_f` so next session starts immediately

## ❌ DON'T

- Skip memory update because "it's documented in SESSION_LOG.md" — LOG is for humans, memories are for the AI
- Overwrite useful historical context — use `serena-edit_memory` for targeted updates
- Create memories for trivial one-liner fixes — only substantial work/discoveries

**Impact**: Without this — next session reads stale context, re-discovers what's done, wastes 10-15 min.

**Agnostic**: `.github/Agnostic Instructions/SERENA_MEMORY_SESSION_PATTERN.md`
