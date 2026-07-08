# Python Async & Concurrency Guide

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, asyncio, async/await, concurrency, event loop, Task, gather, aiofiles, concurrent.futures, threading, multiprocessing, GIL
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python offers three concurrency models: `asyncio` (cooperative multitasking for I/O-bound work), `threading` (preemptive threads, I/O-bound, limited by the GIL for CPU work), and `multiprocessing` (true parallelism for CPU-bound work). Choose based on the workload.

| Model             | Best For                        | GIL Impact                    |
| ----------------- | ------------------------------- | ----------------------------- |
| `asyncio`         | I/O-bound, many connections     | N/A — single thread           |
| `threading`       | I/O-bound, legacy blocking APIs | Limited for CPU work          |
| `multiprocessing` | CPU-bound, parallel computation | Bypassed — separate processes |

______________________________________________________________________

## asyncio Basics

### Event Loop

```python
import asyncio

async def main():
    print('hello')
    await asyncio.sleep(1)    # yields control to the event loop
    print('world')

asyncio.run(main())           # creates event loop, runs coroutine, closes loop
```

`asyncio.run()` is the entry point for top-level async code (Python 3.7+). Never call it from within a running event loop.

### Coroutines

```python
async def fetch_data(url: str) -> str:
    # await suspends this coroutine until the awaitable completes
    await asyncio.sleep(0)    # yields once; other tasks can run
    return f"data from {url}"
```

A coroutine is not started until awaited or wrapped in a Task.

______________________________________________________________________

## Tasks — Running Concurrently

```python
import asyncio

async def fetch(url):
    await asyncio.sleep(1)    # simulate network I/O
    return f"result:{url}"

async def main():
    # Create tasks — they start immediately, run concurrently
    t1 = asyncio.create_task(fetch('http://a.com'))
    t2 = asyncio.create_task(fetch('http://b.com'))

    result1 = await t1
    result2 = await t2
    return result1, result2

asyncio.run(main())           # takes ~1s, not ~2s
```

### `asyncio.gather` — Fan-Out

```python
async def main():
    urls = ['http://a.com', 'http://b.com', 'http://c.com']
    results = await asyncio.gather(*[fetch(u) for u in urls])
    # results is a list in the same order as the input
    return results
```

`gather` propagates the first exception by default. Use `return_exceptions=True` to collect exceptions as values instead.

### `asyncio.TaskGroup` (Python 3.11+)

```python
async def main():
    async with asyncio.TaskGroup() as tg:
        t1 = tg.create_task(fetch('http://a.com'))
        t2 = tg.create_task(fetch('http://b.com'))
    # all tasks finished here; any exception cancels the group
    return t1.result(), t2.result()
```

Prefer `TaskGroup` over `gather` in 3.11+ — it cancels remaining tasks on first failure and has cleaner error semantics.

______________________________________________________________________

## Async I/O with `aiofiles`

```python
import aiofiles

async def read_file(path: str) -> str:
    async with aiofiles.open(path, 'r', encoding='utf-8') as f:
        return await f.read()

async def write_file(path: str, content: str) -> None:
    async with aiofiles.open(path, 'w', encoding='utf-8') as f:
        await f.write(content)
```

> **Cross-reference**: `async with` requires an async context manager. For the protocol (`__aenter__`/`__aexit__`), see [Python Context Managers Guide](PYTHON_CONTEXT_MANAGERS_GUIDE.md).

______________________________________________________________________

## Running Blocking Code in async Context

Use `loop.run_in_executor` to run blocking (synchronous) code without freezing the event loop.

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

async def main():
    loop = asyncio.get_running_loop()

    # I/O-bound blocking call → thread pool
    with ThreadPoolExecutor() as pool:
        result = await loop.run_in_executor(pool, blocking_io_func, arg1)

    # CPU-bound blocking call → process pool
    with ProcessPoolExecutor() as pool:
        result = await loop.run_in_executor(pool, cpu_bound_func, arg1)
```

`asyncio.to_thread()` (Python 3.9+) is a shorthand for the thread pool case:

```python
result = await asyncio.to_thread(blocking_io_func, arg1)
```

______________________________________________________________________

## `concurrent.futures` — Thread and Process Pools

For non-async code that needs parallelism:

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed

# Thread pool — I/O-bound work
with ThreadPoolExecutor(max_workers=4) as executor:
    futures = [executor.submit(fetch_sync, url) for url in urls]
    results = [f.result() for f in as_completed(futures)]

# Process pool — CPU-bound work
with ProcessPoolExecutor() as executor:
    results = list(executor.map(cpu_task, items))
```

`as_completed` yields futures as they finish (not in submission order).

______________________________________________________________________

## Threading vs Multiprocessing (Comparison)

```text
asyncio        → I/O-bound, cooperative, single thread, lowest overhead
threading      → I/O-bound, preemptive, multiple threads, GIL limits CPU work
multiprocessing → CPU-bound, true parallelism, separate processes, higher overhead
```

For the full `threading` and `multiprocessing` APIs (locks, queues, events, shared memory), see [Python Stdlib Reference](PYTHON_STDLIB_REFERENCE.md).

______________________________________________________________________

## Common Patterns

### Timeout

```python
async def fetch_with_timeout(url, timeout=5.0):
    try:
        async with asyncio.timeout(timeout):   # Python 3.11+
            return await fetch(url)
    except TimeoutError:
        return None

# Pre-3.11 equivalent:
result = await asyncio.wait_for(fetch(url), timeout=5.0)
```

### Semaphore — Limit Concurrency

```python
async def bounded_fetch(sem, url):
    async with sem:
        return await fetch(url)

async def main():
    sem = asyncio.Semaphore(10)    # max 10 concurrent requests
    results = await asyncio.gather(*[bounded_fetch(sem, u) for u in urls])
```

### Queue — Producer/Consumer

```python
async def producer(queue):
    for item in items:
        await queue.put(item)
    await queue.put(None)          # sentinel

async def consumer(queue):
    while (item := await queue.get()) is not None:
        await process(item)
        queue.task_done()

async def main():
    queue = asyncio.Queue(maxsize=20)
    await asyncio.gather(producer(queue), consumer(queue))
```

______________________________________________________________________

## Key Rules

| Rule                                  | Detail                                                                                |
| ------------------------------------- | ------------------------------------------------------------------------------------- |
| Never block the event loop            | No `time.sleep`, no sync I/O inside `async def` — use `asyncio.sleep` and async I/O   |
| `asyncio.run()` at the top level only | Cannot be called from within a running loop                                           |
| Use `TaskGroup` in 3.11+              | Better cancellation semantics than `gather`                                           |
| CPU-bound work → process pool         | Threading does not bypass the GIL for CPU-intensive Python code                       |
| `await` does not mean parallel        | Two consecutive `await` calls run sequentially; use tasks or `gather` for concurrency |
