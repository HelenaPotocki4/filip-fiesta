# TM #26: A 2-Second Debounce Is Not a Concurrency Guard

**Date**: 2026-05-30

**Problem**: Adding 2 articles to the knowledge base caused 4 simultaneous `build_index()` calls. Each call loaded the ~200 MB embedding model and embedded 1856 chunks. 4 concurrent runs → 700 MB–10 GB RAM spike → PC froze. User had to force-kill all processes.

**Root Cause**: Two compounding mistakes:

1. **Debounce ≠ concurrency guard.** A 2-second debounce coalesces events *within* a burst. It does not prevent two bursts separated by >2s from each firing a full run. Git operations on 2 articles (save → stage → commit, repeated twice) easily span 4+ seconds.
1. **No lock on the actual work.** `_rebuild_lock` only protected the timer handle — not `build_index()` itself. Once both debounce timers fired, nothing stopped them from running simultaneously.

**Solution**: Pair debounce with a non-blocking work lock + dirty bit. See \[[PYTHON_WATCHDOG_COALESCING_REBUILD_PATTERN]\].

**DO:** Debounce timer (reduces trigger count) **+** non-blocking lock on the work function (prevents concurrent runs)
**DON'T:** Assume a short debounce is sufficient to prevent concurrent expensive background work

**Impact**: PC freeze. User had to kill all processes and restart. Daily-use OneDrive launcher (`--no-watch --fts-only`) was unaffected — the freeze only occurred in the `start.ps1 -ShowLog` full-mode test run.

**Signal to watch for**: Any background worker that (a) loads a large model or (b) writes to a shared resource (SQLite, file, cache) needs an explicit concurrency guard — not just a debounce.
