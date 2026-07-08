# Python I/O, Formatting & Serialization

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, f-strings, File I/O, JSON, Serialization, Formatting, Encoding, pickle, open, with
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

String formatting (f-strings, `str.format`, legacy `%`), file I/O with context managers, and data serialization (JSON, pickle). Covers the modern idioms and the encoding rules that prevent platform-dependent bugs.

______________________________________________________________________

## `str()` vs `repr()`

```python
# str()  — human-readable output (used by print)
# repr() — unambiguous representation (used in REPL, logs, debug)

s = 'hello\nworld'
str(s)    # 'hello\nworld'    (newline interpreted)
repr(s)   # "'hello\\nworld'" (escaped, with quotes)

print(str(s))    # hello
#                  world
print(repr(s))   # 'hello\nworld'
```

______________________________________________________________________

## String Formatting

### f-strings (Preferred — Python 3.6+)

```python
name = 'Alice'
score = 95.678

# Basic substitution
f"Hello, {name}!"                  # 'Hello, Alice!'

# Format spec (same as str.format)
f"{score:.2f}"                     # '95.68'
f"{score:10.2f}"                   # '     95.68' (10-char field, right-aligned)
f"{name:<10}"                      # 'Alice     ' (left-aligned, 10 chars)
f"{name:^10}"                      # '  Alice   ' (centered)
f"{1000000:,}"                     # '1,000,000' (thousand separator)
f"{255:#x}"                        # '0xff' (hex with prefix)
f"{0.5:.0%}"                       # '50%' (percentage)

# Conversion flags
value = 3.14
f"{value!s}"                       # str(value)  → '3.14'
f"{value!r}"                       # repr(value) → '3.14'
f"{value!a}"                       # ascii(value)

# Self-documenting expressions (Python 3.8+) — great for debugging
x = 42
f"{x=}"                            # 'x=42'
f"{x * 2 + 1=}"                    # 'x * 2 + 1=85'

# Arbitrary expressions
f"{2 ** 10}"                       # '1024'
f"{'hello'.upper()}"               # 'HELLO'
f"{[x**2 for x in range(3)]}"      # '[0, 1, 4]'
```

### `str.format()`

```python
# Positional
"{0} and {1}".format("spam", "eggs")       # 'spam and eggs'
"{1} and {0}".format("spam", "eggs")       # 'eggs and spam'

# Keyword
"{name} is {age} years old".format(name="Alice", age=30)

# Dict unpacking
d = {'name': 'Bob', 'score': 42}
"Name: {name}, Score: {score}".format(**d)

# Format spec
"{0:.3f}".format(3.14159)          # '3.142'
"{0:10}".format("left")            # 'left      '

# Accessing attributes/items
"{0.real} + {0.imag}j".format(3+5j)
"{data[0]}".format(data=[1,2,3])
```

### Legacy `%` Operator (Avoid in New Code)

```python
# Still valid but f-strings are preferred
"Value: %5.3f" % 3.14159           # 'Value: 3.142'
"%s has %d items" % ("bag", 3)
```

### Manual Formatting Methods

```python
"hello".ljust(10)        # 'hello     '
"hello".rjust(10)        # '     hello'
"hello".center(11)       # '   hello   '
"42".zfill(5)            # '00042'      (zero-pad)
```

______________________________________________________________________

## File I/O

### Always Use `with` (Context Manager)

```python
# with guarantees the file is closed even if an exception occurs
with open('file.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# Equivalent without with (error-prone):
# f = open('file.txt')
# try:
#     content = f.read()
# finally:
#     f.close()
```

### Open Modes

| Mode   | Meaning                                   |
| ------ | ----------------------------------------- |
| `'r'`  | Read text (default) — file must exist     |
| `'w'`  | Write text — creates or truncates         |
| `'a'`  | Append text — creates or appends          |
| `'r+'` | Read and write text                       |
| `'rb'` | Read binary                               |
| `'wb'` | Write binary                              |
| `'x'`  | Exclusive creation — fails if file exists |

### Reading

```python
with open('data.txt', 'r', encoding='utf-8') as f:
    # Read entire file as one string
    content = f.read()

    # Read all lines as a list (including \n)
    lines = f.readlines()

    # Read one line at a time (memory efficient)
    line = f.readline()

# Iterate line by line (most memory-efficient)
with open('data.txt', encoding='utf-8') as f:
    for line in f:
        process(line.rstrip('\n'))
```

### Writing

```python
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write("First line\n")
    f.write("Second line\n")

# Write all lines at once
lines = ['line1\n', 'line2\n', 'line3\n']
with open('output.txt', 'w', encoding='utf-8') as f:
    f.writelines(lines)       # does NOT add newlines — you must include them
```

### Random Access

```python
with open('data.bin', 'rb') as f:
    f.seek(10)                # move to byte 10 from start
    f.seek(-5, 2)             # move 5 bytes before end (whence=2)
    f.seek(0)                 # back to start
    pos = f.tell()            # current position in bytes
    chunk = f.read(100)       # read 100 bytes
```

### Encoding Rules

```python
# Always specify encoding= for text files
# Platform defaults differ: UTF-8 (Linux/Mac), cp1252 (Windows)

with open('file.txt', encoding='utf-8') as f:         # good
    pass

with open('file.txt') as f:                           # risky — platform-dependent
    pass

# Binary mode never decodes — use for images, pickled data, etc.
with open('image.png', 'rb') as f:
    data = f.read()    # bytes object
```

______________________________________________________________________

## JSON Serialization

```python
import json

# Python → JSON string
data = {'name': 'Alice', 'scores': [95, 87, 92], 'active': True}
json_str = json.dumps(data)              # compact
json_str = json.dumps(data, indent=2)    # pretty-printed

# JSON string → Python
loaded = json.loads(json_str)

# Python → JSON file (use UTF-8 always)
with open('data.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2)

# JSON file → Python
with open('data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
```

### JSON Type Mapping

| Python          | JSON            |
| --------------- | --------------- |
| `dict`          | `{}` object     |
| `list`, `tuple` | `[]` array      |
| `str`           | `"string"`      |
| `int`, `float`  | `number`        |
| `True`, `False` | `true`, `false` |
| `None`          | `null`          |

**Limitation**: JSON cannot represent Python-specific types (`datetime`, `set`, custom classes). For those, either convert before serialization or use a custom encoder.

```python
# Custom encoder for datetime
import json
from datetime import datetime

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

json.dumps({'ts': datetime.now()}, cls=DateTimeEncoder)
```

______________________________________________________________________

## Pickle (Python-Only)

```python
import pickle

# Serialize any Python object to bytes
data = {'key': [1, 2, 3], 'fn': lambda x: x}  # even lambdas
with open('data.pkl', 'wb') as f:
    pickle.dump(data, f)

# Deserialize
with open('data.pkl', 'rb') as f:
    loaded = pickle.load(f)
```

**WARNING**: Never unpickle data from an untrusted source — pickle can execute arbitrary code during deserialization. Use JSON for data exchange; use pickle only for Python-internal caching where you control both ends.

______________________________________________________________________

## Key Points

- f-strings are the modern standard for string formatting (Python 3.6+)
- Always `with open(...) as f:` — guarantees close even on exception
- Always specify `encoding="utf-8"` for text files — platform defaults differ
- `f.readlines()` returns lines including `\n`; iterate directly over `f` for memory-efficient line-by-line reading
- JSON: use `json.dump/load` for files, `json.dumps/loads` for strings; files must be UTF-8
- Pickle: Python-only; never unpickle untrusted data — use JSON for data exchange
- `f'{x=}'` (Python 3.8+) prints the expression and its value — invaluable for debugging
