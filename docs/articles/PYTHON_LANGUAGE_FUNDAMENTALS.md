# Python Language Fundamentals

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Core Language, Types, Control Flow, Functions, PEP 8, match/case, Scope
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Core Python language mechanics: built-in types, operators, control flow constructs, function definition, scope rules, and PEP 8 conventions. This is the foundational reference for writing idiomatic Python.

______________________________________________________________________

## Built-in Types and Operators

### Numeric Types

```python
# int — arbitrary precision
x = 42
y = 0xFF      # hex literal
z = 0b1010    # binary literal

# float — IEEE 754 double
pi = 3.14159
sci = 1.5e-3  # scientific notation

# complex
c = 3 + 5j
c.real        # 3.0
c.imag        # 5.0

# Arithmetic operators
7 / 2         # 3.5   — always returns float
7 // 2        # 3     — floor division (rounds toward -∞)
-7 // 2       # -4    — NOT -3 (floor, not truncation)
7 % 2         # 1     — modulo
2 ** 10       # 1024  — exponentiation

# REPL convenience: _ holds the last evaluated result
>>> 40 + 2
42
>>> _ * 2
84
```

**Key**: `Decimal` for financial math, `Fraction` for exact rationals — see `PYTHON_GOTCHAS_AND_PITFALLS.md` for float comparison pitfalls.

### Strings

```python
# Immutable; single or double quotes; triple quotes for multi-line
s = 'hello'
s = "world"
s = """
multi
line
"""

# Raw strings — backslashes are literal (use for regex, Windows paths)
path = r'C:\Users\name'
pattern = r'\d+\.\d+'

# Indexing and slicing
s = 'Python'
s[0]     # 'P'   (first)
s[-1]    # 'n'   (last)
s[1:4]   # 'yth' (start inclusive, end exclusive)
s[:3]    # 'Pyt'
s[3:]    # 'hon'
s[::-1]  # 'nohtyP' (reverse)

# String is immutable — create new strings, never modify in place
# s[0] = 'p'   # TypeError

# Operators
'py' + 'thon'         # 'python' — concatenation
3 * 'un'              # 'ununun' — repetition
'Py' 'thon'           # 'Python' — adjacent literals merged at compile time (not runtime)

len('hello')          # 5
'he' in 'hello'       # True
```

### Booleans

```python
True / False           # bool subclasses int (True == 1, False == 0)

# Falsy values: False, 0, 0.0, '', [], {}, set(), None
# Everything else is truthy

bool([])   # False
bool([0])  # True  — non-empty list
bool(0.0)  # False
```

______________________________________________________________________

## Control Flow

### `if / elif / else`

```python
x = 42

if x > 100:
    print("big")
elif x > 10:
    print("medium")
else:
    print("small")

# One-liner (use sparingly)
result = "yes" if x > 0 else "no"
```

### `for` — Iterate Over Sequences

```python
# for iterates over items, not indices
for char in 'hello':
    print(char)

for item in [1, 2, 3]:
    print(item)

# range() — lazy integer sequence
for i in range(5):        # 0, 1, 2, 3, 4
    print(i)

for i in range(2, 10, 2): # 2, 4, 6, 8
    print(i)

# Never iterate by index when you can iterate directly
# BAD:  for i in range(len(items)): print(items[i])
# GOOD: for item in items:          print(item)
# GOOD: for i, item in enumerate(items): print(i, item)
```

### `while`

```python
n = 10
while n > 0:
    print(n)
    n -= 1
```

### `break`, `continue`, `else` on Loops

```python
# break — exits innermost loop immediately
for n in range(10):
    if n == 5:
        break      # loop exits; else clause does NOT run

# continue — skip to next iteration
for n in range(10):
    if n % 2 == 0:
        continue
    print(n)       # prints odd numbers

# else on for/while — runs only if loop completed WITHOUT break
for n in range(2, 10):
    for x in range(2, n):
        if n % x == 0:
            print(f'{n} = {x} * {n//x}')
            break
    else:
        print(f'{n} is prime')   # runs only if inner loop didn't break

# pass — syntactic no-op; use as placeholder
class MyError(Exception):
    pass
```

### `match / case` (Python 3.10+)

```python
command = "quit"

match command:
    case "quit":
        quit()
    case "go" | "move":       # OR pattern
        do_move()
    case _:                   # wildcard — always matches
        print("unknown")

# Sequence destructuring
point = (0, 5)
match point:
    case (0, 0):
        print("origin")
    case (0, y):              # captures y
        print(f"y={y}")
    case (x, 0):
        print(f"x={x}")
    case (x, y):
        print(f"({x}, {y})")

# Guard clause
match point:
    case (x, y) if x == y:
        print("diagonal")
    case (x, y):
        print("off-diagonal")

# Class patterns (requires __match_args__ or keyword syntax)
class Point:
    __match_args__ = ('x', 'y')
    def __init__(self, x, y): self.x, self.y = x, y

match Point(1, 0):
    case Point(x=0, y=0): print("origin")
    case Point(x, y):     print(f"({x},{y})")

# Mapping pattern
match config:
    case {"action": "save", "file": fname}:
        save(fname)
    case {"action": action}:
        print(f"action: {action}")
```

______________________________________________________________________

## Functions

### Basic Definition

```python
def greet(name):
    """Return a greeting string."""        # docstring — accessible as greet.__doc__
    return f"Hello, {name}!"

# No return statement → returns None implicitly
def side_effect(x):
    print(x)
    # returns None
```

### Default Arguments

```python
# Default evaluated ONCE at function definition time
def append_to(element, lst=None):    # correct: use None sentinel
    if lst is None:
        lst = []
    lst.append(element)
    return lst

# WRONG — mutable default is shared across calls:
# def append_to(element, lst=[]):   # BUG: same list every call
```

### `*args` and `**kwargs`

```python
def f(*args, **kwargs):
    print(args)    # tuple of positional args
    print(kwargs)  # dict of keyword args

f(1, 2, 3, x=4, y=5)
# args:   (1, 2, 3)
# kwargs: {'x': 4, 'y': 5}

# Unpacking at call site
items = [1, 2, 3]
config = {'sep': ', ', 'end': '\n'}
print(*items, **config)
```

### Positional-Only and Keyword-Only Parameters

```python
# / marks end of positional-only params (Python 3.8+)
# * marks start of keyword-only params
def process(pos_only, /, normal, *, kw_only):
    pass

process(1, 2, kw_only=3)       # OK
process(1, normal=2, kw_only=3) # OK
process(pos_only=1, ...)        # TypeError — pos_only is positional-only
process(1, 2, 3)                # TypeError — kw_only must be keyword
```

### Lambda

```python
# Single-expression anonymous function; cannot contain statements
square = lambda x: x ** 2
square(5)   # 25

# Common use: as key argument
pairs = [(1, 'b'), (2, 'a')]
pairs.sort(key=lambda p: p[1])   # sort by second element
```

______________________________________________________________________

## Scope: LEGB Rule

```python
x = 'global'

def outer():
    x = 'enclosing'

    def inner():
        x = 'local'
        print(x)    # 'local'

    inner()
    print(x)        # 'enclosing'

outer()
print(x)            # 'global'

# global — rebind name in module scope from inside a function
def set_global():
    global x
    x = 'modified'

# nonlocal — rebind name in enclosing function scope
def make_counter():
    count = 0
    def increment():
        nonlocal count
        count += 1
        return count
    return increment
```

______________________________________________________________________

## Type Hints (Brief)

```python
# Informational only at runtime; enforced by mypy/pyright
def greet(name: str) -> str:
    return f"Hello, {name}!"

x: int = 42
items: list[int] = [1, 2, 3]

# See PYTHON_TYPE_ANNOTATIONS_GUIDE.md for full coverage
```

______________________________________________________________________

## PEP 8 Style Rules

| Rule        | Detail                                                                                   |
| ----------- | ---------------------------------------------------------------------------------------- |
| Indentation | 4 spaces per level — never tabs                                                          |
| Line length | 79 characters maximum                                                                    |
| Blank lines | 2 between top-level definitions; 1 between methods                                       |
| Imports     | One import per line; stdlib first, then third-party, then local                          |
| Names       | `UpperCamelCase` classes; `lower_snake_case` functions/variables; `UPPER_CASE` constants |
| `self`      | Always use `self` as first parameter name for instance methods                           |
| Docstrings  | Triple-quoted; all public functions, classes, modules                                    |
| Whitespace  | Space around operators; no space before `:` in slices                                    |
| Comments    | Explain WHY, not WHAT; keep in sync with code                                            |

```python
# PEP 8 examples
class MyClass:                           # UpperCamelCase
    MAX_SIZE = 100                       # UPPER_CASE constant

    def compute_value(self, input_str):  # lower_snake_case
        """Compute and return processed value."""
        return input_str.strip()
```

______________________________________________________________________

## Key Points

- `//` floor-divides toward negative infinity; `-7//2 == -4`, not `-3`
- `/` always returns `float`; use `//` when you need integer result
- `for` iterates over items directly — use `enumerate()` when you need indices
- Default arguments are evaluated once at definition; use `None` sentinel for mutable defaults
- `global` / `nonlocal` keywords required to rebind (not just read) names in outer scopes
- `match/case` requires Python 3.10+; the wildcard `_` always matches but does not bind
- Type hints are informational only unless a type checker is configured
