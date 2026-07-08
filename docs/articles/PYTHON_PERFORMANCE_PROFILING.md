# Python Performance & Profiling

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Performance, Profiling, cProfile, timeit, line_profiler, memory_profiler, optimization, __slots__, locals, builtins, benchmarking
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Measure before optimizing. Python offers several profiling tools at different granularities: `cProfile` for function-level call counts and times, `timeit` for micro-benchmarks, `line_profiler` for per-line timing, and `memory_profiler` for memory usage.

______________________________________________________________________

## `cProfile` — Function-Level Profiling

```python
import cProfile
import pstats

# Profile a function call
cProfile.run('my_function()', sort='cumulative')

# Profile to file, then analyze
cProfile.run('my_function()', filename='output.prof')

stats = pstats.Stats('output.prof')
stats.sort_stats('cumulative')
stats.print_stats(20)          # top 20 functions
stats.print_callers('my_function')
```

From the command line:

```bash
python -m cProfile -s cumulative my_script.py
python -m cProfile -o output.prof my_script.py
```

Key columns: `ncalls` (call count), `tottime` (time in function, excluding callees), `cumtime` (total time including callees). Focus on high `cumtime` functions.

______________________________________________________________________

## `timeit` — Micro-Benchmarks

```python
import timeit

# Quick one-liner
timeit.timeit('x = [i**2 for i in range(100)]', number=10000)

# With setup
timeit.timeit(
    stmt='result = sorted(data)',
    setup='data = list(range(1000, 0, -1))',
    number=10000
)

# Timer object for repeated runs
t = timeit.Timer(
    stmt=lambda: sorted(list(range(1000, 0, -1)))
)
times = t.repeat(repeat=5, number=1000)
print(f'min: {min(times):.4f}s')
```

From the command line:

```bash
python -m timeit -n 10000 '[i**2 for i in range(100)]'
```

Use `min()` of multiple runs — system noise inflates individual measurements.

______________________________________________________________________

## `line_profiler` — Per-Line Timing

```bash
pip install line-profiler
```

```python
from line_profiler import profile

@profile
def process_data(items):
    results = []
    for item in items:
        transformed = heavy_transform(item)
        results.append(transformed)
    return results
```

```bash
kernprof -l -v my_script.py
```

Output shows time per line. Useful for identifying which specific lines inside a hot function are slow.

______________________________________________________________________

## `memory_profiler` — Memory Usage

```bash
pip install memory-profiler
```

```python
from memory_profiler import profile

@profile
def load_data(path):
    with open(path) as f:
        data = f.read()
    lines = data.splitlines()
    records = [parse(line) for line in lines]
    return records
```

```bash
python -m memory_profiler my_script.py
```

Output shows memory increment per line (MiB). Look for lines with large positive increments.

______________________________________________________________________

## `__slots__` — Reduce Instance Memory

By default, Python instances store attributes in a `__dict__`. `__slots__` replaces this with a fixed array, saving memory for classes with many instances.

```python
# Without __slots__
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

# With __slots__ — no __dict__, saves ~50-200 bytes per instance
class Point:
    __slots__ = ('x', 'y')

    def __init__(self, x, y):
        self.x = x
        self.y = y

# Cannot add arbitrary attributes
p = Point(1, 2)
p.z = 3            # AttributeError
```

Use `__slots__` when creating large numbers of instances of a simple class.

______________________________________________________________________

## Common Optimization Idioms

### Use Local Variables in Hot Loops

Attribute lookups and global variable access are slower than local variable access.

```python
# Slow — repeated attribute lookup
import math
results = [math.sqrt(x) for x in data]

# Faster — cache the function in a local
sqrt = math.sqrt
results = [sqrt(x) for x in data]
```

### String Joining

```python
# Slow — creates a new string object at every +=
result = ''
for s in items:
    result += s

# Fast — join builds the string once
result = ''.join(items)
```

### List Comprehensions Over `append` Loops

```python
# Slower
result = []
for x in data:
    result.append(x * 2)

# Faster — comprehension avoids per-call append overhead
result = [x * 2 for x in data]
```

### `set` for Membership Tests

```python
# O(n) per lookup
valid = ['admin', 'editor', 'viewer']
if role in valid: ...

# O(1) per lookup
valid = {'admin', 'editor', 'viewer'}
if role in valid: ...
```

### `collections.deque` for Queues

```python
from collections import deque

# list.pop(0) is O(n) — shifts all elements
queue = []
queue.pop(0)

# deque.popleft() is O(1)
queue = deque()
queue.popleft()
```

### Generator Expressions for Large Data

```python
# Builds the entire list in memory
total = sum([x**2 for x in range(10_000_000)])

# Generator evaluates lazily — constant memory
total = sum(x**2 for x in range(10_000_000))
```

______________________________________________________________________

## Profiling Workflow

```text
1. Measure baseline     → cProfile to find hotspots
2. Identify bottleneck  → line_profiler on hot functions
3. Check memory         → memory_profiler if allocation is high
4. Apply fix            → one change at a time
5. Benchmark fix        → timeit before/after
6. Re-profile           → confirm improvement, find next bottleneck
```

______________________________________________________________________

## Quick Reference

| Tool                                                      | Scope                      | When to Use                                |
| --------------------------------------------------------- | -------------------------- | ------------------------------------------ |
| `cProfile` (stable) / `profiling.tracing` (proposed 3.15) | Function calls             | First pass — find which functions are slow |
| `timeit`                                                  | Single expression          | Micro-benchmark a specific operation       |
| `line_profiler`                                           | Per line                   | Drill into a known hot function            |
| `memory_profiler`                                         | Per line (memory)          | Find memory allocation hotspots            |
| `profiling.sampling` (Tachyon)                            | Statistical, attach-by-PID | Production profiling, zero overhead        |
| `__slots__`                                               | Class instances            | Reduce memory for many instances           |

______________________________________________________________________

## New Profiling API (proposed for 3.15) — `profiling` Module

> **Note**: The `profiling` module and the Tachyon sampler are proposed for Python 3.15 (in active development). Verify availability in your installed version before migrating away from `cProfile`.

Python 3.15 introduces the `profiling` module as the replacement for the deprecated `profile`/`cProfile` modules.

**The pure-Python `profile` module is deprecated in Python 3.15 and targeted for removal in 3.17. `cProfile` (the C-accelerated profiler) is not deprecated — it is the basis for `profiling.tracing`. The `pstats` module follows `profile`'s deprecation timeline.**

### `profiling.tracing` — Drop-in replacement for `cProfile`

```python
import profiling.tracing as pt

# Context manager API (new, cleaner)
with pt.profile() as p:
    result = expensive_function()

p.print_stats()
p.dump_stats("output.prof")

# Load and analyze saved stats
stats = pt.load_stats("output.prof")
stats.sort_stats("cumulative")
stats.print_stats(20)
```

```bash
# Command line
python -m profiling.tracing -s cumulative my_script.py
python -m profiling.tracing -o output.prof my_script.py
```

### `profiling.sampling` — Tachyon Statistical Profiler (3.15)

Zero-overhead statistical profiler. Key difference from `cProfile`: **no slowdown when not sampling**.

```python
import profiling.sampling as ps

# In-process profiling
with ps.profile(frequency=10_000) as p:   # 10,000 Hz
    result = expensive_function()

p.print_stats()
p.dump_flamegraph("flame.html")   # interactive HTML flamegraph
```

**Attach to a running process without modifying it:**

```bash
# Attach by PID
python -m profiling.sampling attach <PID> --duration=30 --output=flame.html

# Continuous sampling
python -m profiling.sampling attach <PID>
```

Maximum sampling rate: up to **1,000,000 Hz**. The sampler is async-aware — coroutines appear correctly in the flamegraph.

### Migration from `cProfile`

```python
# Old — deprecated 3.15, removed 3.17
import cProfile, pstats
pr = cProfile.Profile()
pr.enable(); expensive(); pr.disable()
pstats.Stats(pr).sort_stats("cumulative").print_stats()

# New
import profiling.tracing as pt
with pt.profile() as p:
    expensive()
p.print_stats()
```

The pure-Python `profile` module is deprecated in 3.15 and targeted for removal in 3.17; `cProfile` (the C extension) is not deprecated. The `profiling.tracing` API shown above is a cleaner alternative to the `cProfile` + `pstats` combo for new code.
