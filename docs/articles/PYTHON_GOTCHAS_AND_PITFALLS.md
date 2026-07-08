# Python Gotchas & Pitfalls

**Category**: 🎯 Patterns
**Doc Type**: Python
**Tags**: Python, Gotchas, Pitfalls, float, is vs ==, late binding, closures, floor division, iteration, exception handling
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Seven Python-specific traps that frequently cause bugs. Each pitfall has a concrete failing example and the correct fix. For the dict.get ambiguity and mutable default argument trap, dedicated articles exist — see cross-references below.

______________________________________________________________________

## Cross-References for Common Pitfalls

Before reading further, check these existing articles for two very common Python bugs:

- **`dict.get(key)` None ambiguity** (cannot distinguish missing key from `None` value) → see `DICT_GET_SILENT_CLEAR_ON_UPSERT.md`
- **Mutable default argument trap** (`def f(lst=[])` — list shared across calls) → see `PRESERVE_EXISTING_STATE_BACK_CALC_PATTERN.md`

______________________________________________________________________

## 1. Float Comparison: Never Use `==`

**Problem**: Binary floating-point cannot represent most decimal fractions exactly. Accumulated rounding errors cause `==` comparisons to fail on mathematically equal values.

```python
# Fails — looks right, is wrong
0.1 + 0.1 + 0.1 == 0.3    # False (stored as 0.30000000000000004)
0.1 + 0.2 == 0.3           # False

# Why: 0.1 in binary is 0.100000000000000005551...
import struct
struct.pack('d', 0.1).hex()  # 3fb999999999999a — not exact

# Correct: use math.isclose()
import math
math.isclose(0.1 + 0.1 + 0.1, 0.3)                   # True
math.isclose(a, b, rel_tol=1e-9, abs_tol=0.0)         # configurable tolerances
math.isclose(a, b, rel_tol=0, abs_tol=1e-10)          # absolute tolerance only

# For display: format to appropriate precision
f"{0.1 + 0.2:.2f}"    # '0.30'

# For exact arithmetic: use decimal.Decimal
from decimal import Decimal
Decimal('0.1') + Decimal('0.2') == Decimal('0.3')     # True
# Always pass strings to Decimal constructor, never floats:
Decimal(0.1)    # Decimal('0.1000000000000000055511...') — WRONG
Decimal('0.1')  # Decimal('0.1') — CORRECT
```

**Rule**: Never `==` two floats. Use `math.isclose()`. Use `decimal.Decimal` for financial math.

______________________________________________________________________

## 2. `is` vs `==`: Identity vs Equality

**Problem**: `is` checks if two names point to the same object in memory. CPython interns small integers and some strings, making `is` succeed accidentally — code that "works" on one Python implementation may break on another.

```python
# == checks value equality (what you almost always want)
a = [1, 2, 3]
b = [1, 2, 3]
a == b          # True  — same values
a is b          # False — different objects

# is checks identity (same object in memory)
a = [1, 2, 3]
b = a           # both names point to the SAME list
a is b          # True

# CPython integer interning — accidents waiting to happen
x = 256
y = 256
x is y          # True  — CPython caches -5..256
x = 257
y = 257
x is y          # False (may vary by implementation/context)

# String interning — similarly unreliable
s1 = 'hello'
s2 = 'hello'
s1 is s2        # True in CPython (interned) — but don't rely on it
s1 = 'hello world'
s2 = 'hello world'
s1 is s2        # False — not interned (has spaces)
```

```python
# CORRECT uses of `is`:
x is None        # canonical None check (use this, not x == None)
x is not None    # canonical not-None check
x is True        # only if you need exact True (not just truthy)

# WRONG uses:
if result is 'success':   # SyntaxWarning in 3.8+; don't do this
if count is 0:            # works by accident; breaks on 1000
```

**Rule**: Use `==` for value equality. Use `is` only for `None`, `True`, `False`, and when you explicitly need identity.

______________________________________________________________________

## 3. Late Binding in Closures

**Problem**: Python closures capture variables by reference, not by value. Loop variables in lambda/function factories are resolved at call time, not at definition time.

```python
# WRONG — all lambdas see the final value of i
funcs = [lambda: i for i in range(5)]
funcs[0]()   # 4  — expected 0!
funcs[3]()   # 4  — expected 3!
# Why: i is looked up when the lambda is CALLED; by then the loop is done

# FIX 1: capture by value using a default argument
funcs = [lambda i=i: i for i in range(5)]
funcs[0]()   # 0
funcs[3]()   # 3

# FIX 2: use a factory function
def make_func(i):
    return lambda: i    # i is a new local variable each call

funcs = [make_func(i) for i in range(5)]
funcs[0]()   # 0
funcs[3]()   # 3
```

The same issue arises in named functions:

```python
callbacks = []
for btn_id in ['save', 'load', 'exit']:
    def handler():
        print(btn_id)    # captures btn_id by reference
    callbacks.append(handler)

callbacks[0]()   # 'exit' — all three print the same last value

# FIX: default argument
for btn_id in ['save', 'load', 'exit']:
    def handler(btn=btn_id):  # btn captures value at definition time
        print(btn)
    callbacks.append(handler)
```

______________________________________________________________________

## 4. `//` Floor Division vs Truncation

**Problem**: `//` rounds toward negative infinity, not toward zero. This surprises developers from C/Java backgrounds where integer division truncates toward zero.

```python
7 // 2      # 3   — floor(3.5)  = 3   (same as truncation for positives)
-7 // 2     # -4  — floor(-3.5) = -4  (NOT -3!)
7 // -2     # -4  — floor(-3.5) = -4  (NOT -3!)

# C/Java: -7 / 2 = -3 (truncation toward zero)
# Python: -7 // 2 = -4 (floor division toward -∞)

# If you need C-style truncation:
import math
math.trunc(-7 / 2)    # -3
int(-7 / 2)           # -3  (int() truncates toward zero)

# The % operator matches // (not truncation):
-7 % 2    # 1  (because -7 == (-4)*2 + 1)
# Compare: C/Java: -7 % 2 = -1

# Verify: a == (a // b) * b + (a % b) always holds in Python
-7 == (-4) * 2 + 1   # True
```

**Rule**: Remember `//` rounds toward negative infinity. For code that processes negative numbers, verify the behavior explicitly.

______________________________________________________________________

## 5. Modifying a Collection While Iterating It

**Problem**: Deleting or inserting into a list/dict/set while iterating it causes items to be skipped, revisited, or raises `RuntimeError`.

```python
# WRONG — skips items
numbers = [1, 2, 3, 4, 5, 6]
for n in numbers:
    if n % 2 == 0:
        numbers.remove(n)    # skips next item; result: [1, 3, 5] ← wrong!

# WRONG — RuntimeError: dictionary changed size during iteration
d = {'a': 1, 'b': 2, 'c': 3}
for k in d:
    if d[k] < 2:
        del d[k]    # RuntimeError

# CORRECT — iterate a copy
for n in list(numbers):         # list() creates a copy
    if n % 2 == 0:
        numbers.remove(n)

# CORRECT — build result list
numbers = [n for n in numbers if n % 2 != 0]   # cleaner

# CORRECT — collect keys to delete, apply after
to_delete = [k for k, v in d.items() if v < 2]
for k in to_delete:
    del d[k]

# CORRECT for dict — dict.copy() or dict comprehension
d = {k: v for k, v in d.items() if v >= 2}
```

______________________________________________________________________

## 6. Overly Broad Exception Handling

**Problem**: Catching `Exception` (or bare `except:`) hides programming errors and makes debugging extremely difficult.

```python
# WRONG — catches NameError, AttributeError, TypeError, etc.
try:
    result = compute(undefined_var)    # NameError hidden!
except Exception:
    return None    # silently returns None — no clue what went wrong

# EVEN WORSE — catches SystemExit, KeyboardInterrupt too
try:
    run_server()
except:           # bare except — catches Ctrl+C, kills Ctrl+C ability
    pass

# CORRECT — catch only expected exceptions
try:
    value = int(user_input)
except ValueError:
    print("Please enter a valid integer")
    return None

# CORRECT — log and re-raise if unexpected
try:
    result = compute(data)
except (ValueError, KeyError) as e:
    logger.warning("Expected error: %s", e)
    return default
except Exception:
    logger.exception("Unexpected error — re-raising")
    raise    # don't swallow it
```

______________________________________________________________________

## 7. `__init__` vs `__new__`

**Problem**: Confusing object creation (`__new__`) with initialization (`__init__`). Almost no code needs to override `__new__`.

```python
# __init__ — initializes; called AFTER the object is created
class Dog:
    def __init__(self, name):
        self.name = name    # set attributes on already-created self

# __new__ — creates the object; called BEFORE __init__
# Override only for: singleton pattern, immutable type subclassing
class Singleton:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

# Immutable type subclassing — must use __new__ because
# the value is set at creation time, not after
class PositiveInt(int):
    def __new__(cls, value):
        if value <= 0:
            raise ValueError(f"Expected positive, got {value}")
        return super().__new__(cls, value)

# Common mistake: calling __init__ of immutable parent
class BadFloat(float):
    def __init__(self, value):
        float.__init__(self, value)   # too late — value already set in __new__
        # Fix: override __new__ instead
```

**Rule**: Override `__init__` for initialization. Override `__new__` only when subclassing immutable types (`int`, `str`, `tuple`) or implementing the singleton pattern.

______________________________________________________________________

## Key Points

- Never compare floats with `==`; use `math.isclose()`; use `decimal.Decimal` for exact arithmetic
- Use `is` only for `None`, `True`, `False`; use `==` for all value comparisons
- Closures capture variables by reference; use `default=var` trick to capture values in loops
- `//` floors toward negative infinity — `-7//2 == -4`, not `-3`
- Always iterate a copy when modifying a collection; or collect changes and apply after the loop
- Catch only the specific exceptions you expect; `except Exception` and bare `except` hide bugs
- `__init__` initializes; `__new__` creates — override `__new__` only for immutable type subclassing
