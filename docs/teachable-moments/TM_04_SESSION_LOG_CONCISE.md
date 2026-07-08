# Teachable Moment #4: Session Log Reading Failure — Wrong Status Report (Feb 11, 2026)

**This is the CONCISE version for copilot-instructions.md**\
**Full narrative**: `docs/articles/teachable-moments/TM_04_SESSION_LOG_READING_FAILURE.md`

______________________________________________________________________

## 🚨 THE PROBLEM

Agent scanned a 3,421-line SESSION_LOG.md and reported "implementation not started."

**Reality**: Core implementation was COMPLETE — a later entry on the same day said so.

**User's reaction**: "I see that 1 hour ago there is an update on session log"

______________________________________________________________________

## 🔍 ROOT CAUSE

**Didn't read ACTIVE WORK first. Scanned middle sections at random.**

- Read entry at line 192–256: "Phase A spec ready, implementation NOT started"
- Missed entry at line 260–314: "Phase A CORE COMPLETE" (same day, 1 hour later)
- Large log + random scan = stale status reported as current

______________________________________________________________________

## ✅ THE SOLUTION

**Always read ACTIVE WORK first. Never scan a large log randomly.**

```text
❌ WRONG: Scan 3,000 lines randomly → report outdated status
✅ CORRECT: ACTIVE WORK (50 lines) → recent sessions (200 lines) → done
```

Reading order:
1. `## ACTIVE WORK` section — single source of truth for current state
2. Most recent session entry — what happened last
3. Archive only if earlier context is needed

______________________________________________________________________

## 📚 DO'S

- ✅ **Check ACTIVE WORK first** — always, every session resume
- ✅ **Compress logs proactively** — when >500 lines; keep <300 ideal
- ✅ **Update ACTIVE WORK after each session** — keeps it current and trustworthy
- ✅ **Read top-down** — most recent session is at the bottom; read from there upward

______________________________________________________________________

## ❌ DON'TS

- ❌ **Scan middle sections first** — stale entries look identical to current ones
- ❌ **Let SESSION_LOG grow to 3,000+ lines** — scanning becomes unreliable
- ❌ **Report status without checking ACTIVE WORK** — even if you read recent sessions
- ❌ **Assume chronological order** — entries may be in any order in a bloated log

______________________________________________________________________

**Created**: Feb 11, 2026\
**Impact**: HIGH — Wrong status report derails the entire session start\
**Status**: Concise version for instructions; full incident in full article

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_04_SESSION_LOG_READING_FAILURE.md`
- 🔗 Related pattern: `docs/articles/SESSION_LOG_COMPRESSION_QUICK_REF.md`
