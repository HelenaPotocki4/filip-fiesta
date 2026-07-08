# Python Iterators & Generators

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Iterators, Generators, yield, yield from, generator expressions, itertools, StopIteration, lazy evaluation
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python's iterator protocol, generator functions, `yield from`, and generator expressions. Covers when to use generators instead of lists, and the key `itertools` functions that compose them.

______________________________________________________________________

## The Iterator Protocol

Any object that implements `__iter__()` and `__next__()` is an iterator.

```python
# __iter__ returns the iterator object itself
# __next__ returns the next value or raises StopIteration

class CountUp:
    """Counts from start to stop (exclusive)."""
    def __init__(self, start, stop):
        self.current = start
        self.stop = stop

    def __iter__(self):
        return self         # the object is its own iterator

    def __next__(self):
        if self.current >= self.stop:
            raise StopIteration
        val = self.current
        self.current += 1
        return val

for n in CountUp(1, 5):
    print(n)   # 1 2 3 4

# iter() and next() built-in functions desugar to __iter__ and __next__
counter = CountUp(1, 3)
it = iter(counter)       # calls counter.__iter__()
next(it)                 # 1 — calls it.__next__()
next(it)                 # 2
next(it)                 # 3
next(it)                 # StopIteration

# next() with a default — no exception
next(it, None)           # None instead of StopIteration
```

### The `for` Loop Desugared

```python
for item in iterable:
    process(item)

# is equivalent to:
_it = iter(iterable)       # calls __iter__
while True:
    try:
        item = next(_it)   # calls __next__
    except StopIteration:
        break
    process(item)
```

### Iterables vs Iterators

```python
# Iterable: has __iter__ (returns an iterator); can be looped multiple times
my_list = [1, 2, 3]        # iterable
for x in my_list: pass     # OK
for x in my_list: pass     # OK again — fresh iterator each time

# Iterator: has both __iter__ and __next__; can only be consumed once
it = iter(my_list)         # iterator
for x in it: pass          # consumes it
for x in it: pass          # nothing — already exhausted
```

______________________________________________________________________

## Generator Functions

A generator function uses `yield` instead of `return`. Calling it returns a generator object (which implements the iterator protocol automatically). Execution is suspended at each `yield` and resumed on the next `next()` call.

```python
def fibonacci():
    """Infinite Fibonacci generator."""
    a, b = 0, 1
    while True:
        yield a        # suspend here; return a to caller
        a, b = b, a + b

gen = fibonacci()
next(gen)   # 0
next(gen)   # 1
next(gen)   # 1
next(gen)   # 2

# Take first N values
from itertools import islice
list(islice(fibonacci(), 10))   # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

```python
def count_up(start, stop):
    """Simple range-like generator."""
    current = start
    while current < stop:
        yield current
        current += 1

for n in count_up(1, 5):   # 1 2 3 4
    print(n)

# Generator state is preserved between yields
def stateful():
    print("before first yield")
    yield 1
    print("between yields")
    yield 2
    print("after last yield")
    # function returns → StopIteration raised automatically

gen = stateful()
next(gen)   # prints "before first yield", returns 1
next(gen)   # prints "between yields", returns 2
next(gen)   # prints "after last yield", raises StopIteration
```

### `return` in a Generator

```python
def gen_with_return():
    yield 1
    yield 2
    return "done"   # raises StopIteration("done")
                    # value accessible via StopIteration.value

gen = gen_with_return()
try:
    while True:
        next(gen)
except StopIteration as e:
    print(e.value)   # "done"
```

______________________________________________________________________

## `yield from` (Python 3.3+)

Delegates to a sub-iterator, passing through `next()`, `send()`, and `throw()` calls transparently.

```python
def chain(*iterables):
    for it in iterables:
        yield from it      # equivalent to: for item in it: yield item

list(chain([1, 2], [3, 4], [5]))   # [1, 2, 3, 4, 5]

# Useful for flattening nested structures
def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)   # recurse
        else:
            yield item

list(flatten([1, [2, [3, 4]], 5]))  # [1, 2, 3, 4, 5]
```

______________________________________________________________________

## Generator Expressions

Lazy equivalent of list comprehensions — no list is built, items are computed on demand.

```python
# List comprehension — builds entire list immediately
squares_list = [x**2 for x in range(1000000)]   # ~8 MB in memory

# Generator expression — produces one item at a time; uses O(1) memory
squares_gen = (x**2 for x in range(1000000))    # just an object, ~100 bytes

# Use as function argument — outer parens can be omitted
total = sum(x**2 for x in range(100))           # cleaner than sum([...])
first_even = next(x for x in range(100) if x % 2 == 0)   # 0

# Only difference from list comprehension: () instead of []
# Can only be iterated once
gen = (x**2 for x in range(5))
list(gen)   # [0, 1, 4, 9, 16]
list(gen)   # []  — exhausted
```

**When to use generators vs lists**:

- Use generators when you only need one pass over the data (streaming, aggregation)
- Use lists when you need random access, multiple passes, or `len()`

______________________________________________________________________

## Key `itertools` Functions

```python
import itertools

# chain — concatenate iterables
list(itertools.chain([1, 2], [3, 4], [5]))           # [1, 2, 3, 4, 5]
list(itertools.chain.from_iterable([[1,2],[3,4]]))   # [1, 2, 3, 4]

# islice — lazy slice
list(itertools.islice(range(100), 5))                # [0, 1, 2, 3, 4]
list(itertools.islice(range(100), 10, 20, 2))        # [10, 12, 14, 16, 18]

# cycle — repeat infinitely
counter = itertools.cycle(['A', 'B', 'C'])
[next(counter) for _ in range(7)]                   # A B C A B C A

# repeat
list(itertools.repeat(10, 3))                        # [10, 10, 10]

# product — Cartesian product (nested loops)
list(itertools.product('AB', repeat=2))              # AA AB BA BB
list(itertools.product([1,2], ['a','b']))             # (1,'a') (1,'b') (2,'a') (2,'b')

# combinations and permutations
list(itertools.combinations('ABCD', 2))              # AB AC AD BC BD CD
list(itertools.permutations('ABC', 2))               # AB AC BA BC CA CB
list(itertools.combinations_with_replacement('ABC', 2))  # AA AB AC BB BC CC

# groupby — group consecutive equal elements
data = [('A', 1), ('A', 2), ('B', 3), ('B', 4), ('A', 5)]
for key, group in itertools.groupby(data, key=lambda x: x[0]):
    print(key, list(group))   # A [(A,1)(A,2)]; B [(B,3)(B,4)]; A [(A,5)]
# NOTE: input must be sorted by key for expected grouping

# accumulate — running totals
list(itertools.accumulate([1, 2, 3, 4, 5]))          # [1, 3, 6, 10, 15]
list(itertools.accumulate([1, 2, 3], max))            # [1, 2, 3]

# takewhile / dropwhile
list(itertools.takewhile(lambda x: x < 5, [1,3,5,7,1]))  # [1, 3]
list(itertools.dropwhile(lambda x: x < 5, [1,3,5,7,1]))  # [5, 7, 1]

# compress — filter by selector
list(itertools.compress('ABCDEF', [1,0,1,0,1,1]))    # ['A','C','E','F']
```

______________________________________________________________________

## Common Generator Patterns

```python
# Infinite counter
def counter(start=0, step=1):
    n = start
    while True:
        yield n
        n += step

# Read large file line by line without loading it all
def read_lines(filepath):
    with open(filepath, encoding='utf-8') as f:
        yield from f

# Data pipeline
def pipeline(source, *transforms):
    result = source
    for transform in transforms:
        result = transform(result)
    return result

lines = read_lines('data.csv')
stripped = (line.strip() for line in lines)
non_empty = (line for line in stripped if line)
records = (line.split(',') for line in non_empty)

# Lazy transformation chain — each item processed one at a time
for record in records:
    process(record)
```

______________________________________________________________________

## Key Points

- Iterators implement `__iter__` (returns `self`) and `__next__` (returns value or raises `StopIteration`)
- Iterables implement only `__iter__` (returns a fresh iterator); can be looped multiple times
- Generator functions use `yield` instead of `return`; calling them returns a generator object
- `yield` suspends the function and returns a value; execution resumes from that point on the next `next()` call
- `yield from sub_iter` delegates to another iterator — cleaner than a wrapping `for` loop
- Generator expressions `(expr for var in iterable)` are lazy and memory-efficient; use instead of list comprehensions for one-pass aggregation
- Use generators for streaming data, large datasets, infinite sequences, or pipeline processing
- `itertools` provides composable lazy transformers: `chain`, `islice`, `product`, `groupby`, `accumulate`
