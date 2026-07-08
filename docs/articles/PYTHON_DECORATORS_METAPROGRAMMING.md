# Python Decorators & Metaprogramming

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Decorators, Metaprogramming, @property, descriptors, functools.wraps, metaclasses, __init_subclass__, class decorators, wraps, classmethod, staticmethod
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Decorators are callables that wrap functions or classes to add behaviour. Metaprogramming extends this to modifying classes at definition time via descriptors, metaclasses, and `__init_subclass__`.

______________________________________________________________________

## Function Decorators

A decorator is a function that takes a callable and returns a callable.

```python
def log_calls(func):
    def wrapper(*args, **kwargs):
        print(f'Calling {func.__name__}')
        result = func(*args, **kwargs)
        print(f'{func.__name__} returned {result!r}')
        return result
    return wrapper

@log_calls
def add(x, y):
    return x + y

add(1, 2)
# Calling add
# add returned 3
```

`@log_calls` is syntactic sugar for `add = log_calls(add)`.

### Preserving Metadata with `functools.wraps`

Without `wraps`, the wrapper hides the original function's `__name__`, `__doc__`, and `__module__`.

```python
from functools import wraps

def log_calls(func):
    @wraps(func)               # copies __name__, __doc__, __module__, __qualname__
    def wrapper(*args, **kwargs):
        print(f'Calling {func.__name__}')
        return func(*args, **kwargs)
    return wrapper

@log_calls
def add(x, y):
    """Add two numbers."""
    return x + y

add.__name__   # 'add'  (not 'wrapper')
add.__doc__    # 'Add two numbers.'
```

Always use `@wraps` when writing decorators intended for reuse.

______________________________________________________________________

## Decorators with Arguments

Add an outer function that returns the actual decorator.

```python
from functools import wraps

def retry(times=3, exceptions=(Exception,)):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == times - 1:
                        raise
                    print(f'Retry {attempt + 1}/{times}: {e}')
        return wrapper
    return decorator

@retry(times=5, exceptions=(IOError,))
def read_file(path):
    ...
```

______________________________________________________________________

## Class Decorators

Decorators can target classes, modifying or replacing them at definition time.

```python
def singleton(cls):
    instances = {}
    @wraps(cls)
    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    return get_instance

@singleton
class Config:
    def __init__(self):
        self.debug = False
```

> **Note**: This pattern replaces `Config` with a function, so `isinstance(obj, Config)` raises `TypeError`. For singleton behaviour that preserves the class type, use the `SingletonMeta` metaclass shown later in this article.

______________________________________________________________________

## `@property` — Managed Attributes

`@property` exposes a method as an attribute, with optional setter and deleter.

```python
class Temperature:
    def __init__(self, celsius: float):
        self._celsius = celsius

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float):
        if value < -273.15:
            raise ValueError('Below absolute zero')
        self._celsius = value

    @property
    def fahrenheit(self) -> float:
        return self._celsius * 9/5 + 32

t = Temperature(25)
t.celsius          # 25  — calls getter
t.celsius = 100    # calls setter
t.fahrenheit       # 212.0 — computed, read-only
```

Use `@property` to add validation or computation without changing the calling interface.

______________________________________________________________________

## Descriptors

A descriptor is any object that defines `__get__`, `__set__`, or `__delete__`. They are the mechanism behind `@property`, `classmethod`, and `staticmethod`.

```python
class Validator:
    """Descriptor that enforces a type on assignment."""
    def __init__(self, expected_type):
        self.expected_type = expected_type
        self.name = None

    def __set_name__(self, owner, name):
        self.name = name               # called at class definition time

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self                # accessed on the class
        return obj.__dict__.get(self.name)

    def __set__(self, obj, value):
        if not isinstance(value, self.expected_type):
            raise TypeError(f'{self.name} must be {self.expected_type.__name__}')
        obj.__dict__[self.name] = value

class Person:
    name = Validator(str)
    age  = Validator(int)

p = Person()
p.name = 'Alice'    # ok
p.age  = 30         # ok
p.age  = '30'       # TypeError: age must be int
```

`__set_name__` (Python 3.6+) is called automatically during class creation.

______________________________________________________________________

## Metaclasses

A metaclass is the class of a class — it controls how a class is created.

```python
class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Config(metaclass=SingletonMeta):
    def __init__(self):
        self.debug = False

Config() is Config()   # True
```

Metaclasses are rarely needed — prefer class decorators or `__init_subclass__` for most use cases.

______________________________________________________________________

## `__init_subclass__` — Subclass Hooks

`__init_subclass__` is called on the base class whenever a subclass is defined — a lightweight alternative to metaclasses for registration and validation.

```python
class Plugin:
    _registry = {}

    def __init_subclass__(cls, name=None, **kwargs):
        super().__init_subclass__(**kwargs)
        if name:
            Plugin._registry[name] = cls

class CSVPlugin(Plugin, name='csv'):
    pass

class JSONPlugin(Plugin, name='json'):
    pass

Plugin._registry   # {'csv': CSVPlugin, 'json': JSONPlugin}
```

______________________________________________________________________

## Decision Guide

| Need                                         | Use                     |
| -------------------------------------------- | ----------------------- |
| Add behaviour around a function              | Function decorator      |
| Computed/validated attribute                 | `@property`             |
| Reusable attribute validation across classes | Descriptor              |
| Modify/replace a class at definition time    | Class decorator         |
| Subclass registration or validation          | `__init_subclass__`     |
| Control class creation itself                | Metaclass (last resort) |
