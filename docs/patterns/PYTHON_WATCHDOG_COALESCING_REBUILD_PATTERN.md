# Python: Watchdog Coalescing Rebuild Pattern (Non-Blocking Lock + Dirty Bit)

**Category**: Pattern
**Date Added**: 2026-05-30
**Status**: Active
**Tags**: Python, Threading, Watchdog, File Watcher, Concurrency, Background Work, Coalescing, Debounce, SQLite, Build Index

______________________________________________________________________

## Problem

A background worker (watchdog re-indexer, cache warmer, etc.) is triggered by file-system events. Multiple events arrive in rapid succession — e.g., a git commit touching 10 files, or a user adding 2 articles. Without a concurrency guard, each trigger spawns a full run concurrently. For expensive work (loading ML models, full re-indexing), 4 simultaneous runs → catastrophic RAM spike → system freeze.

**Two-event scenario that breaks naive debouncing:**

1. User adds articles A and B via separate git commits spaced >debounce apart
1. Debounce fires once for A, once for B — both call the worker simultaneously
1. Each worker loads the 150-200 MB embedding model and indexes 1856 chunks
1. 4 simultaneous runs → 700 MB–10 GB RAM → PC freezes

## Why "Skip If Busy" Alone Is Insufficient

A simple non-blocking lock acquire (skip if busy) prevents concurrent runs, but can permanently miss updates:

```
Thread A (running build): checks "if not _index_pending" → sees False → about to break
Thread B (new trigger):   sets _index_pending = True, fails acquire → returns
Thread A:                 breaks out of loop
```

Article B is now never indexed until the next manual file save. The TOCTOU gap between the read and the break is the problem.

## Solution: Non-Blocking Lock + Protected Dirty Bit

```python
# Module-level globals
_index_lock = threading.Lock()          # held for entire build_index() duration
_index_pending = False                  # set when trigger arrives while build is running
_index_pending_lock = threading.Lock()  # closes the TOCTOU race on _index_pending

def _rebuild_and_unload():
    global _index_pending
    if not _index_lock.acquire(blocking=False):
        # Build already running — mark dirty so it loops once more after finishing.
        # unload_model() is NOT called here; the running build's finally handles it.
        with _index_pending_lock:
            _index_pending = True
        return
    try:
        while True:
            with _index_pending_lock:
                _index_pending = False         # clear before building — not after
            try:
                build_index(...)
            except Exception as exc:
                print(f"Re-index failed: {exc}")
                break  # don't retry on error; next file event re-triggers
            with _index_pending_lock:
                if not _index_pending:
                    break
            # new event arrived during this run — loop once to catch it
    finally:
        _index_lock.release()
        unload_model()
        schedule_idle_unload()
```

**Key insight:** Clear `_index_pending` BEFORE calling the build (not after). This way any event that arrives DURING the build sets the flag, and the post-build check sees it correctly.

## Why This Works

| Thread A (build running)                                          | Thread B (new trigger)                                    |
| ----------------------------------------------------------------- | --------------------------------------------------------- |
| `acquire()` → succeeds                                            | `acquire(blocking=False)` → fails                         |
| `with _index_pending_lock: _index_pending = False`                |                                                           |
| `build_index()` running...                                        | `with _index_pending_lock: _index_pending = True; return` |
| `with _index_pending_lock: if not _index_pending` → False → loops |                                                           |
| `_index_pending = False` again                                    |                                                           |
| `build_index()` runs again                                        |                                                           |
| `if not _index_pending` → True → breaks                           |                                                           |
| `finally: lock.release()`                                         |                                                           |

Article B is caught on the second build. At most 2 total runs back-to-back.

## The "At Most 2 Runs" Guarantee

- If no events arrive during the build → 1 run total
- If events arrive during the build → 1 extra catch-up run → 2 runs total
- If events arrive during the catch-up run → the 2nd run reads the latest state from disk anyway (full re-index), so those changes are included
- No unbounded looping possible

## Debounce Interaction

Pair with a debounce timer to reduce the number of triggers from rapid-fire events:

```python
_rebuild_timer: threading.Timer | None = None
_rebuild_lock = threading.Lock()  # protects _rebuild_timer handle only

class _KBWatcher(FileSystemEventHandler):
    def on_any_event(self, event):
        if not str(event.src_path).endswith(".md"):
            return
        global _rebuild_timer
        with _rebuild_lock:
            if _rebuild_timer is not None:
                _rebuild_timer.cancel()
            _rebuild_timer = threading.Timer(5.0, _rebuild_and_unload)
            _rebuild_timer.start()
```

**Debounce value:** 5 seconds covers multi-step git operations (save → stage → commit) arriving as a single burst. 2 seconds is too short for batch git operations. 10+ seconds feels sluggish for interactive editing.

## Global vs Local Scope

All concurrency state (`_index_lock`, `_index_pending`, `_index_pending_lock`, `_rebuild_timer`, `_rebuild_lock`) must be at **module level**. If some are locals in a function closure and others are globals, `global` declarations in nested functions won't work for the locals — requiring inconsistent `nonlocal` vs `global` usage, which is fragile.

## When to Use

- File-system watcher triggers expensive background work (re-indexing, cache warm, asset compilation)
- Work is a full scan (not incremental) — re-running covers all changes since last run
- Concurrent runs would cause memory spikes, database corruption, or race conditions
- Reload latency for the 2nd run is acceptable (seconds to minutes)

## Related Patterns

- \[[PYTHON_MODEL_TTL_UNLOAD_PATTERN]\] — unload the ML model after indexing + after idle TTL
