# FEATURE: Python Advanced Knowledge Base — Tier 2

**Status**: Implemented  
**Priority**: Medium  
**Estimated**: ~4h  
**Created**: 2026-05-31  
**Branch**: `feature/python-advanced-knowledge-base`

---

## Overview

Tier 1 (PR #226) added 11 foundational Python articles covering language basics, data structures, OOP, typing, stdlib, and packaging. This spec adds 6 advanced-topic articles that complete the Python language reference section of the knowledge base.

---

## Articles to Create

| # | Filename | Topic | Category |
|---|----------|-------|----------|
| 1 | `PYTHON_ASYNC_CONCURRENCY_GUIDE.md` | asyncio event loop, async/await, Tasks, aiofiles, concurrent.futures; threading/multiprocessing comparison only | Best Practices |
| 2 | `PYTHON_DECORATORS_METAPROGRAMMING.md` | Function/class decorators, @property, descriptors, functools.wraps, metaclasses, __init_subclass__ | Best Practices |
| 3 | `PYTHON_PYTEST_GUIDE.md` | Fixtures, parametrize, markers, conftest.py, monkeypatch, test discovery, plugins | Best Practices |
| 4 | `PYTHON_CONTEXT_MANAGERS_GUIDE.md` | __enter__/__exit__, @contextmanager, async context managers (__aenter__/__aexit__), contextlib | Best Practices |
| 5 | `PYTHON_FUNCTIONAL_PROGRAMMING.md` | map/filter/reduce, functools (lru_cache, partial, cache, reduce), operator module, itertools (starmap, pairwise only) | Best Practices |
| 6 | `PYTHON_PERFORMANCE_PROFILING.md` | cProfile, timeit, line_profiler, memory_profiler, optimization idioms, __slots__ | Patterns |

---

## Cross-Reference Constraints

1. **Article 5 itertools boundary** — Only `starmap` and `pairwise` are safe to include; all other itertools are already in `PYTHON_ITERATORS_AND_GENERATORS.md`.
2. **Article 4 owns async CM protocol** — `__aenter__`/`__aexit__` is defined in Article 4. Article 1 cross-references it.
3. **Article 1 threading boundary** — Threading and multiprocessing are comparison-only; full API is in `PYTHON_STDLIB_REFERENCE.md`.
4. **Article 2 OOP boundary** — `@property` and descriptors confirmed absent from `PYTHON_OOP_GUIDE.md`, so safe to include.

---

## Registration

- Add 6 rows to `docs/articles/INDEX.md` Python section (after row 222)
- Update INDEX.md stats: Best Practices 83→88, Patterns 65→66, Total 179→185
- Add 6 rows to `docs/CONTENT_MAP.md` `🐍 Python Language Reference` section
- Update CONTENT_MAP.md `Last Updated` date

---

## Validation

```powershell
(Get-ChildItem docs/articles/PYTHON_*.md).Count   # expect 19
python -X utf8 .github/scripts/validate-knowledge-references.py
python -X utf8 .github/scripts/validate-template-config.py
```
