# Python: T-strings (Template String Literals) — PEP 750 (3.14)

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, t-strings, template strings, PEP 750, string.templatelib, f-strings, SQL injection, HTML escaping, security
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python 3.14 introduced **t-strings** (template string literals) via PEP 750. T-strings look like f-strings (`t'...'`) but instead of returning a `str`, they return a `Template` object from `string.templatelib`. The `Template` is a structured representation of the string that calling code can process — enabling safe interpolation for SQL, HTML, logging, and other contexts where raw string interpolation is dangerous.

**T-strings do NOT produce strings** — they produce `Template` objects. The caller decides how to render them.

______________________________________________________________________

## Syntax

```python
from string.templatelib import Template

name = "Alice"
greeting = t"Hello, {name}!"   # returns Template, not str
type(greeting)                  # <class 'string.templatelib.Template'>
```

Every t-string creates a `Template` containing:

- **`strings`**: tuple of the literal text parts between interpolations
- **`interpolations`**: tuple of `Interpolation` objects, one per `{expr}`

```python
name = "Alice"
t = t"Hello, {name}! You have {42} messages."

t.strings        # ('Hello, ', '! You have ', ' messages.')
t.interpolations # (Interpolation('Alice', 'name', None, ''), Interpolation(42, '42', None, ''))
```

______________________________________________________________________

## The `Interpolation` Object

Each `{expr}` in a t-string becomes an `Interpolation`:

```python
from string.templatelib import Interpolation

age = 30
t = t"Age: {age!r:.2f}"

interp = t.interpolations[0]
interp.value       # 30          — the evaluated expression value
interp.expression  # 'age'       — the source expression text
interp.conversion  # 'r'         — conversion flag (r/s/a or None)
interp.format_spec # '.2f'       — format spec string
```

______________________________________________________________________

## Converting a Template to a String

T-strings don't render themselves. You write a function (or use a library's function):

```python
from string.templatelib import Template, Interpolation

def render(template: Template) -> str:
    parts = []
    for item in template:   # iterates strings and Interpolations in order
        if isinstance(item, str):
            parts.append(item)
        else:
            parts.append(format(item.value, item.format_spec or ""))
    return "".join(parts)

name = "World"
result = render(t"Hello, {name}!")
# 'Hello, World!'
```

The standard library does not provide a default renderer — t-strings are deliberately "raw" so each use case can apply its own escaping.

______________________________________________________________________

## Use Cases

### SQL — Preventing Injection

```python
from string.templatelib import Template, Interpolation
import sqlite3

def sql_query(conn: sqlite3.Connection, template: Template):
    parts = []
    params = []
    for item in template:
        if isinstance(item, str):
            parts.append(item)
        else:
            parts.append("?")        # placeholder, not the value
            params.append(item.value)
    query = "".join(parts)
    return conn.execute(query, params)

username = "alice'; DROP TABLE users; --"
sql_query(conn, t"SELECT * FROM users WHERE name = {username}")
# Safe — username is a parameter, never in the SQL string
```

With f-strings, the same code would be a SQL injection vulnerability:

```python
# DANGEROUS — never do this
cursor.execute(f"SELECT * FROM users WHERE name = '{username}'")
```

### HTML — Auto-Escaping

```python
from html import escape
from string.templatelib import Template, Interpolation

def html(template: Template) -> str:
    parts = []
    for item in template:
        if isinstance(item, str):
            parts.append(item)
        else:
            parts.append(escape(str(item.value)))
    return "".join(parts)

user_input = "<script>alert('xss')</script>"
safe = html(t"<p>Hello, {user_input}!</p>")
# '<p>Hello, &lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;!</p>'
```

### Structured Logging

```python
import logging
from string.templatelib import Template, Interpolation

def log_template(logger: logging.Logger, level: int, template: Template) -> None:
    # Build message with lazy formatting
    msg_parts = []
    extra = {}
    for item in template:
        if isinstance(item, str):
            msg_parts.append(item)
        else:
            key = item.expression
            extra[key] = item.value
            msg_parts.append(f"{{{key}}}")
    logger.log(level, "".join(msg_parts), extra=extra)

user_id = 42
action = "login"
log_template(logger, logging.INFO, t"User {user_id} performed {action}")
# Logs: "User {user_id} performed {action}" with structured fields user_id=42, action='login'
```

______________________________________________________________________

## T-strings vs F-strings

| Aspect                  | f-string      | t-string                                    |
| ----------------------- | ------------- | ------------------------------------------- |
| Return type             | `str`         | `Template`                                  |
| Values embedded         | At creation   | At creation (stored, not rendered)          |
| Rendering               | Automatic     | Manual (caller decides)                     |
| Safe for SQL            | No            | Yes (with proper renderer)                  |
| Safe for HTML           | No            | Yes (with proper renderer)                  |
| Multi-line              | Yes (PEP 701) | Yes                                         |
| Format specs            | Yes           | Yes (stored in `Interpolation.format_spec`) |
| Conversion (`!r`, `!s`) | Yes           | Yes (stored in `Interpolation.conversion`)  |
| Nesting                 | Yes           | Yes                                         |

```python
# F-string: immediate string
name = "Alice"
f"Hello, {name}!"     # 'Hello, Alice!'

# T-string: deferred Template
t"Hello, {name}!"     # Template object
```

______________________________________________________________________

## Iterating a Template

`Template` is iterable — iterates `str` and `Interpolation` items in document order:

```python
t = t"Hello, {name}! You are {age} years old."

for item in t:
    if isinstance(item, str):
        print(f"Literal: {item!r}")
    else:
        print(f"Expr: {item.expression!r} = {item.value!r}")

# Literal: 'Hello, '
# Expr: 'name' = 'Alice'
# Literal: '! You are '
# Expr: 'age' = 30
# Literal: ' years old.'
```

______________________________________________________________________

## Nesting T-strings

```python
inner = t"inner {1 + 1}"
outer = t"outer {inner} end"
# outer.interpolations[0].value is the inner Template object
```

T-strings can be nested — the inner template is available as a value in the outer template's interpolations.

______________________________________________________________________

## Key Rules

| Rule                                          | Detail                                                                     |
| --------------------------------------------- | -------------------------------------------------------------------------- |
| T-strings return `Template`, not `str`        | Cannot use where `str` is expected without a renderer                      |
| Write a renderer for each context             | SQL needs parameterization; HTML needs escaping; logging needs structuring |
| Iterate with `isinstance(item, str)`          | Each item is either `str` (literal) or `Interpolation` (expression)        |
| `Interpolation` stores expression source      | `.expression` gives the source code text, useful for structured logging    |
| Use t-strings anywhere injection is a risk    | SQL, HTML, shell commands, URLs — anywhere f-strings would be dangerous    |
| Standard library provides no default renderer | Intentional — context-specific rendering is the whole point                |
