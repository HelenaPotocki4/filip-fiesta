# TM #39: Slow Agent ≠ Stuck Agent — Check Before Killing

**Date**: 2026-03-21
**Impact**: Almost killed a working agent doing 45 min of valid work
**Category**: Delegation / Agent Monitoring

## Problem

Tier 2 agent ran for 40+ minutes with `total_turns: 0`. Assumed it was stuck in a compilation loop. Created TM #38 and were about to stop it — but it completed successfully with 31 files, 3,000+ lines, 0 errors.

## Root Cause

Misread `total_turns: 0` as "no progress." In reality, it means "still on first turn" — the agent was doing everything in one massive turn (code generation + compilation + test creation). Large turns on premium models (opus) can legitimately take 30-60 minutes.

## How to Distinguish Stuck vs Slow

| Signal        | Stuck                                | Slow (Working)                    |
| ------------- | ------------------------------------ | --------------------------------- |
| `total_turns` | Keeps incrementing with no new files | 0 (still on first large turn)     |
| Disk activity | Same files modified repeatedly       | New files appearing over time     |
| Pattern       | Error → "fix" → same error → repeat  | Steady file creation              |
| Duration      | Any length with no progress          | 30-60 min for 20+ files is normal |

## Diagnostic Before Killing

```powershell
# Check if agent is producing new files
git status --short | Measure-Object  # Are new files appearing?

# Check disk activity (run twice, 5 min apart)
Get-ChildItem -Recurse -File | Sort-Object LastWriteTime -Descending | Select-Object -First 5

# Check read_agent output
# total_turns: 0 = still working on first turn (possibly OK)
# total_turns: 5+ with no new output = likely stuck
```

## Decision Rule

```
Agent running > 30 min?
  ├── Check disk: new files appearing? → WAIT (agent is working)
  ├── Check disk: same files, same timestamps → STUCK (kill it)
  └── total_turns > 3 with repeated errors → STUCK (kill it)
```

## DO / DON'T

✅ **DO:** Check disk activity before killing; compare file timestamps 5 min apart; understand `total_turns: 0` = first turn in progress
✅ **DO:** Set expectations — 20+ files on opus can take 30-60 min legitimately
✅ **DO:** Use `read_agent` to check turn count vs output

❌ **DON'T:** Kill agents based on elapsed time alone
❌ **DON'T:** Assume `total_turns: 0` means "no progress"
❌ **DON'T:** Create fix TMs before confirming the problem exists (we created TM #38 pre-emptively — valid but the diagnosis was wrong)

## Cost of Getting It Wrong

- **Kill a working agent**: Lose 30-60 min of opus work, must redo manually
- **Wait for a stuck agent**: Waste 10-15 min waiting, but can check and kill later

**Bias should be toward waiting + checking**, not killing.
