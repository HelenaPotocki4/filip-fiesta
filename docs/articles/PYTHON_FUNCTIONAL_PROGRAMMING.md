# Python Functional Programming

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Functional Programming, map, filter, reduce, functools, lru_cache, partial, operator, itertools, starmap, pairwise, higher-order functions, immutability
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python supports functional programming through built-in higher-order functions (`map`, `filter`), `functools`, and the `operator` module. These tools enable concise, composable transformations without explicit loops.

______________________________________________________________________

## `map` and `filter`

```python
numbers = [1, 2, 3, 4, 5, 6]

# map — apply a function to each element
doubled = list(map(lambda x: x * 2, numbers))      # [2, 4, 6, 8, 10, 12]

# filter — keep elements where predicate returns True
evens = list(filter(lambda x: x % 2 == 0, numbers))  # [2, 4, 6]

# map with a named function
def square(x): return x * x
squares = list(map(square, numbers))                 # [1, 4, 9, 16, 25, 36]
```

`map` and `filter` return lazy iterators. Wrap in `list()` when you need all values immediately.

**Prefer comprehensions** for simple cases — they are more readable:

```python
doubled = [x * 2 for x in numbers]          # clearer than map
evens   = [x for x in numbers if x % 2 == 0]  # clearer than filter
```

Use `map`/`filter` when passing an already-named function, or composing with other iterators.

______________________________________________________________________

## `functools.reduce`

```python
from functools import reduce

numbers = [1, 2, 3, 4, 5]

total    = reduce(lambda acc, x: acc + x, numbers)        # 15
product  = reduce(lambda acc, x: acc * x, numbers)        # 120
maximum  = reduce(lambda a, b: a if a > b else b, numbers)  # 5

# With initial value
total = reduce(lambda acc, x: acc + x, numbers, 0)        # 15 (safe on empty list)
```

Always provide an initial value when the input might be empty — `reduce` on an empty sequence without an initial value raises `TypeError`.

For simple aggregations, prefer `sum()`, `max()`, `min()` over `reduce`.

______________________________________________________________________

## `functools` Utilities

### `lru_cache` — Memoization

```python
from functools import lru_cache, cache

@lru_cache(maxsize=128)
def fibonacci(n: int) -> int:
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

fibonacci(50)             # fast — results cached

# cache is lru_cache(maxsize=None) — unlimited cache (Python 3.9+)
@cache
def expensive_lookup(key: str) -> dict:
    return fetch_from_db(key)

fibonacci.cache_info()    # CacheInfo(hits=48, misses=51, maxsize=128, currsize=51)
fibonacci.cache_clear()   # invalidate the cache
```

`lru_cache` requires hashable arguments. Use `@cache` when you want unlimited caching and inputs are always hashable.

### `partial` — Partial Application

```python
from functools import partial

def power(base, exponent):
    return base ** exponent

square = partial(power, exponent=2)
cube   = partial(power, exponent=3)

square(4)    # 16
cube(3)      # 27

# Useful with map
results = list(map(partial(power, exponent=2), [1, 2, 3, 4]))  # [1, 4, 9, 16]
```

`partial` creates a new callable with some arguments pre-filled. Equivalent to a lambda but introspectable and picklable.

### `functools.wraps`

See [Python Decorators & Metaprogramming](PYTHON_DECORATORS_METAPROGRAMMING.md) — `wraps` preserves the original function's metadata when writing decorators.

______________________________________________________________________

## `operator` Module

The `operator` module provides function equivalents of Python operators — useful when you need a callable rather than syntax.

```python
import operator

# Arithmetic
operator.add(3, 4)          # 7  (equivalent to 3 + 4)
operator.mul(3, 4)          # 12
operator.truediv(7, 2)      # 3.5

# Comparisons
operator.lt(3, 4)           # True
operator.eq('a', 'a')       # True

# Attribute and item access
getter = operator.attrgetter('name')
getter(user)                # user.name

itemgetter = operator.itemgetter('id')
itemgetter(record)          # record['id']

# Sort by attribute
users.sort(key=operator.attrgetter('name'))

# Sort by dict key
records.sort(key=operator.itemgetter('score'), reverse=True)

# Chained attribute access
get_city = operator.attrgetter('address.city')
get_city(person)            # person.address.city
```

`attrgetter` and `itemgetter` are faster than equivalent lambdas for sort keys.

______________________________________________________________________

## `itertools` — Advanced Functions

> For the core itertools (`chain`, `cycle`, `islice`, `accumulate`, `groupby`, `combinations`, `permutations`, `product`, etc.) see [Python Iterators & Generators](PYTHON_ITERATORS_AND_GENERATORS.md). Only non-overlapping functions are covered here.

### `starmap` — Apply with Argument Unpacking

```python
from itertools import starmap

# starmap(func, iterable) — calls func(*args) for each item
data = [(2, 5), (3, 2), (10, 3)]
results = list(starmap(pow, data))      # [32, 9, 1000]

# Equivalent to:
results = [pow(*args) for args in data]

# With operator functions
import operator
pairs = [(1, 2), (3, 4), (5, 6)]
sums = list(starmap(operator.add, pairs))  # [3, 7, 11]
```

Use `starmap` when your data is pre-zipped as argument tuples.

### `pairwise` — Consecutive Pairs (Python 3.10+)

```python
from itertools import pairwise

data = [1, 2, 3, 4, 5]
pairs = list(pairwise(data))     # [(1,2), (2,3), (3,4), (4,5)]

# Compute differences between consecutive values
diffs = [b - a for a, b in pairwise(data)]  # [1, 1, 1, 1]

# Detect rises in a time series
rises = [(a, b) for a, b in pairwise(prices) if b > a]
```

______________________________________________________________________

## Composition Pattern

```python
from functools import reduce

def compose(*funcs):
    """Right-to-left function composition: compose(f, g)(x) == f(g(x))"""
    return reduce(lambda f, g: lambda *args: f(g(*args)), funcs)

double  = lambda x: x * 2
add_one = lambda x: x + 1

double_then_add = compose(add_one, double)
double_then_add(5)    # 11  (5*2=10, 10+1=11)
```

______________________________________________________________________

## Quick Reference

| Tool                  | Use Case                               |
| --------------------- | -------------------------------------- |
| `map(f, it)`          | Apply `f` to each item (lazy)          |
| `filter(pred, it)`    | Keep items where `pred` is true (lazy) |
| `reduce(f, it, init)` | Fold iterable to single value          |
| `lru_cache` / `cache` | Memoize pure functions                 |
| `partial(f, ...)`     | Pre-fill function arguments            |
| `operator.attrgetter` | Sort/access by attribute name          |
| `operator.itemgetter` | Sort/access by dict key or index       |
| `starmap(f, pairs)`   | Apply with unpacked argument tuples    |
| `pairwise(it)`        | Consecutive pairs from iterable        |
