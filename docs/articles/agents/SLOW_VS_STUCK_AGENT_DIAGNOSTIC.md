# Slow Agent vs Stuck Agent — Diagnostic Pattern

**Doc Type**: Knowledge

## The Problem

Long-running delegated agents may appear "stuck" but are actually doing valid work. Killing them prematurely wastes significant compute (30-60 min of premium model time). Waiting too long for a truly stuck agent also wastes time.

## Key Insight

`total_turns: 0` does NOT mean "no progress." It means the agent is still on its first turn. Large tasks (20+ files, multi-step compilation) can legitimately take 30-60 minutes in a single turn on premium models.

## Diagnostic Checklist (Before Killing an Agent)

### 1. Check Disk Activity (Most Reliable)

```powershell
# Snapshot 1: Record current files
$snap1 = Get-ChildItem -Path "src/" -Recurse -File | 
    Sort-Object LastWriteTime -Descending | Select-Object -First 10

# Wait 5 minutes, then Snapshot 2
$snap2 = Get-ChildItem -Path "src/" -Recurse -File | 
    Sort-Object LastWriteTime -Descending | Select-Object -First 10

# Compare: Are new files appearing? Are timestamps changing?
# YES = Agent is working (WAIT)
# NO  = Agent may be stuck (investigate further)
```

### 2. Check Git Status

```bash
git status --short | wc -l  # Count untracked/modified files
# Run twice, 5 min apart
# Increasing count = agent creating files (WAIT)
# Same count = agent may be looping (investigate)
```

### 3. Check Agent Turn Count

```text
read_agent(agent_id="...") → total_turns
```

| total_turns          | Interpretation                                              |
| -------------------- | ----------------------------------------------------------- |
| 0                    | Still on first turn — could be working or stuck             |
| 1-2                  | Completed some turns — check if output quality is improving |
| 3+ with no new files | Likely stuck in retry loop — consider killing               |

### 4. Check for Known Stuck Patterns

- **Compilation loop**: Agent keeps getting same error, "fixing" the wrong thing
- **Missing dependency**: Agent can't resolve a build chain step (→ TM #38)
- **Hallucinated CLI flag**: Agent retrying invalid command (→ TM #30)
- **Context exhaustion**: Very long turns on premium models → model runs out of context

## Decision Matrix

```text
                    Files appearing?
                    YES              NO
                ┌──────────────┬──────────────┐
turns = 0       │   WAIT       │   CHECK in   │
                │   (working)  │   5 min      │
                ├──────────────┼──────────────┤
turns = 1-2     │   WAIT       │   Review     │
                │   (progressing)│ output      │
                ├──────────────┼──────────────┤
turns ≥ 3       │   Probably OK│   KILL       │
                │   (complex)  │   (stuck)    │
                └──────────────┴──────────────┘
```

## Expected Durations by Task Size

| Task scope             | Files | Expected time (opus) | Expected time (haiku) |
| ---------------------- | ----- | -------------------- | --------------------- |
| Small (1-5 files)      | ≤5    | 2-5 min              | 1-3 min               |
| Medium (5-15 files)    | 5-15  | 5-15 min             | 3-8 min               |
| Large (15-30 files)    | 15-30 | 15-45 min            | 8-20 min              |
| Very large (30+ files) | 30+   | 30-60+ min           | 15-30 min             |

**Rule of thumb**: ~1-2 min per file on opus, ~0.5-1 min per file on haiku.

## Applies To

- **Any AI agent delegation system** (Copilot CLI, Cursor, Aider, etc.)
- **Any CI/CD pipeline** with "is it stuck?" decisions
- **Any background process monitoring** where "slow" and "stuck" look identical from outside

## Bias Recommendation

**Default to WAITING + CHECKING** (not killing):

- Killing a working agent = lose 30-60 min, must redo
- Waiting 5 extra min for a stuck agent = lose 5 min, then kill
- Asymmetric cost → always check first
