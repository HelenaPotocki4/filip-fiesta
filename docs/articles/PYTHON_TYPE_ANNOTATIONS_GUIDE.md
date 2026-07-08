# Python Type Annotations Guide

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Type Hints, Annotations, typing, Optional, Union, TypeVar, Protocol, TypedDict, dataclass, mypy, Generic
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python's static typing system: the `typing` module, built-in generic types (Python 3.9+), `Optional`/`Union`, `TypeVar` for generics, `Protocol` for structural typing, `TypedDict` for typed dicts, and `@dataclass`. Type annotations are informational at runtime — enforced by external type checkers (mypy, pyright).

______________________________________________________________________

## Basics

```python
# Variable annotations
x: int = 42
name: str = "Alice"
items: list[int] = [1, 2, 3]
mapping: dict[str, int] = {"a": 1}

# Function annotations
def greet(name: str) -> str:
    return f"Hello, {name}!"

def process(data: bytes) -> None:
    ...

# Annotations are informational — Python does NOT enforce them at runtime
def f(x: int) -> str:
    return x * 2    # returns int, not str — no runtime error!
```

______________________________________________________________________

## Built-in Generic Types (Python 3.9+)

```python
# Use lowercase built-in types directly (PEP 585)
def process(items: list[int]) -> dict[str, list[int]]:
    ...

# Tuple — fixed-length with specific types
def stats() -> tuple[int, float, str]:
    return (1, 3.14, "ok")

# Tuple of arbitrary length — all same type
def coords() -> tuple[int, ...]:
    return (1, 2, 3)

# Set
def unique(items: list[str]) -> set[str]:
    return set(items)

# For Python 3.8 compatibility, use typing module equivalents
from typing import List, Dict, Tuple, Set   # deprecated in 3.9 but still valid
def old_style(items: List[int]) -> Dict[str, int]:
    ...
```

______________________________________________________________________

## `Optional` and `None`

```python
# Optional[T] means "either T or None"
from typing import Optional

def find_user(user_id: int) -> Optional[dict]:
    ...    # returns dict or None

# Python 3.10+ — use T | None directly (PEP 604)
def find_user(user_id: int) -> dict | None:
    ...

# Always check before use
result = find_user(1)
if result is not None:
    print(result['name'])   # safe

# Optional arguments with None default
def greet(name: str, title: str | None = None) -> str:
    if title is not None:
        return f"Hello, {title} {name}!"
    return f"Hello, {name}!"
```

______________________________________________________________________

## `Union` — Multiple Types

```python
from typing import Union

# Value can be int or str
def process(value: Union[int, str]) -> str:
    return str(value)

# Python 3.10+ — use | directly
def process(value: int | str) -> str:
    return str(value)

# Union with None is Optional
# Union[int, None] == Optional[int] == int | None

# Any — disables type checking for that value
from typing import Any
def passthrough(value: Any) -> Any:
    return value
```

______________________________________________________________________

## `TypeVar` — Generic Functions

```python
from typing import TypeVar

T = TypeVar('T')

# Type checker ensures input and output are the same type
def identity(x: T) -> T:
    return x

identity(42)        # returns int
identity("hello")   # returns str

# Constrained TypeVar
AnyStr = TypeVar('AnyStr', str, bytes)

def concat(a: AnyStr, b: AnyStr) -> AnyStr:
    return a + b

concat("hello", " world")    # str
concat(b"hello", b" world")  # bytes
# concat("hello", b" world") # type error — mixed types

# Bound TypeVar — accepts T or any subclass
from typing import TypeVar
Comparable = TypeVar('Comparable', bound='SupportsLessThan')
```

______________________________________________________________________

## `Protocol` — Structural Typing (Duck Typing with Type Safety)

```python
from typing import Protocol, runtime_checkable

# Define an interface structurally — any class with these methods satisfies it
class Drawable(Protocol):
    def draw(self) -> None: ...
    def resize(self, factor: float) -> None: ...

class Circle:
    def draw(self) -> None:
        print("Drawing circle")

    def resize(self, factor: float) -> None:
        self.radius *= factor

def render(shape: Drawable) -> None:
    shape.draw()

render(Circle())   # OK — Circle has draw() and resize()

# @runtime_checkable — enables isinstance() checks
@runtime_checkable
class Sized(Protocol):
    def __len__(self) -> int: ...

isinstance([], Sized)    # True
isinstance(42, Sized)    # False

# Common stdlib protocols
from typing import Iterable, Iterator, Callable, Sequence

def process_all(items: Iterable[int]) -> int:
    return sum(items)

def apply(fn: Callable[[int, int], int], a: int, b: int) -> int:
    return fn(a, b)
```

______________________________________________________________________

## `TypedDict` — Typed Dictionary Structures

```python
from typing import TypedDict

# All keys required by default
class Movie(TypedDict):
    name: str
    year: int
    rating: float

movie: Movie = {"name": "Inception", "year": 2010, "rating": 8.8}

# Optional keys
from typing import Required, NotRequired  # Python 3.11+

class Config(TypedDict, total=False):
    # total=False makes all keys optional
    host: str
    port: int
    debug: bool

# Mixed: some required, some optional (Python 3.11+)
class Request(TypedDict):
    url: str                         # required
    method: NotRequired[str]         # optional; defaults handled externally
    timeout: NotRequired[float]
```

______________________________________________________________________

## `@dataclass` — Generated Classes

```python
from dataclasses import dataclass, field

@dataclass
class Point:
    x: float
    y: float
    label: str = ""              # field with default

# Generates: __init__, __repr__, __eq__
p = Point(1.0, 2.0)
q = Point(1.0, 2.0)
p == q    # True

# Mutable defaults require field()
@dataclass
class Inventory:
    items: list[str] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)

# Frozen (immutable) — generates __hash__ too
@dataclass(frozen=True)
class Config:
    host: str
    port: int = 8080

c = Config("localhost")
hash(c)    # works because frozen=True

# Ordered — generates __lt__, __le__, etc.
@dataclass(order=True)
class Priority:
    level: int
    name: str = field(compare=False)   # exclude from ordering

# Post-init processing
@dataclass
class Circle:
    radius: float
    area: float = field(init=False)    # not a constructor parameter

    def __post_init__(self):
        self.area = 3.14159 * self.radius ** 2
```

______________________________________________________________________

## `Final` and `ClassVar`

```python
from typing import Final, ClassVar

# Final — constant; cannot be reassigned
MAX_SIZE: Final = 100
MAX_SIZE = 200   # type error (runtime: no error, but mypy catches it)

# ClassVar — class-level attribute (not instance variable)
class Counter:
    count: ClassVar[int] = 0    # shared across all instances

    def __init__(self):
        Counter.count += 1
        self.id: int = Counter.count    # instance variable
```

______________________________________________________________________

## `Callable`

```python
from typing import Callable

# Callable[[arg_types...], return_type]
def apply(fn: Callable[[int, int], int], x: int, y: int) -> int:
    return fn(x, y)

def apply_any(fn: Callable[..., int]) -> int:   # any args, returns int
    return fn()

# Callable with no args
def run(callback: Callable[[], None]) -> None:
    callback()
```

______________________________________________________________________

## Gradual Typing and Escape Hatches

```python
from typing import Any, cast

# Any — opt out of type checking
def unsafe(data: Any) -> Any:
    return data.whatever    # no type error — Any is unchecked

# cast — tell type checker to treat a value as a specific type
# (no runtime effect — just a type annotation hint)
result = cast(int, some_function())

# TYPE_CHECKING — avoid circular imports and runtime overhead
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from mymodule import MyClass    # only imported during type checking, not at runtime

# type: ignore — silence specific type errors
x = some_dynamic_call()  # type: ignore[assignment]
```

______________________________________________________________________

## Key Points

- Type annotations are informational at runtime; use mypy (`python -m mypy`) or pyright to enforce them
- Python 3.10+: use `T | None` instead of `Optional[T]`; use `A | B` instead of `Union[A, B]`
- Python 3.9+: use `list[int]`, `dict[str, int]` directly instead of `List`, `Dict` from `typing`
- `Protocol` enables structural typing — any class with the right methods satisfies the protocol, no inheritance needed
- `TypedDict` is the right type for dict-shaped data with known keys; use `@dataclass` for richer objects
- `@dataclass(frozen=True)` generates `__hash__` — use for immutable value objects that need to be dict keys or set members
- `field(default_factory=list)` is required for mutable defaults in `@dataclass` — same rule as `__init__`
- `TypeVar` links input and output types — use it when the return type depends on the input type
- `Any` disables checking; use `cast()` and `# type: ignore` as last resorts, not defaults
