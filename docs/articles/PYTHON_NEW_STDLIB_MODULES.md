# Python: New Standard Library Modules (3.13–3.15)

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Standard Library, annotationlib, compression, zstd, profiling, Tachyon, math.integer, concurrent.interpreters, asyncio, stdlib, 3.13, 3.14, 3.15
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python 3.13–3.15 added several new standard library modules and deprecated/replaced old ones. This article covers what's new, what to use instead of deprecated tools, and practical usage examples.

| Module/Change                      | Version | Summary                                                   |
| ---------------------------------- | ------- | --------------------------------------------------------- |
| `annotationlib`                    | 3.14    | Introspect deferred annotations                           |
| `compression` + `compression.zstd` | 3.14    | Zstandard compression; unified namespace                  |
| `profiling`                        | 3.15    | New profiling API (replaces `profile`)                    |
| `math.integer` submodule           | 3.15    | Integer-specific math (PEP 791)                           |
| `concurrent.interpreters`          | 3.14    | Subinterpreter API (see `PYTHON_FREE_THREADING_GUIDE.md`) |
| `profile` deprecated               | 3.15    | Removed in 3.17 — use `profiling.tracing`                 |
| `dbm.sqlite3` default              | 3.13    | SQLite is now the default `dbm` backend                   |
| `queue.Queue.shutdown()`           | 3.13    | Clean queue termination                                   |
| `asyncio` CLI tools                | 3.14    | `python -m asyncio ps/pstree`                             |

______________________________________________________________________

## `annotationlib` — Deferred Annotation Introspection (3.14)

With PEP 649/749, annotations are lazily evaluated. `annotationlib` is the standard tool for inspecting them at any evaluation level.

```python
import annotationlib

def greet(name: str, count: int = 1) -> None: ...

# Format.VALUE — fully evaluated types
annotations = annotationlib.get_annotations(greet, format=annotationlib.Format.VALUE)
# {'name': <class 'str'>, 'count': <class 'int'>, 'return': <class 'NoneType'>}

# Format.STRING — raw source text (always works, no evaluation)
annotations = annotationlib.get_annotations(greet, format=annotationlib.Format.STRING)
# {'name': 'str', 'count': 'int', 'return': 'None'}

# Format.FORWARDREF — ForwardRef objects for unresolvable names
annotations = annotationlib.get_annotations(greet, format=annotationlib.Format.FORWARDREF)
```

### When to use each format

| Format       | Use when                                                               |
| ------------ | ---------------------------------------------------------------------- |
| `VALUE`      | You need actual type objects for `isinstance`, runtime checks          |
| `FORWARDREF` | Building type checkers or introspection tools that handle forward refs |
| `STRING`     | Documentation generation, serialization, always-safe introspection     |

### `call_annotate_function()`

For objects that define `__annotate__`:

```python
annotationlib.call_annotate_function(
    obj.__annotate__,
    format=annotationlib.Format.VALUE,
    owner=obj
)
```

______________________________________________________________________

## `compression` / `compression.zstd` (3.14)

Python 3.14 adds a `compression` namespace package that re-exports existing compression modules and adds Zstandard support.

### `compression.zstd` — Zstandard compression

Zstandard (zstd) offers better compression ratios and speed than `gzip`/`bz2` for most workloads.

```python
import compression.zstd as zstd

# Compress bytes
data = b"Hello, world! " * 1000
compressed = zstd.compress(data)
print(f"Original: {len(data)}, Compressed: {len(compressed)}")

# Decompress
original = zstd.decompress(compressed)
assert original == data
```

### Streaming compression with `ZstdCompressor`

```python
from compression.zstd import ZstdCompressor, ZstdDecompressor

# Compress file
cctx = ZstdCompressor(level=3)
with open("input.txt", "rb") as f_in, open("output.zst", "wb") as f_out:
    f_out.write(cctx.compress(f_in.read()))

# Decompress file
dctx = ZstdDecompressor()
with open("output.zst", "rb") as f_in, open("restored.txt", "wb") as f_out:
    f_out.write(dctx.decompress(f_in.read()))
```

### Compression level guide

| Level       | Speed     | Ratio   | Use case                        |
| ----------- | --------- | ------- | ------------------------------- |
| 1           | Very fast | Low     | Real-time, streaming            |
| 3 (default) | Fast      | Good    | General purpose                 |
| 9           | Slow      | High    | Archival, bandwidth-constrained |
| 22          | Very slow | Maximum | Maximum compression             |

### Unified `compression` namespace

The `compression` namespace re-exports existing modules for discoverability:

```python
import compression.gzip    # same as import gzip
import compression.bz2     # same as import bz2
import compression.lzma    # same as import lzma
import compression.zstd    # NEW in 3.14
```

______________________________________________________________________

## `profiling` Module — New Profiling API (3.15)

Python 3.15 introduces the `profiling` module as the official replacement for the deprecated `profile` module.

### `profiling.tracing` — Deterministic profiling (replaces `cProfile`)

```python
import profiling.tracing as pt

# Profile a function
with pt.profile() as p:
    result = expensive_function()

p.print_stats()
p.dump_stats("output.prof")

# Load and display saved stats
stats = pt.load_stats("output.prof")
stats.sort_stats("cumulative")
stats.print_stats(20)   # top 20 functions
```

`profiling.tracing` is a drop-in replacement for `cProfile` with an improved API.

### `profiling.sampling` — Tachyon statistical sampler (3.15)

Tachyon is a **zero-overhead statistical profiler** that attaches to a running Python process without modifying it:

```python
import profiling.sampling as ps

# Profile in-process
with ps.profile(frequency=10_000) as p:   # 10,000 Hz sampling
    result = expensive_function()

p.print_stats()

# Flamegraph output
p.dump_flamegraph("flame.svg")
p.dump_flamegraph("flame.html")   # interactive HTML
```

### Attaching to a running process (zero overhead)

```bash
# Attach to PID without modifying the target process
python -m profiling.sampling attach <PID>

# Continuous profiling
python -m profiling.sampling attach <PID> --duration=30 --output=flame.html
```

The sampler attaches via `sys.remote_exec()` (3.14) — **zero overhead when not attached**.

### `profiling.sampling` vs `profiling.tracing`

|                           | `profiling.tracing`      | `profiling.sampling`                     |
| ------------------------- | ------------------------ | ---------------------------------------- |
| Overhead                  | ~2–10× slowdown          | Zero (when not sampling)                 |
| Accuracy                  | Every call counted       | Statistical (±sampling rate)             |
| Data                      | Call counts + exact time | Wall-clock time, async-aware             |
| Attach to running process | No                       | Yes                                      |
| Flamegraph output         | No                       | Yes                                      |
| Use when                  | Exact call counts needed | Production profiling, performance issues |

### Migration from `profile` / `cProfile`

```python
# Old (deprecated 3.15, removed 3.17)
import cProfile
import pstats

pr = cProfile.Profile()
pr.enable()
expensive()
pr.disable()

stats = pstats.Stats(pr)
stats.sort_stats("cumulative")
stats.print_stats()

# New
import profiling.tracing as pt

with pt.profile() as p:
    expensive()

p.print_stats()
```

______________________________________________________________________

## `math.integer` Submodule — PEP 791 (proposed for 3.15)

> **Status**: PEP 791 is a draft proposal. Verify availability before use.

Proposed new submodule for integer-specific math operations:

```python
import math.integer as mi

# Integer square root (exact)
mi.isqrt(16)       # 4 (equivalent to math.isqrt)
mi.isqrt(17)       # 4 (floor)

# Integer logarithm
mi.ilog2(8)        # 3  — floor(log2(n))
mi.ilog10(1000)    # 3  — floor(log10(n))
mi.ilog(n, base)   # floor(log_base(n))

# Bit operations
mi.bit_count(255)  # 8  — number of set bits (equivalent to int.bit_count())
mi.bit_length(255) # 8  — number of bits needed

# GCD and LCM
mi.gcd(12, 8)      # 4
mi.lcm(4, 6)       # 12

# Check primality
mi.is_prime(17)    # True
mi.is_prime(18)    # False

# Integer power checking
mi.is_perfect_square(16)  # True
mi.is_perfect_square(17)  # False
```

Note: `math.isqrt()`, `math.gcd()`, `math.lcm()` remain in `math` — `math.integer` provides additional integer-focused functions and groups them logically.

______________________________________________________________________

## `queue.Queue.shutdown()` (3.13)

Clean termination for queues used in producer-consumer patterns:

```python
from queue import Queue, ShutDown
import threading

q = Queue()

def producer():
    for item in data_source():
        q.put(item)
    q.shutdown()   # signal no more items

def consumer():
    while True:
        try:
            item = q.get()
            process(item)
        except ShutDown:
            break   # queue is done

t = threading.Thread(target=producer)
t.start()
consumer()
t.join()
```

`q.shutdown(immediate=True)` also wakes all blocked `get()` calls immediately, draining the queue. Without `shutdown()`, producers had to send sentinel values (`None`) to signal completion.

______________________________________________________________________

## `dbm.sqlite3` — Default Backend (3.13)

SQLite is now the default `dbm` backend when creating new databases:

```python
import dbm

# Opens using sqlite3 backend by default (3.13+)
with dbm.open("mydb", "c") as db:
    db["key"] = "value"
    print(db["key"])  # b'value'
```

The `dbm.sqlite3` module can also be used explicitly:

```python
import dbm.sqlite3

with dbm.sqlite3.open("mydb.db", "c") as db:
    db["user:1"] = "alice"
```

Previous backends (`ndbm`, `gdbm`) are still available but no longer the default.

______________________________________________________________________

## `asyncio` Introspection CLI (3.14)

```bash
# List all active tasks in a running asyncio process
python -m asyncio ps <PID>

# Show task tree with parent-child relationships
python -m asyncio pstree <PID>

# Filter by task name
python -m asyncio ps <PID> --filter "fetch_*"
```

The process does not need to be modified — uses `sys.remote_exec()` to inject the inspector.

______________________________________________________________________

## Deprecated Modules Removed in 3.13

The following "dead batteries" (PEP 594) were removed in Python 3.13:

| Removed module | Replacement                         |
| -------------- | ----------------------------------- |
| `aifc`         | Use third-party audio libraries     |
| `cgi`, `cgitb` | Use web frameworks (FastAPI, Flask) |
| `crypt`        | Use `hashlib`, `hmac`, or `bcrypt`  |
| `imghdr`       | Use `filetype` or `python-magic`    |
| `mailcap`      | Use MIME type databases             |
| `msilib`       | Use `pywin32` or Windows SDK tools  |
| `nis`          | Use LDAP libraries                  |
| `nntplib`      | —                                   |
| `ossaudiodev`  | Use `sounddevice` or `pyaudio`      |
| `pipes`        | Use `subprocess`                    |
| `sndhdr`       | Use `filetype`                      |
| `spwd`         | Use `pwd` module                    |
| `sunau`        | Use third-party audio libraries     |
| `telnetlib`    | Use `paramiko` or raw sockets       |
| `uu`           | Use `base64`                        |
| `xdrlib`       | Use `struct`                        |

______________________________________________________________________

## Key Rules

| Rule                                                  | Detail                                                                                                               |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Prefer `profiling.tracing` over pure-Python `profile` | The pure-Python `profile` is deprecated in 3.15; `cProfile` is NOT deprecated — `profiling.tracing` is its successor |
| Use `profiling.sampling` for production profiling     | Zero overhead; attach-by-PID; flamegraph output                                                                      |
| Use `compression.zstd` for new data                   | Better ratio and speed than gzip/bz2 for most workloads                                                              |
| `annotationlib.Format.STRING` always works            | Use when you cannot evaluate annotations safely                                                                      |
| `queue.shutdown()` replaces sentinel patterns         | Cleaner producer-consumer termination                                                                                |
