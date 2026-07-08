# Python: Free-Threading, Subinterpreters & the GIL (3.13–3.14)

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, GIL, Free Threading, Subinterpreters, concurrent.interpreters, InterpreterPoolExecutor, JIT, asyncio, multiprocessing, concurrency, PEP 703, PEP 734
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python 3.13 introduced two experimental features that change Python's multi-core story:

1. **Free-threaded builds** (PEP 703) — a `python3.13t` build that runs without the GIL
1. **Experimental JIT** (PEP 744) — a copy-and-patch JIT compiler

Python 3.14 added:

3. **`concurrent.interpreters`** (PEP 734) — subinterpreters as a standard concurrency primitive, enabling true CPU parallelism without the `t` build

This article explains what these are, when to use them, and how they fit alongside `asyncio`, `threading`, and `multiprocessing`.

______________________________________________________________________

## Background: The GIL

The **Global Interpreter Lock (GIL)** is a mutex that prevents multiple Python threads from executing Python bytecode simultaneously. It exists to protect CPython's memory management (reference counting) from race conditions.

The GIL means:

- **I/O-bound code**: threads work fine — the GIL is released during I/O waits
- **CPU-bound code**: threads don't scale across cores — only one thread runs at a time
- **Multiprocessing**: works around the GIL by using separate processes (no shared GIL)

______________________________________________________________________

## Free-Threaded Python (`python3.13t`) — PEP 703

The free-threaded build is a **separate binary** (`python3.13t` on Unix, `python3.13t.exe` on Windows). It is an experimental opt-in, not the default.

```bash
# Check if running free-threaded
python3.13t -c "import sys; print(sys._is_gil_enabled())"
# False  — GIL is off by default in the t build

# Force GIL back on at startup
PYTHON_GIL=1 python3.13t script.py

# Or at runtime
import sys
sys._is_gil_enabled()          # False in t build
sys._set_gil_enabled(True)     # Force GIL on at runtime
```

### What free-threading enables

```python
import threading
import time

counter = 0

def increment():
    global counter
    for _ in range(1_000_000):
        counter += 1  # UNSAFE without GIL — use locks in real code

threads = [threading.Thread(target=increment) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
# In free-threaded build: all 4 threads run in parallel on 4 cores
# In standard build: threads take turns (GIL), effectively single-core
```

**Important**: Without the GIL, shared mutable state requires explicit synchronization (`threading.Lock`, `threading.RLock`, etc.). The GIL previously provided implicit protection.

### Status

Free-threaded Python is **experimental**. Many C extensions are not yet thread-safe without the GIL. Use it for isolated CPU-bound workloads or testing — not for production code depending on third-party C extensions.

______________________________________________________________________

## Experimental JIT Compiler — PEP 744 (3.13)

The JIT is enabled at compile time or at runtime:

```bash
# Build with JIT enabled
./configure --enable-experimental-jit

# Or control at runtime
PYTHON_JIT=0  # disable (default if built without JIT)
PYTHON_JIT=1  # enable if available
```

The 3.13 JIT uses a **copy-and-patch** strategy: specialized bytecode is copied from a template and patched with runtime values. It is not a full tracing JIT.

**Expected speedup**: 2–5% on typical workloads in 3.13. More aggressive optimizations planned for future releases.

______________________________________________________________________

## `concurrent.interpreters` — PEP 734 (3.14)

This module provides **subinterpreters** as a standard concurrency tool. Each interpreter is an isolated Python state — separate GIL, separate heap, separate modules. They communicate via `channels`.

```python
import concurrent.interpreters as ci

# Create a subinterpreter
interp = ci.create()

# Run code in it
interp.exec("import math; result = math.sqrt(2)")

# Destroy when done
interp.close()
```

### `InterpreterPoolExecutor` — CPU parallelism without multiprocessing

> **Note**: Verify the import path against your installed Python 3.14 version. It may be `from concurrent.futures import InterpreterPoolExecutor` or `from concurrent.interpreters import InterpreterPoolExecutor` depending on the final placement.

```python
from concurrent.futures import InterpreterPoolExecutor  # verify import path

def cpu_task(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i
    return total

with InterpreterPoolExecutor(max_workers=4) as pool:
    futures = [pool.submit(cpu_task, 1_000_000) for _ in range(4)]
    results = [f.result() for f in futures]
```

Each worker runs in its own subinterpreter with its own GIL — true CPU parallelism in a single process. No `pickle` serialization of objects (only simple types over channels), no fork overhead.

### Communicating between interpreters

```python
import concurrent.interpreters as ci

# Channels are the IPC mechanism
channel = ci.create_channel()

interp = ci.create()
interp.exec(f"""
import concurrent.interpreters as ci
ch = ci.open_channel({channel.id})
ch.send(42)
""")

value = channel.recv()  # 42
interp.close()
```

### Limitations

- Only **channel-serializable types** pass between interpreters: `int`, `float`, `str`, `bytes`, `bool`, `None`, `tuple` of these
- No shared objects — each interpreter has its own heap
- Third-party C extensions must explicitly support subinterpreters (many don't yet in 3.14)
- Higher memory overhead than threads (each interpreter loads its own stdlib state)

______________________________________________________________________

## When to Use Which Concurrency Model

| Scenario                       | Best tool                 | Why                                            |
| ------------------------------ | ------------------------- | ---------------------------------------------- |
| I/O-bound (network, disk, DB)  | `asyncio`                 | No GIL concern; no overhead                    |
| I/O-bound with blocking libs   | `threading`               | GIL released during I/O                        |
| CPU-bound, complex objects     | `multiprocessing`         | Full process isolation, pickle-based IPC       |
| CPU-bound, simple data         | `InterpreterPoolExecutor` | Lighter than processes, no GIL between interps |
| CPU-bound, C extensions unsafe | `multiprocessing`         | Safest isolation                               |
| Truly parallel threads (3.13+) | `python3.13t` free build  | Experimental — shared memory, needs locks      |

```text
asyncio          — single thread, cooperative, best for async I/O
threading        — multiple threads, GIL limits CPU parallelism
multiprocessing  — multiple processes, full isolation, serialization cost
subinterpreters  — multiple interpreters, one process, channel IPC, no GIL between them
free threads     — multiple threads, no GIL, requires lock discipline
```

### Decision tree

```text
Is the bottleneck I/O?
  └─ Yes → asyncio (preferred) or threading
  └─ No (CPU-bound)
      └─ Need complex shared objects? → multiprocessing
      └─ Simple data, lower overhead? → InterpreterPoolExecutor (3.14+)
      └─ Experimenting with true parallel threads? → python3.13t (experimental)
```

______________________________________________________________________

## asyncio Introspection CLI (3.14)

Python 3.14 adds a built-in asyncio inspector:

```bash
# List running async tasks in a process
python -m asyncio ps <PID>

# Show task tree
python -m asyncio pstree <PID>
```

Useful for debugging hung asyncio programs without modifying the source.

______________________________________________________________________

## `sys.remote_exec()` — Safe External Debugger Attachment (3.14)

```python
import sys

# Attach a script to another running Python process
sys.remote_exec(pid, "/path/to/debug_script.py")
```

Zero-overhead when not in use (no polling thread). Works with both standard and free-threaded builds. Foundation for the asyncio inspector CLI.

______________________________________________________________________

## Key Rules

| Rule                                                   | Detail                                                                                   |
| ------------------------------------------------------ | ---------------------------------------------------------------------------------------- |
| Don't use free-threading in production yet (3.13/3.14) | Third-party C extensions may not be thread-safe without GIL                              |
| Use `InterpreterPoolExecutor` for CPU work             | Lighter than `multiprocessing`, available in 3.14+, no GIL between interpreters          |
| Free-threaded code needs explicit locks                | The GIL previously protected shared state — without it, you must use `threading.Lock`    |
| `asyncio` is still the right choice for I/O            | Free-threading doesn't help I/O-bound work                                               |
| Channel IPC accepts only simple types                  | `int`, `float`, `str`, `bytes`, `bool`, `None`, `tuple` of these — not arbitrary objects |
| Check `sys._is_gil_enabled()` for diagnostics          | Returns `False` in a `t` build with GIL disabled                                         |
