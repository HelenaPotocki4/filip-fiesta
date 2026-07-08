# Python Modules & Imports Guide

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Modules, Imports, Packages, sys.path, __init__.py, relative imports, __name__, importlib
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python's module and package system: how files become importable modules, every import style, `sys.path` resolution order, packages, `__init__.py`, and relative imports.

______________________________________________________________________

## Modules

Any `.py` file is a module. Its module name is the filename without the `.py` extension.

```python
# fibo.py
def fib(n):
    a, b = 0, 1
    while a < n:
        print(a, end=' ')
        a, b = b, a+b

def fib2(n):
    result = []
    a, b = 0, 1
    while a < n:
        result.append(a)
        a, b = b, a+b
    return result
```

### `__name__` and the Script Guard

```python
# When Python runs a file directly, __name__ is set to "__main__"
# When imported as a module, __name__ is set to the module's name ("fibo")

if __name__ == "__main__":
    # Code here only runs when file is executed directly, not when imported
    import sys
    fib(int(sys.argv[1]))
```

Use this pattern to make files both importable as a library AND runnable as a script.

______________________________________________________________________

## Import Styles

```python
# 1. Import the module — access via dotted name
import fibo
fibo.fib(100)
fibo.fib2(10)

# 2. Import specific names into current namespace
from fibo import fib, fib2
fib(100)            # no module prefix needed

# 3. Import everything (avoid in production code)
from fibo import *  # imports all names not starting with _
                    # pollutes namespace; breaks on name conflicts

# 4. Import with alias
import fibo as fb
fb.fib(100)

# 5. Import name with alias
from fibo import fib as fibonacci
fibonacci(100)
```

**Rule of thumb**: use `import module` for clarity (callers see the module name); use `from module import name` only when the name is used frequently and there's no ambiguity.

______________________________________________________________________

## Module Search Order (`sys.path`)

When you `import fibo`, Python searches in this order:

1. **Script directory** — the directory of the script being run (or the current directory in interactive mode)
1. **`PYTHONPATH`** — directories listed in the `PYTHONPATH` environment variable
1. **Installation defaults** — standard library, then `site-packages`

```python
import sys
print(sys.path)      # see the current search path

# Add a directory at runtime (prefer virtual environments instead)
sys.path.insert(0, '/my/custom/path')
```

**Pitfall**: If your script is named `json.py`, `import json` finds your file first, shadowing the stdlib module. Never name your files after stdlib modules.

______________________________________________________________________

## Module Caching and Reloading

```python
# Each module is imported once per interpreter session — subsequent imports
# return the cached version from sys.modules

import fibo     # first import: executes module-level code
import fibo     # second import: returns cached module (code NOT re-executed)

# Force reload (useful in interactive sessions)
import importlib
importlib.reload(fibo)
```

Compiled `.pyc` files are stored in `__pycache__/fibo.cpython-312.pyc` and reused when the source hasn't changed (based on timestamp + size).

______________________________________________________________________

## Introspection

```python
import fibo

dir(fibo)       # list all names defined in the module
# ['__builtins__', '__doc__', '__file__', '__name__', '__package__', 'fib', 'fib2']

dir()           # list names in the current (global) namespace

import builtins
dir(builtins)   # list all built-in names (len, print, int, etc.)
```

______________________________________________________________________

## Packages

A package is a directory that contains an `__init__.py` file. The package name is the directory name.

```text
sound/                    # package
    __init__.py           # required marker (may be empty)
    formats/
        __init__.py
        wavread.py
        aiffread.py
    effects/
        __init__.py
        echo.py
        surround.py
    filters/
        __init__.py
        equalizer.py
```

### Importing from Packages

```python
# Option 1: import submodule; access via dotted name
import sound.effects.echo
sound.effects.echo.echofilter(input, output)  # full dotted path required

# Option 2: import submodule directly
from sound.effects import echo
echo.echofilter(input, output)

# Option 3: import the specific name
from sound.effects.echo import echofilter
echofilter(input, output)

# Option 4: alias
from sound.effects import echo as fx_echo
```

### `__init__.py`

```python
# sound/__init__.py can define package-level names
# Often used to:
# 1. Re-export names for a cleaner public API
from sound.effects.echo import echofilter  # now accessible as sound.echofilter

# 2. Control what 'from sound import *' imports
__all__ = ['formats', 'effects', 'filters']  # if omitted, import * gets nothing useful

# 3. Run package initialization code
print("sound package loaded")   # runs on first import of any sound submodule
```

### `__all__` for Wildcard Control

```python
# In mymodule.py
__all__ = ['public_func', 'PublicClass']   # only these exported by 'from mymodule import *'
# Functions/classes NOT in __all__ are still importable directly; __all__ only affects *
```

______________________________________________________________________

## Relative Imports (Within a Package)

Relative imports use `.` (current package) and `..` (parent package). They only work inside packages — not in top-level scripts.

```python
# sound/effects/surround.py

# Relative import of sibling module
from . import echo                       # sound.effects.echo
from .echo import echofilter             # directly import name

# Relative import from parent package
from .. import formats                   # sound.formats
from ..filters import equalizer          # sound.filters.equalizer
```

**Rule**: Use absolute imports (`from sound.effects import echo`) by default. Use relative imports only for intra-package references when the package may be renamed or relocated.

______________________________________________________________________

## Common Pitfalls

```python
# 1. File named after stdlib module
# json.py          ← BAD: shadows stdlib json
# requests.py      ← BAD: shadows installed package

# 2. Circular imports — A imports B, B imports A
# Solution: move shared code to a third module C

# 3. import * in production code
from os.path import *   # unclear what's in namespace; breaks on updates

# 4. Forgetting __init__.py (in Python 3.3+, directories without __init__.py
#    are "namespace packages" — importable but behave differently)

# 5. Modifying sys.path permanently
sys.path.append(...)    # persists for session; use virtual environments instead
```

______________________________________________________________________

## Key Points

- Any `.py` file is a module; any directory with `__init__.py` is a package
- `if __name__ == "__main__":` makes a file both importable and runnable as a script
- Module code executes once; subsequent imports return the cached `sys.modules` entry
- `dir(module)` shows all names; `dir()` shows the current namespace
- Use absolute imports by default; relative imports for intra-package references
- Never name your files the same as stdlib modules — the script directory is searched first
- `__all__` controls what `from module import *` exports; does not restrict direct imports
- `importlib.reload()` forces re-execution of a module (interactive sessions only)
