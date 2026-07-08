# Python: Large Model TTL Unload Pattern for Long-Running Servers

**Category**: Pattern
**Date Added**: 2026-05-30
**Status**: Active
**Tags**: Python, Memory Management, ML Models, Threading, Server, FastMCP, ONNX, fastembed, TTL, Long-Running Process

______________________________________________________________________

## Problem

A long-running Python server loads a large ML model (ONNX, PyTorch, fastembed, etc.) on first use and keeps it in RAM indefinitely. The model is only needed during indexing and search queries — but between those events it holds 150-400 MB of RAM, causing memory pressure or system freezes.

## Solution: Unload After Use + Idle TTL Timer

Unload the model immediately after bulk operations (indexing), and start a TTL timer that auto-unloads after N seconds of idle. On the next request the model reloads transparently.

### Pattern Structure

**`embedder.py` — model module with lock + unload:**

```python
import threading
import numpy as np

_model = None
_model_lock = threading.Lock()

def _get_model():
    global _model
    with _model_lock:
        if _model is None:
            from fastembed import TextEmbedding
            _model = TextEmbedding("BAAI/bge-small-en-v1.5")
        return _model

def unload_model() -> None:
    """Release model from RAM. Thread-safe.

    CPython ref-counting keeps the object alive in any in-flight call
    via its local variable binding, so this is safe to call concurrently.
    """
    global _model
    with _model_lock:
        if _model is not None:
            _model = None
```

**`server.py` — TTL timer machinery:**

```python
import threading

_MODEL_TTL: int = 600          # seconds; 0 = never auto-unload
_ttl_timer: threading.Timer | None = None
_ttl_lock = threading.Lock()   # protects _ttl_timer only


def _schedule_model_unload() -> None:
    """(Re)start the idle TTL countdown."""
    global _ttl_timer
    if _MODEL_TTL <= 0:
        return
    with _ttl_lock:
        if _ttl_timer is not None:
            _ttl_timer.cancel()
        _ttl_timer = threading.Timer(_MODEL_TTL, _do_unload_model)
        _ttl_timer.daemon = True   # does not block process exit
        _ttl_timer.start()


def _do_unload_model() -> None:
    """Timer callback — unload, then clear the handle."""
    global _ttl_timer
    import embedder
    try:
        embedder.unload_model()
    finally:
        with _ttl_lock:
            _ttl_timer = None
```

**Unload after bulk indexing:**

```python
build_index(...)
embedder.unload_model()      # free RAM immediately
_schedule_model_unload()     # start idle countdown
```

**Reset TTL on each search:**

```python
vector = embed_one(query)
_schedule_model_unload()     # reset idle countdown — model was just used
```

**Wrap background re-index with try/finally:**

```python
def _rebuild_and_unload():
    try:
        build_index(...)
    except Exception as exc:
        print(f"Re-index failed: {exc}")  # never swallow silently
    finally:
        embedder.unload_model()
        _schedule_model_unload()
```

## Thread Safety Rules

| Concern                                                | Solution                                                                                       |
| ------------------------------------------------------ | ---------------------------------------------------------------------------------------------- |
| Two threads both see `_model is None` and race to load | `_model_lock` wraps the entire check-and-construct block                                       |
| Unload fires while `embed()` is mid-inference          | Safe by CPython ref-counting — local variable in `embed()` keeps object alive until it returns |
| TTL timer fires while a new timer is being scheduled   | `_ttl_lock` serializes all timer handle access                                                 |
| Timer blocks process exit                              | `_ttl_timer.daemon = True`                                                                     |
| `_do_unload_model` raises during unload                | `try/finally` clears handle regardless                                                         |

## Configuration Pattern

```python
# CLI arg
parser.add_argument("--model-ttl", type=int, default=None, metavar="SECONDS")

# Env var with safe parse
_ttl_env = os.environ.get("MODEL_TTL")
if args.model_ttl is not None:
    _MODEL_TTL = args.model_ttl
elif _ttl_env is not None:
    try:
        _MODEL_TTL = int(_ttl_env)
    except ValueError:
        print(f"Warning: MODEL_TTL={_ttl_env!r} is invalid — using default {_MODEL_TTL}s.")
```

## Memory Profile After Pattern Applied

| Event                   | RAM                                    |
| ----------------------- | -------------------------------------- |
| Startup + indexing      | Spikes to model size, then drops       |
| Idle                    | Low (~SQLite + server overhead only)   |
| First search after idle | Spikes ~2-5s reload, then stays loaded |
| Active search session   | Stays loaded (TTL resets each search)  |
| After TTL expires       | Drops back to idle baseline            |

## Asyncio Compatibility

Calling `_schedule_model_unload()` from an `async def` handler acquires `_ttl_lock` briefly (microseconds — just cancel + create timer). This is safe in practice for low-concurrency servers. For high-throughput async servers, schedule the unload via `asyncio.get_event_loop().call_soon_threadsafe()` instead.

## When to Use

- Long-running server (MCP, REST API, gRPC) that loads an ML/ONNX model
- Model is large (>100 MB) but only needed for bursty workloads
- Idle periods between requests are measured in minutes, not seconds
- Reload latency of 2-5 seconds on first post-idle request is acceptable
