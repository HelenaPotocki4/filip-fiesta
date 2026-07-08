# FEATURE: Python Knowledge Base Expansion

**Status**: IN PROGRESS
**Branch**: feature/python-knowledge-base
**Date**: 2026-05-31

## Objective

Add 11 foundational Python language reference articles to the knowledge base (`docs/articles/`). The existing 168 KB articles include 13 application-specific Python articles (PyQt6, SQLAlchemy, threading patterns) but zero foundational language reference content. An AI agent working on a Python project has no KB material to consult for core language mechanics.

## Gap Confirmed

MCP searches for "Python language features syntax basics", "Python data structures list dict set comprehension", and "Python exceptions error handling classes OOP" returned zero Python foundational results. All results were AL language or template content.

## Source

Official Python 3 Tutorial: https://docs.python.org/3/tutorial/index.html (Chapters 3–12, Appendix, typing module)

## Articles

| # | File | Topic | Category |
|---|------|-------|----------|
| 1 | `PYTHON_LANGUAGE_FUNDAMENTALS.md` | Types, control flow, functions, match/case, PEP 8 | Best Practices |
| 2 | `PYTHON_DATA_STRUCTURES_GUIDE.md` | Lists, tuples, sets, dicts, comprehensions, looping | Best Practices |
| 3 | `PYTHON_MODULES_IMPORTS_GUIDE.md` | Import system, packages, relative imports | Best Practices |
| 4 | `PYTHON_IO_FORMATTING_SERIALIZATION.md` | f-strings, file I/O, JSON, encoding | Best Practices |
| 5 | `PYTHON_EXCEPTIONS_GUIDE.md` | try/except/else/finally, ExceptionGroup, custom exceptions | Patterns |
| 6 | `PYTHON_OOP_GUIDE.md` | Classes, MRO, super(), dunder methods, dataclass | Best Practices |
| 7 | `PYTHON_ITERATORS_AND_GENERATORS.md` | Iterators, generators, yield, generator expressions | Best Practices |
| 8 | `PYTHON_STDLIB_REFERENCE.md` | 12 essential stdlib modules cheatsheet | Best Practices |
| 9 | `PYTHON_ENVIRONMENTS_AND_PACKAGING.md` | venv, pip, requirements.txt | Best Practices |
| 10 | `PYTHON_GOTCHAS_AND_PITFALLS.md` | Float traps, is vs ==, late binding, floor division | Patterns |
| 11 | `PYTHON_TYPE_ANNOTATIONS_GUIDE.md` | Optional, Union, Protocol, TypedDict, dataclass, TypeVar | Best Practices |

## Index Impact

- `docs/articles/INDEX.md`: Best Practices 72→81, Patterns 65→67, Total 168→179
- `docs/CONTENT_MAP.md`: New `🐍 Python Language Reference` section (11 entries); fix stale count 139→179

## Design Decisions

- OOP and generators split into separate articles (avoid shallow coverage of both)
- Gotchas article cross-references existing articles for dict.get (`DICT_GET_SILENT_CLEAR_ON_UPSERT.md`) and mutable defaults (`PRESERVE_EXISTING_STATE_BACK_CALC_PATTERN.md`) rather than duplicating
- Environments article cross-references `BUILD_VENV_HANG_WINDOWS_PATTERN.md` for Windows-specific venv issues
- Stdlib article narrowed to 12 highest-use modules (down from initial plan of 20)
- Type annotations added as dedicated article — highest-use Python reference for this codebase

## Validation

```powershell
# 2 existing + 11 new = 13 total
(Get-ChildItem docs/articles/PYTHON_*.md).Count  # expect 13

# 0 missing references
python -X utf8 .github/scripts/validate-knowledge-references.py
```
