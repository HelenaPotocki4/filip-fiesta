# Python OOP Guide

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, OOP, Classes, Inheritance, MRO, super, dunder methods, dataclass, staticmethod, classmethod, __init__
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python's object-oriented model: class definition, instance vs class variables, the attribute lookup chain, name mangling, single and multiple inheritance, the MRO, key dunder methods, `@staticmethod`/`@classmethod`, and `@dataclass`.

______________________________________________________________________

## Class Definition

```python
class Dog:
    """A simple dog class."""

    # Class variable — shared by all instances
    species = 'Canis familiaris'

    def __init__(self, name, age):
        # Instance variables — unique to each instance
        self.name = name
        self.age = age

    def __repr__(self):
        return f"Dog(name={self.name!r}, age={self.age!r})"

    def __str__(self):
        return f"{self.name} ({self.age} years old)"

    def bark(self):
        return f"{self.name} says Woof!"

d = Dog('Rex', 3)
print(d)           # calls __str__: 'Rex (3 years old)'
repr(d)            # calls __repr__: "Dog(name='Rex', age=3)"
d.bark()           # 'Rex says Woof!'
Dog.species        # 'Canis familiaris'
d.species          # 'Canis familiaris' — found via class lookup
```

`self` is a convention, not a keyword. Python passes the instance as the first argument automatically.

______________________________________________________________________

## Instance vs Class Variables

```python
class Counter:
    count = 0    # class variable — SHARED across all instances

    def __init__(self):
        Counter.count += 1

c1 = Counter()
c2 = Counter()
Counter.count    # 2

# TRAP: mutable class variables
class Bag:
    items = []   # shared list — all instances share the same list!

Bag().items.append(1)
Bag().items      # [1]  — BUG: affects all instances

# CORRECT: initialize in __init__
class Bag:
    def __init__(self):
        self.items = []   # each instance gets its own list
```

**Rule**: Put mutable defaults in `__init__`, not as class-level attributes. See `PRESERVE_EXISTING_STATE_BACK_CALC_PATTERN.md` for the `None`-sentinel pattern.

______________________________________________________________________

## Attribute Lookup Order

For `obj.attr`:

1. `obj.__dict__` (instance dictionary)
1. `type(obj).__dict__` (class dictionary)
1. Base class dictionaries (following MRO)
1. `__getattr__` (if defined, as a fallback)

```python
class A:
    x = 'class'

a = A()
a.x         # 'class'  — found in class dict
a.x = 'instance'
a.x         # 'instance' — instance dict shadows class dict
A.x         # 'class'  — class dict unchanged
del a.x
a.x         # 'class'  — instance dict entry removed; falls back to class
```

______________________________________________________________________

## Name Mangling

```python
class MyClass:
    def __init__(self):
        self._private = 'by convention, not enforced'   # single underscore
        self.__mangled = 'becomes _MyClass__mangled'    # double underscore

obj = MyClass()
obj._private          # accessible (convention only)
obj.__mangled         # AttributeError
obj._MyClass__mangled # accessible — mangling is just renaming, not true privacy

# Use __name only when subclass attribute collision is a real risk
# (e.g., a framework class that users will subclass heavily)
# For normal internal attributes, _name is sufficient
```

______________________________________________________________________

## Inheritance

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        raise NotImplementedError("Subclasses must implement speak()")

    def __str__(self):
        return self.name

class Dog(Animal):
    def speak(self):
        return f"{self.name}: Woof!"

class Cat(Animal):
    def speak(self):
        return f"{self.name}: Meow!"
    
    def __str__(self):
        return f"Cat({self.name})"

# super() — call the parent's method (preferred over Base.method(self))
class GuideDog(Dog):
    def __init__(self, name, owner):
        super().__init__(name)   # calls Dog.__init__ → Animal.__init__
        self.owner = owner

    def speak(self):
        return super().speak() + " (Guide dog)"

# Type checking
d = Dog('Rex')
isinstance(d, Dog)     # True
isinstance(d, Animal)  # True — checks the MRO
issubclass(Dog, Animal)  # True
```

______________________________________________________________________

## Multiple Inheritance and MRO

Python uses C3 linearization (MRO — Method Resolution Order) to determine which method to call.

```python
class A:
    def method(self):
        print("A")

class B(A):
    def method(self):
        print("B")
        super().method()

class C(A):
    def method(self):
        print("C")
        super().method()

class D(B, C):
    def method(self):
        print("D")
        super().method()

D().method()   # D → B → C → A (C3 linearization)
D.__mro__      # (<class 'D'>, <class 'B'>, <class 'C'>, <class 'A'>, <class 'object'>)
```

**Cooperative multiple inheritance**: every class in the chain calls `super().method()` — this allows the MRO to ensure every class's implementation runs exactly once.

______________________________________________________________________

## Key Dunder Methods

```python
class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y

    # String representations
    def __str__(self):
        return f"({self.x}, {self.y})"         # str() and print()

    def __repr__(self):
        return f"Vector({self.x!r}, {self.y!r})"  # repr(), REPL display

    # Arithmetic
    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __mul__(self, scalar):
        return Vector(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar):                # right-hand multiply: 3 * v
        return self.__mul__(scalar)

    # Comparison
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __lt__(self, other):
        return abs(self) < abs(other)

    def __hash__(self):
        return hash((self.x, self.y))          # required if __eq__ defined

    # Container-like
    def __len__(self):
        return 2

    def __getitem__(self, i):
        return (self.x, self.y)[i]

    def __contains__(self, val):
        return val in (self.x, self.y)

    # Numeric
    def __abs__(self):
        return (self.x**2 + self.y**2) ** 0.5

    def __bool__(self):
        return bool(self.x or self.y)          # falsy if both are 0
```

**Note**: If you define `__eq__`, Python sets `__hash__` to `None` (unhashable) unless you also define `__hash__`. Always define both together or explicitly set `__hash__ = None` to mark as intentionally unhashable.

______________________________________________________________________

## `@staticmethod` and `@classmethod`

```python
class Date:
    def __init__(self, year, month, day):
        self.year, self.month, self.day = year, month, day

    @classmethod
    def from_string(cls, date_str):
        """Alternative constructor. cls is the class (enables subclassing)."""
        year, month, day = map(int, date_str.split('-'))
        return cls(year, month, day)   # cls, not Date — works for subclasses too

    @staticmethod
    def is_valid(date_str):
        """Utility with no access to class or instance."""
        parts = date_str.split('-')
        return len(parts) == 3 and all(p.isdigit() for p in parts)

d = Date.from_string('2026-05-31')   # classmethod
Date.is_valid('2026-05-31')          # staticmethod
```

______________________________________________________________________

## `@dataclass` (Python 3.7+)

```python
from dataclasses import dataclass, field

@dataclass
class Point:
    x: float
    y: float
    label: str = ''           # default value

@dataclass
class Inventory:
    items: list = field(default_factory=list)   # mutable default requires field()
    name: str = 'unnamed'

# Generates: __init__, __repr__, __eq__ automatically
p = Point(1.0, 2.0)
q = Point(1.0, 2.0)
p == q          # True  (value equality via __eq__)

# Frozen dataclass (immutable — also generates __hash__)
@dataclass(frozen=True)
class Config:
    host: str
    port: int = 8080

# Order comparison
@dataclass(order=True)
class Priority:
    level: int
    name: str = field(compare=False)   # exclude from comparison
```

______________________________________________________________________

## Key Points

- Instance variables go in `__init__`; class variables (shared state) go at class body level
- Mutable class-level variables (`[]`, `{}`) are shared — always initialize in `__init__`
- `super().method()` is preferred over `Base.method(self)`; enables cooperative multiple inheritance
- `isinstance(obj, cls)` checks the full MRO; always use it over `type(obj) == cls`
- If you define `__eq__`, also define `__hash__`; if the object should be unhashable, set `__hash__ = None`
- `__repr__` should return a string that could reproduce the object; `__str__` is for display
- `@classmethod` receives the class as first arg (`cls`) — useful for alternative constructors
- `@dataclass` eliminates boilerplate; use `field(default_factory=...)` for mutable defaults
- `_name` for non-public attributes (convention); `__name` only when subclass collision is a real concern
