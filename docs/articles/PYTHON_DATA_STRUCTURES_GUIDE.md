# Python Data Structures Guide

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Data Structures, List, Tuple, Set, Dict, Comprehension, Looping, collections, deque
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python's built-in data structures — lists, tuples, sets, and dicts — plus comprehension syntax and idiomatic looping patterns. Covers the full method API and when to choose each structure.

______________________________________________________________________

## Lists

### Full Method Reference

```python
a = [3, 1, 4, 1, 5, 9, 2, 6]

a.append(x)          # add x to end
a.extend(iterable)   # add all items from iterable (modifies in place; += works too)
a.insert(i, x)       # insert x before index i
a.remove(x)          # remove first occurrence of x; raises ValueError if absent
a.pop()              # remove and return last item
a.pop(i)             # remove and return item at index i
a.clear()            # remove all items (equivalent to del a[:])
a.index(x)           # position of first x; raises ValueError if absent
a.index(x, start, end)  # search in slice [start:end]
a.count(x)           # number of occurrences of x
a.sort()             # sort in-place (stable; modifies list)
a.sort(key=len, reverse=True)  # custom key
a.reverse()          # reverse in-place
a.copy()             # shallow copy (same as a[:])
```

**Important**: Mutating methods (`sort`, `reverse`, `append`, etc.) return `None` — a deliberate Python design principle. Never chain them: `a.sort().reverse()` raises `AttributeError`.

```python
# Correct pattern for sorted copy:
sorted_copy = sorted(a)         # returns new list; original unchanged
reversed_copy = list(reversed(a))
```

### Stacks and Queues

```python
# Stack (LIFO) — use append/pop — both O(1)
stack = []
stack.append('a')
stack.append('b')
stack.pop()          # 'b'

# Queue (FIFO) — use collections.deque — O(1) on both ends
from collections import deque
queue = deque(['a', 'b', 'c'])
queue.append('d')    # add to right
queue.popleft()      # remove from left ('a') — O(1)

# Don't use list as a queue — list.pop(0) is O(n)
```

### Slicing and `del`

```python
a = [1, 2, 3, 4, 5]

a[1:3]         # [2, 3]   — returns new list; original unchanged
a[::-1]        # [5, 4, 3, 2, 1] — reverse copy

# Slice assignment modifies in place
a[1:3] = [20, 30]       # replace slice
a[1:3] = []             # delete slice (same as del a[1:3])
a[:] = []               # clear the list (same as a.clear())

del a[0]         # delete by index
del a[1:3]       # delete by slice
del a            # delete the variable entirely (object may persist if referenced)
```

______________________________________________________________________

## List Comprehensions

```python
# Basic form
squares = [x**2 for x in range(10)]

# With filter
evens = [x for x in range(20) if x % 2 == 0]

# Nested loops (outer loop first)
pairs = [(x, y) for x in [1, 2, 3] for y in [1, 2, 3] if x != y]

# Tuple expression must be parenthesized
points = [(x, x**2) for x in range(5)]   # [(0,0),(1,1),(2,4)...]

# Equivalent for loop (for comparison)
# result = []
# for x in range(10):
#     result.append(x**2)
```

Prefer list comprehensions over `map()`/`filter()` for readability.

______________________________________________________________________

## Tuples

```python
# Immutable ordered sequence — syntax is the comma, not the parentheses
t = 1, 2, 3           # packing — parentheses optional
t = (1, 2, 3)         # same
empty = ()
singleton = (42,)     # trailing comma required for singleton
singleton = 42,       # also valid

# Unpacking
x, y, z = t           # must match exactly
first, *rest = t       # extended unpacking: first=1, rest=[2,3]

# Swap without temp variable (tuple packing/unpacking)
a, b = b, a

# Tuples can contain mutable objects
t = ([1, 2], [3, 4])
t[0].append(5)         # OK — list inside tuple is mutable
# t[0] = [9]           # TypeError — tuple itself is immutable
```

**When to use tuples vs lists**: tuples for heterogeneous fixed-length data (coordinates, RGB), lists for homogeneous variable-length collections.

______________________________________________________________________

## Sets

```python
# Unordered, no duplicates
s = {1, 2, 3, 4}
s = set()              # IMPORTANT: {} creates an empty dict, not a set

# From iterable (deduplicates)
s = set([1, 2, 2, 3])   # {1, 2, 3}

# Operations
a = {1, 2, 3, 4}
b = {3, 4, 5, 6}

a - b          # {1, 2}      — difference (in a but not b)
a | b          # {1,2,3,4,5,6} — union
a & b          # {3, 4}      — intersection
a ^ b          # {1,2,5,6}   — symmetric difference (in a or b but not both)

# Membership — O(1) average (use set, not list, for large-scale lookups)
3 in s         # True
9 not in s     # True

# Mutation
s.add(5)
s.discard(10)  # no error if absent (prefer over remove)
s.remove(10)   # raises KeyError if absent

# Set comprehension
squared_evens = {x**2 for x in range(10) if x % 2 == 0}
```

______________________________________________________________________

## Dictionaries

```python
# Key-value store; keys must be hashable (immutable)
# Preserves insertion order (Python 3.7+)
d = {'name': 'Alice', 'age': 30}
d = dict(name='Alice', age=30)    # keyword constructor

# Access
d['name']                  # 'Alice' — raises KeyError if missing
d.get('name')              # 'Alice' — returns None if missing
d.get('height', 0)         # 0 — default value if missing

# Modification
d['age'] = 31
d.setdefault('score', 0)   # only sets if key absent; returns value

# Deletion
del d['age']
d.pop('age')               # remove and return value; raises KeyError if absent
d.pop('age', None)         # safe — returns None if absent
d.clear()

# Iteration
for key in d:              # iterates keys
    pass
for key, val in d.items(): # key-value pairs
    pass
for val in d.values():     # values only
    pass
for key in d.keys():       # keys only (redundant with for key in d)
    pass

# Membership test
'name' in d                # True (checks keys, not values)

# Merging (Python 3.9+)
merged = d1 | d2           # new dict; d2 values win on conflict
d1 |= d2                   # update d1 in place

# Dict comprehension
squares = {x: x**2 for x in range(5)}

# From sequences
pairs = [('a', 1), ('b', 2)]
d = dict(pairs)            # {'a': 1, 'b': 2}
```

**Caution with `.get(key)`**: returns `None` for both a missing key and a key whose value is `None`. If you need to distinguish: use `key in d`. See `DICT_GET_SILENT_CLEAR_ON_UPSERT.md` for the upsert pitfall.

______________________________________________________________________

## Looping Idioms

```python
# enumerate — index + value (never use range(len(seq)))
for i, item in enumerate(['a', 'b', 'c']):
    print(i, item)    # 0 a, 1 b, 1 c

for i, item in enumerate(['a', 'b', 'c'], start=1):
    print(i, item)    # 1 a, 2 b, 3 c

# zip — parallel iteration (stops at shortest)
for name, score in zip(['Alice', 'Bob'], [95, 87]):
    print(name, score)

# zip_longest (pads with None by default)
from itertools import zip_longest
for a, b in zip_longest([1, 2, 3], [10, 20]):
    print(a, b)        # 3, None on last pair

# reversed — iterate backwards without copying
for item in reversed([1, 2, 3]):
    print(item)        # 3, 2, 1

# sorted — sorted copy without modifying original
for item in sorted(['banana', 'apple', 'cherry']):
    print(item)

for item in sorted(['banana', 'apple'], key=str.lower, reverse=True):
    print(item)

# Unique sorted values
for item in sorted(set(data)):
    print(item)

# dict.items() — both key and value
for k, v in {'a': 1, 'b': 2}.items():
    print(k, v)

# Modifying during iteration — always iterate a copy
for item in list(my_list):        # list() creates a copy
    if condition(item):
        my_list.remove(item)

# Or collect and apply after:
to_remove = [x for x in my_list if condition(x)]
for x in to_remove:
    my_list.remove(x)
```

______________________________________________________________________

## Conditions and Comparisons

```python
# Membership and identity
'x' in 'text'          # True
'z' not in 'text'       # True
a is b                  # True if same object in memory (identity)
a is not b              # True if different objects
a is None               # canonical None check (never use a == None)

# Chained comparisons (all evaluated left to right, no re-evaluation)
0 < x < 10              # equivalent to (0 < x) and (x < 10)
a < b == c              # (a < b) and (b == c)

# Short-circuit: and/or stop as soon as result is determined
# and returns the first falsy value or the last value
# or  returns the first truthy value or the last value
x = None
y = x or 'default'      # 'default' — common pattern for fallback
z = x and x.value       # None   — safe attribute access if x could be None

# Truthiness rules
# Falsy: False, 0, 0.0, 0j, '', b'', [], (), {}, set(), None
# Truthy: everything else
if items:               # preferred over if len(items) > 0
    process(items)
```

______________________________________________________________________

## Key Points

- Mutable list methods (`sort`, `reverse`, `append`) return `None` — never chain them
- Use `collections.deque` for queues; `list.pop(0)` is O(n)
- `{}` is an empty dict, not an empty set — use `set()` for empty sets
- `dict.get(key)` cannot distinguish "absent key" from "key with value `None`" — use `key in d` when that matters
- Always iterate a copy when modifying a collection during a loop
- Prefer `enumerate()` over `range(len(seq))`; prefer `zip()` for parallel iteration
- `sorted()` returns a new list; `.sort()` mutates in place and returns `None`
- Dicts preserve insertion order since Python 3.7 — use `collections.OrderedDict` only for compatibility with Python 3.6

______________________________________________________________________

## New Built-in Types (3.13–3.15)

> **Note**: Python 3.15 is in active development (alpha/beta). Features marked 3.15 are confirmed in the CPython main branch but may change before the final release. Verify availability in your installed version.

### `frozendict` — Immutable, Hashable Dictionary (PEP 814, proposed for 3.15)

> **Status**: PEP 814 is a draft proposal. `frozendict` is not yet in a stable Python release. Check https://peps.python.org/pep-0814/ for current status before relying on this.

```python
# Proposed API — verify availability in your Python version
config = frozendict(host="localhost", port=8080)

config["host"]       # "localhost"
config["host"] = "x" # TypeError — frozendict is immutable

# Hashable — can be used as a dict key or set element
cache = {config: result}

# Convert from existing dict
d = {"a": 1, "b": 2}
fd = frozendict(d)

# frozendict + dict = dict (returns mutable dict)
merged = frozendict(a=1) | {"b": 2}   # {"a": 1, "b": 2}
```

Until `frozendict` ships in a stable release, use a frozen dataclass or namedtuple as a hashable record, or `types.MappingProxyType` for an immutable (but unhashable) dict view.

______________________________________________________________________

## `copy.replace()` — Create Modified Copies (3.13)

```python
from copy import replace
from dataclasses import dataclass

@dataclass
class Config:
    host: str
    port: int
    debug: bool = False

cfg = Config(host="localhost", port=8080)

# Create modified copy without mutating the original
dev_cfg = replace(cfg, debug=True)
# Config(host='localhost', port=8080, debug=True)

# Works with dataclasses, namedtuples, datetime objects
from datetime import datetime
now = datetime(2026, 5, 31, 14, 30)
later = replace(now, hour=15)
# datetime(2026, 5, 31, 15, 30)
```

Any class that defines `__replace__(self, **changes)` supports `copy.replace()`.

______________________________________________________________________

## Comprehension Unpacking (PEP 798, proposed for 3.15)

> **Status**: PEP 798 is a draft proposal. Verify availability before use. See `PYTHON_NEW_SYNTAX_GUIDE.md` for full coverage.

```python
# Proposed syntax — flatten nested lists
nested = [[1, 2], [3, 4], [5]]
flat = [*sub for sub in nested]     # [1, 2, 3, 4, 5]

# Union of sets
sets = [{1, 2}, {2, 3}]
union = {*s for s in sets}          # {1, 2, 3}

# Merge dicts
dicts = [{"a": 1}, {"b": 2}]
merged = {**d for d in dicts}       # {"a": 1, "b": 2}
```
