# FEATURE: Python 3.12–3.16 KB Update

**Status**: Implemented
**Priority**: Medium
**Estimated**: ~5h
**Created**: 2026-05-31
**Branch**: `feature/python-3-16-kb-update`

---

## Overview

The KB has 29 Python articles covering foundational Python, all created before the major language changes in Python 3.12–3.15 landed. The Python 3.16 tutorial and What's New docs for 3.13–3.16 reveal significant coverage gaps in: new generic type syntax, t-strings, free-threading/subinterpreters, f-string formalization, lazy imports, new stdlib modules, and pathlib improvements.

**Source**: https://docs.python.org/3.16/tutorial/index.html and What's New docs (3.13–3.16)

---

## New Articles (6)

| # | Filename | Topic | Key PEPs/Versions |
|---|----------|-------|-------------------|
| 1 | `PYTHON_MODERN_TYPING_GUIDE.md` | Type parameters (`class Stack[T]:`), deferred annotations + `annotationlib`, TypeVar defaults, `ReadOnly`, `TypeIs`, `TypeForm`, TypedDict `closed`/`extra_items`, `disjoint_base` | PEP 695 (3.12), 649/749 (3.14), 696 (3.13), 705 (3.13), 742 (3.13), 747 (3.15), 728 (3.15), 800 (3.15) |
| 2 | `PYTHON_TSTRINGS_GUIDE.md` | t-string syntax (`t'...'`), `string.templatelib.Template`, `Interpolation` objects, use cases (SQL, HTML, logging), contrast with f-strings | PEP 750 (3.14) |
| 3 | `PYTHON_FREE_THREADING_GUIDE.md` | GIL-optional builds (`python3.13t`), `sys._is_gil_enabled()`, `concurrent.interpreters`, `InterpreterPoolExecutor`, experimental JIT, when vs multiprocessing vs asyncio | PEP 703 (3.13), PEP 744 (3.13 JIT), PEP 734 (3.14) |
| 4 | `PYTHON_NEW_SYNTAX_GUIDE.md` | PEP 701 f-string formalization, PEP 758 bracketless `except`, PEP 765 `finally` SyntaxWarning, PEP 798 comprehension unpacking, PEP 810 lazy imports, unary `+` in patterns | 3.12–3.15 |
| 5 | `PYTHON_NEW_STDLIB_MODULES.md` | `annotationlib`, `compression.zstd`, `profiling.tracing`/`.sampling` (Tachyon), `math.integer`, `concurrent.interpreters`, `asyncio` CLI | 3.13–3.15 |
| 6 | `PYTHON_PATHLIB_MODERN_API.md` | `Path.copy()`, `move()`, `copy_into()`, `move_into()`, `Path.info`, `full_match()`, `from_uri()`, `map()` strict, `date.strptime()` | 3.13–3.14 |

---

## Existing Articles to Update (4)

| File | Additions |
|------|-----------|
| `PYTHON_DATA_STRUCTURES_GUIDE.md` | `frozendict` (PEP 814), `sentinel` (PEP 661), comprehension unpacking (PEP 798), `copy.replace()` + `__replace__()` |
| `PYTHON_EXCEPTIONS_GUIDE.md` | PEP 758 bracketless except, PEP 765 finally warning, `PythonFinalizationError` |
| `PYTHON_PERFORMANCE_PROFILING.md` | `profiling.sampling` (Tachyon), `profiling.tracing`, `profile` deprecated 3.15 |
| `PYTHON_ENVIRONMENTS_AND_PACKAGING.md` | `venv` `.gitignore` (3.13), lazy imports (PEP 810), `.start` files (PEP 829) |

---

## Registration

### `docs/articles/INDEX.md`
- Add 6 rows to Best Practices section
- Update: Best Practices 112 → **118**, Total 206 → **212**

### `docs/CONTENT_MAP.md`
- Add 6 rows to 🐍 Python Language Reference section
- Update count: `all 206 articles` → `all 212 articles`

---

## Validation

```powershell
python -X utf8 .github/scripts/validate-knowledge-references.py
(Get-ChildItem docs/articles/PYTHON_MODERN_TYPING_GUIDE.md, docs/articles/PYTHON_TSTRINGS_GUIDE.md, docs/articles/PYTHON_FREE_THREADING_GUIDE.md, docs/articles/PYTHON_NEW_SYNTAX_GUIDE.md, docs/articles/PYTHON_NEW_STDLIB_MODULES.md, docs/articles/PYTHON_PATHLIB_MODERN_API.md).Count  # Expect 6
```
