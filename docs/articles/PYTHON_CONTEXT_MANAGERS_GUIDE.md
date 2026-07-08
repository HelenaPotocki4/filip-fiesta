# Python Context Managers Guide

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Context Managers, with statement, __enter__, __exit__, contextlib, @contextmanager, async context managers, __aenter__, __aexit__, resource management
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Context managers enforce resource acquisition and release via the `with` statement. They guarantee cleanup even when exceptions occur, replacing `try/finally` boilerplate.

______________________________________________________________________

## The Protocol: `__enter__` / `__exit__`

```python
class ManagedFile:
    def __init__(self, path, mode='r'):
        self.path = path
        self.mode = mode

    def __enter__(self):
        self.file = open(self.path, self.mode)
        return self.file          # bound to the 'as' target

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.file.close()
        # Return True to suppress the exception; False/None to propagate
        return False

with ManagedFile('data.txt') as f:
    content = f.read()
# file is closed here regardless of exceptions
```

`__exit__` receives three arguments: the exception type, value, and traceback (all `None` if no exception occurred).

______________________________________________________________________

## `@contextmanager` — Generator-Based Shorthand

`contextlib.contextmanager` lets you write a context manager as a generator function. Everything before `yield` is the enter logic; everything after is the exit logic.

```python
from contextlib import contextmanager

@contextmanager
def managed_file(path, mode='r'):
    f = open(path, mode)
    try:
        yield f             # value bound to the 'as' target
    finally:
        f.close()           # always runs

with managed_file('data.txt') as f:
    content = f.read()
```

Use `try/finally` around the `yield` to guarantee cleanup. If you omit the `try`, exceptions from the body will skip cleanup.

______________________________________________________________________

## `contextlib` Utilities

```python
from contextlib import suppress, nullcontext, ExitStack

# suppress — silently ignore specific exceptions
with suppress(FileNotFoundError):
    os.remove('maybe-missing.txt')

# nullcontext — no-op context manager (useful for optional context managers)
cm = managed_file('x.txt') if condition else nullcontext()
with cm as f:
    ...

# ExitStack — manage a dynamic number of context managers
with ExitStack() as stack:
    files = [stack.enter_context(open(p)) for p in paths]
    # all files closed on exit
```

______________________________________________________________________

## Async Context Managers: `__aenter__` / `__aexit__`

Async context managers use `async with` and implement `__aenter__` and `__aexit__` as coroutines.

```python
import aiofiles

class AsyncManagedFile:
    def __init__(self, path):
        self.path = path

    async def __aenter__(self):
        self.file = await aiofiles.open(self.path, 'r')
        return self.file

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.file.close()
        return False

async def read_file(path):
    async with AsyncManagedFile(path) as f:
        return await f.read()
```

### Generator-Based Async Context Manager

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def async_managed_file(path):
    f = await aiofiles.open(path, 'r')
    try:
        yield f
    finally:
        await f.close()

async def process():
    async with async_managed_file('data.txt') as f:
        content = await f.read()
```

> **Cross-reference**: For how async context managers are used inside `asyncio` coroutines and tasks, see [Python Async & Concurrency Guide](PYTHON_ASYNC_CONCURRENCY_GUIDE.md).

______________________________________________________________________

## Common Patterns

### Database Transaction

```python
@contextmanager
def transaction(conn):
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise

with transaction(db_conn) as conn:
    conn.execute("INSERT INTO ...")
```

### Temporary Directory

```python
import tempfile, shutil

@contextmanager
def temp_dir():
    path = tempfile.mkdtemp()
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)

with temp_dir() as tmpdir:
    # work in tmpdir
    pass
# directory deleted
```

### Timer

```python
import time
from contextlib import contextmanager

@contextmanager
def timer(label='elapsed'):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f'{label}: {time.perf_counter() - start:.3f}s')

with timer('sort'):
    data.sort()
```

______________________________________________________________________

## Key Rules

| Rule                                              | Detail                                                          |
| ------------------------------------------------- | --------------------------------------------------------------- |
| Always use `try/finally` in `@contextmanager`     | Exceptions from the body skip code after `yield` if not guarded |
| `__exit__` returning `True` suppresses exceptions | Use deliberately; default is `False`/`None` (propagate)         |
| `async with` requires `__aenter__`/`__aexit__`    | Regular context managers cannot be used with `async with`       |
| Prefer `@contextmanager` over class form          | Less boilerplate for simple cases                               |

______________________________________________________________________

## Quick Reference

```python
# Class form
class CM:
    def __enter__(self): return resource
    def __exit__(self, *exc): return False   # propagate exceptions

# Generator form
@contextmanager
def cm():
    try:
        yield resource
    finally:
        cleanup()

# Async generator form
@asynccontextmanager
async def acm():
    try:
        yield resource
    finally:
        await async_cleanup()
```

Prefer the `@contextmanager` / `@asynccontextmanager` generator form for simple cases — the class form is only necessary when you need `__enter__` to return `self` or to subclass an existing context manager.
