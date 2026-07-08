# Python: New Syntax Reference — 3.12 to 3.15

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, PEP 701, PEP 758, PEP 765, PEP 798, PEP 810, f-strings, lazy imports, comprehensions, pattern matching, syntax
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python 3.12–3.15 introduced several syntax changes that affect everyday code. This article covers:

- **PEP 701** (3.12) — F-string formalization: same-quote nesting, multi-line, backslash in `{}`
- **PEP 758** (3.14) — Bracketless `except` for multiple exceptions
- **PEP 765** (3.14) — `SyntaxWarning` for control flow in `finally`
- **PEP 798** (3.15) — Unpacking operators in comprehensions
- **PEP 810** (3.15) — Lazy imports
- **Unary `+` in pattern matching** (3.15)

For type syntax changes (PEP 695, etc.) see `PYTHON_MODERN_TYPING_GUIDE.md`.

______________________________________________________________________

## PEP 701 — F-string Formalization (3.12)

Before 3.12, f-strings had restrictions: no backslashes inside `{}`, no reuse of the same quote character in nested expressions, no comments.

**3.12+ removes all these restrictions:**

### Same-quote nesting

```python
# Before 3.12 — had to alternate quotes
name = "world"
f"{'hello'}"          # outer double, inner single
f'{"hello"}'          # outer single, inner double

# 3.12+ — same quotes work
f"{'hello'}"          # OK
f"{"hello"}"          # OK — was SyntaxError before 3.12
```

### Backslash inside `{}`

```python
items = ["a", "b", "c"]

# Before 3.12 — backslash not allowed inside {}
sep = "\n"
joined = f"{sep.join(items)}"    # had to use a variable

# 3.12+ — backslash directly in expression
f"{"\n".join(items)}"             # OK
f"{'\\n'.join(items)}"            # also OK
```

### Multi-line f-string expressions with comments

```python
result = f"""
Total: {
    sum(                  # sum all items
        x * price         # weighted cost
        for x, price in cart
    )
:.2f}
"""
```

### Practical impact

```python
# Cleaner dict/list display
data = {"key": "value"}
f"Key: {data["key"]}"    # 3.12+ — no more quote juggling

# Nested f-strings without quote switching
names = ["Alice", "Bob"]
f"Names: {', '.join(f'{n}' for n in names)}"
```

______________________________________________________________________

## PEP 758 — Bracketless `except` (3.14)

Parentheses around multiple exception types in `except` clauses are now optional:

```python
# Before 3.14 — parentheses required for multiple exceptions
try:
    connect()
except (TimeoutError, ConnectionRefusedError):
    retry()

# 3.14+ — parentheses optional
try:
    connect()
except TimeoutError, ConnectionRefusedError:
    retry()
```

Both forms remain valid — existing code with parentheses continues to work. The bracketless form matches the style of Python 2's multi-exception syntax (though the semantics are identical to the parenthesized form).

```python
# All valid in 3.14+
except ValueError:                              # single (unchanged)
except (ValueError, TypeError):                 # parenthesized (unchanged)
except ValueError, TypeError:                   # new — bracketless
except ValueError, TypeError, KeyError:         # three exceptions, no parens

# Catch-all still uses bare except:
except:                                         # unchanged
```

**Note**: `except*` (for `ExceptionGroup`) still requires parentheses when listing multiple exception types.

______________________________________________________________________

## PEP 765 — `finally` SyntaxWarning (3.14)

Using `return`, `break`, or `continue` inside a `finally` block now emits a `SyntaxWarning`. This has always been a bug trap:

```python
def fetch():
    try:
        return get_data()
    finally:
        return None   # SyntaxWarning in 3.14 — silently overwrites the try return value

# SyntaxWarning: 'return' in a 'finally' block
```

The warning fires at **parse time** (import/compile), not just at execution.

```python
# All three trigger SyntaxWarning in finally:
finally:
    return value    # SyntaxWarning
    break           # SyntaxWarning (inside loop)
    continue        # SyntaxWarning (inside loop)
```

The code still runs — this is a warning, not an error. But warnings can be promoted to errors with `-W error` or `warnings.filterwarnings("error")`.

**Why this matters**: `return`/`break`/`continue` in `finally` silently discard exceptions and earlier return values. The warning catches common bugs:

```python
def process():
    try:
        risky()
    except Exception as e:
        raise RuntimeError("failed") from e
    finally:
        return "ok"   # SyntaxWarning — this SWALLOWS the exception from except block
```

______________________________________________________________________

## PEP 798 — Unpacking in Comprehensions (proposed for 3.15)

> **Status**: PEP 798 is a draft proposal. This syntax is not yet available in a stable Python release. Verify before use.

The `*` and `**` unpacking operators are now allowed inside comprehensions:

### List comprehension with `*` (flattening)

```python
nested = [[1, 2], [3, 4], [5, 6]]

# Old — required two steps or itertools.chain
flat = list(itertools.chain.from_iterable(nested))
flat = [x for sub in nested for x in sub]

# 3.15+ — star unpacking in comprehension
flat = [*sub for sub in nested]
# [1, 2, 3, 4, 5, 6]
```

### Set comprehension with `*`

```python
sets = [{1, 2}, {2, 3}, {3, 4}]
union = {*s for s in sets}   # {1, 2, 3, 4}
```

### Dict comprehension with `**` (merging)

```python
dicts = [{"a": 1}, {"b": 2}, {"c": 3}]
merged = {**d for d in dicts}   # {"a": 1, "b": 2, "c": 3}
```

**Note**: When keys overlap, later dicts overwrite earlier ones (same as `{**a, **b}`).

### Interaction with filtering

```python
lists = [[1, 2, 3], [], [4, 5]]
non_empty = [*lst for lst in lists if lst]
# [1, 2, 3, 4, 5]
```

______________________________________________________________________

## PEP 810 — Lazy Imports (proposed for 3.15)

> **Status**: PEP 810 is a draft proposal. The `lazy import` keyword syntax is not yet in a stable Python release. Verify availability before use — on a released Python version this will be a `SyntaxError`.

Lazy imports defer loading a module until it is first used. The module object is created immediately but the actual import (disk read, compilation, execution of module code) is deferred.

```python
# Standard import — executes module code immediately
import json

# Lazy import — defers execution until first attribute access
lazy import json
lazy import pathlib

# Using the module triggers the real import
data = json.loads('{"key": 1}')  # json loads here
```

### Lazy `from ... import`

```python
lazy from pathlib import Path, PurePath

# Path and PurePath are not loaded until first use
p = Path("/tmp/test")   # pathlib loads here
```

### Controlling lazy imports programmatically

```python
import sys

sys.set_lazy_imports(True)   # all subsequent imports are lazy
sys.set_lazy_imports(False)  # revert to eager

# Check current state
sys.get_lazy_imports()       # True or False
```

### Environment variable

```bash
PYTHON_LAZY_IMPORTS=1 python script.py   # all imports lazy
```

### When to use lazy imports

| Use case                                       | Recommendation                        |
| ---------------------------------------------- | ------------------------------------- |
| CLI tools with many optional imports           | `lazy import` — faster startup        |
| Large applications with conditional code paths | `lazy import` — skip unused modules   |
| Libraries loaded by other code                 | Avoid — callers expect eager behavior |
| Circular import issues                         | Can help, but restructuring is better |
| Performance-critical import paths              | Measure — lazy isn't always faster    |

```python
# Good use case: CLI tool
def main():
    lazy import matplotlib.pyplot as plt   # only loads if user calls this function
    lazy import numpy as np
    plt.plot(np.arange(10))
    plt.show()
```

### Caveats

- Module **attributes** are still resolved at first access — typos surface late
- `isinstance()` checks against lazily imported types work only after the module loads
- Side effects in module-level code (e.g., registration, monkey-patching) are deferred — this can change behavior

______________________________________________________________________

## Unary `+` in Pattern Matching (3.15)

Pattern matching already allowed unary minus (`-`) in numeric patterns. Python 3.15 adds unary plus:

```python
match value:
    case +42:       # 3.15+ — unary plus in pattern
        print("positive 42")
    case -42:       # was already valid
        print("negative 42")
    case 0:
        print("zero")
```

This mirrors how numeric literals work in expressions.

______________________________________________________________________

## Summary: What Changed and When

| Feature                           | Version               | One-liner                                                  |
| --------------------------------- | --------------------- | ---------------------------------------------------------- |
| PEP 701 — F-string nesting        | 3.12                  | Same quotes, backslash, comments inside `{}`               |
| PEP 758 — Bracketless except      | 3.14                  | `except A, B:` without parentheses                         |
| PEP 765 — Finally warning         | 3.14                  | `return`/`break`/`continue` in `finally` → `SyntaxWarning` |
| PEP 798 — Comprehension unpacking | proposed 3.15 (draft) | `[*lst for lst in nested]` flattens in one step            |
| PEP 810 — Lazy imports            | proposed 3.15 (draft) | `lazy import json` defers module load to first use         |
| Unary `+` in patterns             | 3.15                  | `case +42:` now valid                                      |
