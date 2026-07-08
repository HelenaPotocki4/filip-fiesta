# FEATURE: Python PyQt6 vs PySide6 Guide — KB Article

**Status**: Implemented
**Priority**: Medium
**Estimated**: ~1h
**Created**: 2026-05-31
**Branch**: `feature/python-qt-guide`

---

## Overview

The KB currently has three PyQt6 project-specific articles (SAVE_PATTERN_STANDARD, QTIMER_SINGLESHOT_REENTRANCY_FIX, UNGUARDED_MAIN_WINDOW_ANTIPATTERN) but no foundational guide covering library selection or core API differences between PyQt6 and PySide6. This spec adds one article filling that gap.

**Source**: https://www.pythonguis.com/faq/pyqt6-vs-pyside6/ (Martin Fitzpatrick)
**Supporting source**: https://www.pythonguis.com/faq/licensing-differences-between-pyqt6-and-pyside6/

---

## Article to Create

| # | Filename | Topic | Category |
|---|----------|-------|----------|
| 1 | `PYTHON_PYQT6_PYSIDE6_GUIDE.md` | Library selection (licensing), signal/slot naming, enum namespaces, UI file loading, CLI tools, QMouseEvent change, PySide6-exclusive features, cross-library compatibility pattern | Best Practices |

**Location**: `docs/articles/PYTHON_PYQT6_PYSIDE6_GUIDE.md` (root, same as other Python KB articles)

---

## Article Sections

1. Overview (both wrap Qt6, 99.9% identical API, when this choice matters)
2. Licensing — primary decision factor (GPL v3 vs LGPL v3)
3. Quick Decision Guide — table by use case
4. API Differences:
   - Signal/Slot naming (`pyqtSignal`/`Signal`, `@pyqtSlot`/`@Slot`)
   - Enum/Flag namespace (PyQt6: fully qualified required; PySide6: both accepted)
   - UI file loading (`uic.loadUi` vs `QUiLoader().load`)
   - CLI tools (`pyuic6` vs `pyside6-uic`, `pyuic6 -x` demo flag)
   - `QMouseEvent.pos()/.x()/.y()` removed in PyQt6 — use `.position()`
5. PySide6-Exclusive Features (`snake_case`, `true_property` via `__feature__`)
6. Writing Cross-Library Compatible Code (conditional import pattern)
7. Complete Difference Summary Table
8. Key Rules

---

## Constraints

- Do NOT duplicate content from existing project-specific PyQt6 articles — those cover specific bugs/patterns in BE-Retail
- Focus on library selection and inter-library differences, not general Qt widget tutorials
- Code examples for every API difference

---

## Registration

### `docs/articles/INDEX.md`
- Add row to **Best Practices** section after last Python article row (line 229)
- Update stats: Best Practices 111 → **112**, Total 205 → **206**
- Row: `| Python: PyQt6 vs PySide6 — Library Selection & API Differences | Python, Qt, PyQt6, PySide6, GUI, Desktop, Licensing, Signals, Slots, Enums, Cross-Platform | 2026-05-31 | [PYTHON_PYQT6_PYSIDE6_GUIDE.md](PYTHON_PYQT6_PYSIDE6_GUIDE.md) |`

### `docs/CONTENT_MAP.md`
- Add row to end of **🐍 Python Language Reference** section (after Python Performance & Profiling row, before `---`)
- Format: double-link style matching existing Python rows
- Update article count: `all 205 articles` → `all 206 articles`

### `docs/specs/pending/INDEX.md`
- Add Medium Priority row

---

## Validation

```powershell
# Expect 1 new Python Qt article
Test-Path docs/articles/PYTHON_PYQT6_PYSIDE6_GUIDE.md

# Expect 0 missing references
python -X utf8 .github/scripts/validate-knowledge-references.py
```
