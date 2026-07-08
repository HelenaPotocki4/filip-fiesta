# Python Exceptions Guide

**Category**: 🎯 Patterns
**Doc Type**: Python
**Tags**: Python, Exceptions, Error Handling, try/except, ExceptionGroup, Custom Exceptions, Context Manager, finally
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python's exception model: the hierarchy, every clause of `try/except/else/finally`, exception chaining, custom exceptions, and Python 3.11+ features (`ExceptionGroup`, `except*`, `add_note`). The `with` statement as the preferred cleanup alternative to `try/finally`.

______________________________________________________________________

## Exception Hierarchy

```text
BaseException
├── SystemExit            — raised by sys.exit(); NOT caught by except Exception
├── KeyboardInterrupt     — raised by Ctrl+C; NOT caught by except Exception
├── GeneratorExit         — raised when generator is closed
└── Exception             — base for all "normal" exceptions; catch with except Exception
    ├── StopIteration     — end of iterator
    ├── ArithmeticError   — ZeroDivisionError, OverflowError, FloatingPointError
    ├── LookupError       — IndexError, KeyError
    ├── OSError           — FileNotFoundError, PermissionError, TimeoutError, ...
    ├── ValueError        — right type, wrong value (e.g., int('abc'))
    ├── TypeError         — wrong type
    ├── AttributeError    — missing attribute
    ├── NameError         — undefined name
    ├── RuntimeError      — generic runtime error
    └── ...
```

**Key**: `except Exception` catches all "normal" exceptions but NOT `SystemExit`, `KeyboardInterrupt`, or `GeneratorExit`. Bare `except:` (without a type) catches everything including those — almost never what you want.

______________________________________________________________________

## `try / except / else / finally`

```python
def parse_file(path):
    try:
        with open(path, encoding='utf-8') as f:
            data = f.read()
        result = parse(data)
    except FileNotFoundError as e:
        print(f"File not found: {e.filename}")
        return None
    except (ValueError, TypeError) as e:
        # Catch multiple exception types with tuple
        print(f"Parse error: {e}")
        return None
    except OSError:
        raise      # bare raise re-raises the current exception (preserves traceback)
    else:
        # Runs ONLY if try block completed without raising any exception
        # Avoids accidentally catching exceptions from the handler itself
        log_success(result)
        return result
    finally:
        # ALWAYS runs — whether or not an exception occurred
        # Even if try has a return statement
        cleanup()
```

### Clause Execution Rules

| Scenario                          | `except` | `else` | `finally`              |
| --------------------------------- | -------- | ------ | ---------------------- |
| No exception                      | ✗        | ✓      | ✓                      |
| Exception caught                  | ✓        | ✗      | ✓                      |
| Exception not caught (propagates) | ✗        | ✗      | ✓                      |
| `return` in `try`                 | ✗        | ✗      | ✓ (runs before return) |

**`finally` caveat**: A `return`, `break`, or `continue` statement inside `finally` silently discards any pending exception — the exception never propagates. This is almost always unintentional.

```python
def bad():
    try:
        raise ValueError("problem")
    finally:
        return "silently swallowed!"   # exception lost!

bad()   # returns "silently swallowed!" — ValueError gone
# Python 3.14+ emits SyntaxWarning for return/break/continue in finally
```

______________________________________________________________________

## Raising Exceptions

```python
# Raise with message
raise ValueError("expected positive number")

# Raise by class (no args)
raise RuntimeError

# Re-raise current exception (in an except block)
try:
    risky()
except OSError:
    log_error()
    raise          # preserves original traceback

# Raise a different exception while preserving context (implicit chaining)
try:
    data = int(user_input)
except ValueError as e:
    raise RuntimeError("invalid config") from e   # explicit chaining

# Inspect: e.__cause__ (explicit), e.__context__ (implicit)
```

### Suppress Exception Chaining

```python
try:
    connect()
except ConnectionError:
    raise TimeoutError("retry later") from None   # hides original exception from traceback
```

______________________________________________________________________

## Custom Exceptions

```python
# Naming convention: ends with "Error"
class ValidationError(Exception):
    """Raised when input validation fails."""
    pass

class DomainError(Exception):
    """Base for domain-specific errors; subclass for specific cases."""
    pass

class InsufficientFundsError(DomainError):
    def __init__(self, balance, amount):
        self.balance = balance
        self.amount = amount
        super().__init__(f"Need {amount}, have {balance}")

# Caller can catch at any level of the hierarchy
try:
    withdraw(account, 100)
except InsufficientFundsError as e:
    print(f"Short by {e.amount - e.balance:.2f}")
except DomainError:
    print("Business rule violation")
```

______________________________________________________________________

## Context Managers (`with`)

The `with` statement calls `__enter__` on entry and `__exit__` on exit — even if an exception occurs. Preferred over `try/finally` for resource cleanup.

```python
# File I/O — canonical example
with open('file.txt', encoding='utf-8') as f:
    data = f.read()
# f.close() called automatically

# Multiple context managers in one line (Python 3.10+: parenthesized)
with (
    open('input.txt', encoding='utf-8') as fin,
    open('output.txt', 'w', encoding='utf-8') as fout,
):
    fout.write(fin.read())

# Custom context manager using contextlib
from contextlib import contextmanager

@contextmanager
def managed_resource():
    resource = acquire()
    try:
        yield resource        # caller's body runs here
    finally:
        release(resource)     # always runs

with managed_resource() as r:
    use(r)
```

______________________________________________________________________

## ExceptionGroup and `except*` (Python 3.11+)

For concurrent operations where multiple independent exceptions can occur:

```python
# Wrap multiple exceptions
eg = ExceptionGroup("parallel failures", [
    ValueError("bad input"),
    OSError("disk full"),
    RuntimeError("timeout"),
])

# except* — handles by type; multiple clauses can match
try:
    raise eg
except* ValueError as eg_val:
    for exc in eg_val.exceptions:
        print(f"Validation: {exc}")
except* OSError as eg_os:
    for exc in eg_os.exceptions:
        print(f"OS error: {exc}")

# Unmatched exceptions in the group propagate automatically
```

______________________________________________________________________

## Exception Notes (Python 3.11+)

```python
try:
    process(data)
except ValueError as e:
    e.add_note(f"Data was: {data!r}")
    e.add_note("See docs/troubleshooting.md for guidance")
    raise
# Notes appear at the end of the traceback
```

______________________________________________________________________

## Exception Handling Patterns

### Catch Narrowly

```python
# BAD — catches NameError, AttributeError, programming errors
try:
    result = compute(data)
except Exception:
    return None

# GOOD — catch only what you expect
try:
    result = compute(data)
except (ValueError, KeyError) as e:
    logger.warning("Expected error: %s", e)
    return None
```

### Fail Fast at Boundaries, Propagate Internally

```python
# Validate at the boundary (external input, API response)
def process_request(data: dict) -> Result:
    if 'id' not in data:
        raise ValueError("Request missing required field 'id'")
    # Internal code: let unexpected exceptions propagate naturally
    return do_work(data['id'])
```

### Log and Re-raise

```python
import logging
logger = logging.getLogger(__name__)

try:
    result = dangerous_operation()
except RuntimeError:
    logger.exception("Unexpected failure in dangerous_operation")
    raise   # re-raise so the caller can decide what to do
```

______________________________________________________________________

## Key Points

- `except Exception` catches all "normal" exceptions but NOT `SystemExit`/`KeyboardInterrupt` — bare `except:` catches those too (almost always wrong)
- `else` clause runs only when no exception occurred — prevents accidentally catching errors raised by the handler
- `finally` always runs; `return`/`break`/`continue` inside `finally` silently discards any pending exception
- Bare `raise` re-raises the current exception and preserves the original traceback
- `raise X from Y` makes the chaining explicit; `raise X from None` hides it
- Name custom exceptions ending with `Error`; subclass `Exception` (not `BaseException`)
- `with` is the preferred pattern for resource cleanup — cleaner than `try/finally`
- `ExceptionGroup` + `except*` (Python 3.11+) for scenarios where multiple parallel operations each fail independently

______________________________________________________________________

## New Exception Features (3.13–3.15)

### PEP 758 — Bracketless `except` for Multiple Exceptions (3.14)

Parentheses around multiple exception types in `except` are now optional:

```python
# Before 3.14 — parentheses required
except (TimeoutError, ConnectionRefusedError):
    retry()

# 3.14+ — parentheses optional
except TimeoutError, ConnectionRefusedError:
    retry()

# Both forms remain valid — existing code unchanged
```

### PEP 765 — `SyntaxWarning` for Control Flow in `finally` (3.14)

`return`, `break`, or `continue` inside `finally` now emits a `SyntaxWarning` at parse time:

```python
def fetch():
    try:
        return get_data()
    finally:
        return None   # SyntaxWarning: 'return' in a 'finally' block
        # This silently discards the value returned by get_data()
```

The warning fires on import/compile — not just at execution. It is still legal code, but a clear signal of a likely bug.

### `PythonFinalizationError` (3.13)

New exception raised when operations are blocked during interpreter shutdown (previously `RuntimeError`):

```python
import atexit
import threading

def cleanup():
    try:
        t = threading.Thread(target=work)
        t.start()     # PythonFinalizationError during shutdown
    except PythonFinalizationError:
        pass          # interpreter is shutting down — skip thread creation

atexit.register(cleanup)
```

Catch `PythonFinalizationError` specifically in `atexit` handlers and `__del__` methods that try to start threads or fork processes.

### Improved Error Messages (3.13–3.15)

Python now suggests fixes in error messages:

```python
# Misspelled method name
[].appendd(1)
# AttributeError: 'list' object has no attribute 'appendd'. Did you mean: 'append'?

# Cross-language habit
[].push(1)
# AttributeError: 'list' object has no attribute 'push'. Did you mean: 'append'?

# elif after else
if x > 0: pass
else: pass
elif x < 0: pass
# SyntaxError: 'elif' after 'else'. Did you mean to use 'if'?
```
