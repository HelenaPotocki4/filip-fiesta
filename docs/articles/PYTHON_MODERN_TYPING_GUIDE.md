# Python: Modern Typing Guide — Generics, Deferred Annotations & Advanced Type Features (3.12–3.15)

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Type Hints, Generics, Typing, PEP 695, PEP 649, TypeVar, TypedDict, Protocol, annotationlib, ReadOnly, TypeIs
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python 3.12–3.15 brought a wave of typing improvements. This guide covers the changes that affect everyday typed Python code:

- PEP 695: New type parameter syntax
- PEP 649/749: Deferred annotation evaluation and `annotationlib`
- PEP 696: TypeVar defaults
- PEP 705: `ReadOnly` for TypedDict
- PEP 742: `TypeIs` narrowing
- PEP 747: `TypeForm`
- PEP 728: TypedDict `closed` with `extra_items`
- PEP 702: `@deprecated` decorator
- PEP 800: `@disjoint_base`

The existing `PYTHON_TYPE_ANNOTATIONS_GUIDE.md` covers the pre-3.12 baseline. This article covers what changed after.

______________________________________________________________________

## PEP 695 — New Type Parameter Syntax (3.12)

Before 3.12, generic classes and functions required verbose `TypeVar` declarations:

```python
from typing import TypeVar

T = TypeVar("T")

def first(lst: list[T]) -> T:
    return lst[0]

class Stack(Generic[T]):
    def push(self, item: T) -> None: ...
    def pop(self) -> T: ...
```

**3.12+ syntax** — type parameters declared inline with `[T]`:

```python
def first[T](lst: list[T]) -> T:
    return lst[0]

class Stack[T]:
    def push(self, item: T) -> None: ...
    def pop(self) -> T: ...
```

### Type aliases with `type`

```python
# Old
from typing import TypeAlias
Vector: TypeAlias = list[float]

# New (3.12+)
type Vector = list[float]
type Matrix[T] = list[list[T]]
```

### Constrained and bounded type parameters

```python
# Constrained (only int or str allowed)
def stringify[T: (int, str)](value: T) -> str:
    return str(value)

# Upper-bound (T must be a subtype of Sized)
def length[T: Sized](x: T) -> int:
    return len(x)
```

### ParamSpec and TypeVarTuple inline

```python
from typing import ParamSpec, TypeVarTuple

# Old
P = ParamSpec("P")
Ts = TypeVarTuple("Ts")

# New (3.12+)
def logged[**P](fn: Callable[P, int]) -> Callable[P, int]: ...
def broadcast[*Ts](arrays: tuple[*Ts]) -> tuple[*Ts]: ...
```

______________________________________________________________________

## PEP 649/749 — Deferred Annotation Evaluation (3.14)

Before 3.14, forward references in annotations required string quotes:

```python
class Node:
    def children(self) -> list["Node"]:   # string quote needed
        ...
```

**3.14+** — annotations are lazily evaluated by default. No string quotes needed:

```python
class Node:
    def children(self) -> list[Node]:     # no quotes needed
        ...
```

### `annotationlib` — introspecting deferred annotations (3.14)

```python
import annotationlib

def greet(name: str) -> None: ...

# Get annotations as evaluated values
ann = annotationlib.get_annotations(greet, format=annotationlib.Format.VALUE)
# {'name': <class 'str'>, 'return': None}

# Get as forward-reference strings (for tools that can't evaluate)
ann = annotationlib.get_annotations(greet, format=annotationlib.Format.FORWARDREF)

# Get raw source strings
ann = annotationlib.get_annotations(greet, format=annotationlib.Format.STRING)
```

**Format enum values:**

| Format       | Returns                                    |
| ------------ | ------------------------------------------ |
| `VALUE`      | Fully evaluated type objects               |
| `FORWARDREF` | `ForwardRef` objects for unresolvable refs |
| `STRING`     | Raw source strings (always works)          |

______________________________________________________________________

## PEP 696 — TypeVar Defaults (3.13)

TypeVar and ParamSpec now support default values for use in generic classes:

```python
from typing import TypeVar

T = TypeVar("T", default=int)

class Container[T = int]:
    def __init__(self, value: T) -> None:
        self.value = value

c = Container(42)        # T inferred as int
c2 = Container("hello")  # T inferred as str
c3: Container = Container(1)  # T defaults to int
```

Useful for framework/library code where most callers use a common type.

______________________________________________________________________

## PEP 705 — `ReadOnly` for TypedDict (3.13)

Mark individual TypedDict fields as read-only:

```python
from typing import TypedDict, ReadOnly

class Movie(TypedDict):
    title: ReadOnly[str]   # cannot be reassigned after creation
    year: int              # mutable

m: Movie = {"title": "Alien", "year": 1979}
m["year"] = 1980    # OK
m["title"] = "Aliens"  # Type error: ReadOnly field
```

`ReadOnly` is covariant — a `Movie` (with `ReadOnly[str]` title) is compatible with a type expecting a `ReadOnly[str]` title but NOT with one expecting a plain `str` title.

______________________________________________________________________

## PEP 742 — `TypeIs` (3.13)

`TypeIs` is a more intuitive replacement for `TypeGuard`:

```python
from typing import TypeIs

def is_str(val: object) -> TypeIs[str]:
    return isinstance(val, str)

def process(x: int | str) -> None:
    if is_str(x):
        x.upper()   # x is narrowed to str here
```

**`TypeIs` vs `TypeGuard`:**

|                 | `TypeGuard[T]`  | `TypeIs[T]`            |
| --------------- | --------------- | ---------------------- |
| Positive branch | narrowed to `T` | narrowed to `T`        |
| Negative branch | unchanged       | narrowed to complement |
| Input type      | any             | must be subtype of `T` |

```python
# TypeIs narrows the negative branch too:
def is_str(x: str | int) -> TypeIs[str]:
    return isinstance(x, str)

val: str | int = ...
if is_str(val):
    reveal_type(val)   # str
else:
    reveal_type(val)   # int  ← TypeIs does this; TypeGuard doesn't
```

______________________________________________________________________

## PEP 747 — `TypeForm` (proposed for 3.15)

> **Status**: PEP 747 is in draft/accepted state for 3.15 (in active development). Verify availability in your installed version.

Annotate parameters that accept type-form expressions (type objects, unions, generics):

```python
from typing import TypeForm

def check[T](value: object, tp: TypeForm[T]) -> TypeIs[T]:
    return isinstance(value, tp)

check(42, int)           # OK
check("hello", str | bytes)  # OK
check([], list[int])         # OK
```

Previously these parameters had to be typed as `type[T]` which didn't accept unions or generics.

______________________________________________________________________

## PEP 728 — TypedDict `closed` and `extra_items` (proposed for 3.15)

> **Status**: PEP 728 is targeted for 3.15 (in active development). Verify availability in your installed version.

Prevent unexpected extra keys in a TypedDict:

```python
from typing import TypedDict

class Config(TypedDict, closed=True):
    host: str
    port: int

cfg: Config = {"host": "localhost", "port": 8080}           # OK
cfg2: Config = {"host": "localhost", "port": 8080, "x": 1}  # Type error
```

Allow extra keys with a specific type using `__extra_items__`:

```python
from typing import TypedDict

class Options(TypedDict, closed=True):
    debug: bool
    __extra_items__: str  # any extra key must be str

opts: Options = {"debug": True, "label": "dev"}  # OK — "label" is str
```

______________________________________________________________________

## PEP 702 — `@deprecated` Decorator (3.13)

```python
from warnings import deprecated

@deprecated("Use new_parse() instead — will be removed in 3.17")
def old_parse(text: str) -> dict:
    ...

old_parse("foo")  # emits DeprecationWarning at runtime
                  # type checkers show deprecation inline
```

Works on functions, methods, classes, and overloads. Type checkers surface the message when the deprecated symbol is used.

______________________________________________________________________

## PEP 800 — `@disjoint_base` (proposed for 3.15)

> **Status**: PEP 800 is a draft proposal and not yet accepted into CPython. The `@disjoint_base` decorator does not currently exist. This section describes the proposed feature.

Proposed: prevents cross-hierarchy multiple inheritance between unrelated class trees:

```python
# Proposed API — not yet available
from typing import disjoint_base

@disjoint_base
class Animal: ...

@disjoint_base
class Vehicle: ...

class DogCar(Dog, Car): ...  # Would be a type error if PEP 800 lands
```

______________________________________________________________________

## Summary: What to Use Where

| Need                      | Use                                                       |
| ------------------------- | --------------------------------------------------------- |
| Generic class/function    | `class Foo[T]:` / `def f[T](...)` (3.12+, stable)         |
| Type alias                | `type Vector = list[float]` (3.12+, stable)               |
| Default generic type      | `TypeVar("T", default=int)` / `[T = int]` (3.13+, stable) |
| Forward reference         | Just write it — no quotes needed (3.14+, stable)          |
| Introspect annotations    | `annotationlib.get_annotations()` (3.14+, stable)         |
| Read-only TypedDict field | `ReadOnly[FieldType]` (3.13+, stable)                     |
| Narrow type in guard      | `TypeIs[T]` (3.13+, stable), prefer over `TypeGuard`      |
| Accept type expressions   | `TypeForm[T]` (proposed 3.15, draft)                      |
| Close TypedDict           | `TypedDict, closed=True` (proposed 3.15, draft)           |
| Mark deprecated           | `@deprecated("message")` (3.13+, stable)                  |
| Prevent mixed inheritance | `@disjoint_base` (proposed 3.15, draft PEP 800)           |
