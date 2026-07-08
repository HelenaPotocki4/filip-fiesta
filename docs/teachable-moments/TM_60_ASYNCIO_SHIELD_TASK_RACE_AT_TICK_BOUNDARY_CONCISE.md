# TM-60: asyncio.shield + wait_for — Task Result Silently Dropped at Exact Timeout Tick

**Category**: Python / Async\
**Severity**: 🟡 Medium (silent data loss — expansion result never sent to client)\
**Date Added**: 2026-06-02

______________________________________________________________________

## What Happened

A keepalive loop used `asyncio.wait_for(asyncio.shield(expand_task), timeout=15)` to send heartbeats while waiting for a long-running expansion task:

```python
while not expand_task.done():
    try:
        await asyncio.wait_for(asyncio.shield(expand_task), timeout=15.0)
    except asyncio.TimeoutError:
        yield json.dumps({"keepalive": True}) + "\n"
variants, exp_ms = expand_task.result()  # ← assumed to be reachable after loop
```

When the task completes at the **exact** 15 s tick boundary, Python's event loop can schedule the task's completion callback and the `wait_for` timeout callback in the same loop iteration. Depending on execution order:

1. `asyncio.TimeoutError` is raised (timeout fires)
1. `expand_task.done()` becomes `True` (task also completed)
1. The `while` condition is now `False`, so the loop exits via the `except` branch
1. `expand_task.result()` is reached and would return correctly — **but only if the code actually reaches that line**

In the original code the `result()` call was **after** the loop. If the `except` branch had any early-`return` or error path, the result could be missed. More subtly: if the outer loop `continue`s or the loop exits cleanly after the exception, the fall-through to `result()` may not happen at all in refactored variants.

______________________________________________________________________

## The Fix

After the keepalive `while` loop exits, **always re-check unconditionally** whether the task completed and recover its result:

```python
variants: list[str] = []
exp_ms: int = 0

while not expand_task.done():
    try:
        await asyncio.wait_for(asyncio.shield(expand_task), timeout=15.0)
        break  # task completed cleanly inside a tick — exit loop
    except asyncio.TimeoutError:
        yield json.dumps({"keepalive": True}) + "\n"

# Always recover the result after the loop — handles normal completion AND
# the race where TimeoutError fires at the exact same tick as task completion.
if expand_task.done():
    try:
        variants, exp_ms = expand_task.result()
    except Exception:
        pass  # expansion failed — proceed with base results
```

The key insight: after `asyncio.wait_for` raises `TimeoutError`, the **shielded task may already be done**. Never rely on "loop exits only when task is done" — it can also exit after `break` (clean) or via the `except` branch when task raced with timeout.

______________________________________________________________________

## Rule

> After any `asyncio.wait_for(asyncio.shield(task), ...)` keepalive loop, **always check `task.done()` unconditionally** to recover the result. Do not rely on loop-exit semantics to guarantee the result line is reached.

______________________________________________________________________

## Related

- `knowledge-mcp-server/server.py` — `POST /search/stream` → `_generate()` inner function, keepalive loop
- `PYTHON_ASYNC_CONCURRENCY_GUIDE.md` — asyncio task lifecycle
- TM-59 — asyncio.get_event_loop() deprecated pattern
