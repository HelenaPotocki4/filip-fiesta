# Bug Fix / Pattern: Unguarded `_get_main_window()` Anti-Pattern

**Category**: Bug Fix / Pattern
**Doc Type**: Knowledge
**Project**: BE-Retail (Python / PyQt6)
**Source**: April 28–29, 2026 code review — CRITICAL-2, CRITICAL-3

______________________________________________________________________

## The Problem

`_get_main_window()` (defined on `BaseScreen` / `BaseDialog`) can return `None` when the widget is not yet attached to a main window, is being destroyed, or is shown in a test environment.

Using the result without a None guard causes an `AttributeError` crash that is hard to reproduce because it only manifests under specific lifecycle conditions.

**Real examples found**:

- `src/gui/screens/discounts_screen.py` — CRITICAL-2
- `src/gui/screens/price_changes_screen.py` — CRITICAL-3

______________________________________________________________________

## The Pattern

### ❌ WRONG — No guard

```python
mw = self._get_main_window()
mw.refresh_sidebar()          # AttributeError if mw is None
mw.status_bar.show_message()  # AttributeError if mw is None
```

### ✅ CORRECT — Guard every call site

```python
mw = self._get_main_window()
if mw is None:
    return  # or log a warning, depending on context
mw.refresh_sidebar()
mw.status_bar.show_message()
```

### ✅ CORRECT — One-liner early return (preferred for actions)

```python
if (mw := self._get_main_window()) is None:
    return
mw.refresh_sidebar()
```

______________________________________________________________________

## Rule

> **Every call to `_get_main_window()` must be followed immediately by a `None` check before the result is used.**

No exceptions. Even if "we know" the window is always present in production, tests and teardown scenarios can produce `None`.

______________________________________________________________________

## Checklist When Writing / Reviewing Screens

- [ ] Search for `_get_main_window()` in the file
- [ ] Every occurrence is followed by `if mw` or `if mw is None: return`
- [ ] No chained access without guard (e.g., `self._get_main_window().method()`)

______________________________________________________________________

## Detection

```powershell
# Find unguarded _get_main_window() usages in screens/dialogs
Select-String -Path "src\gui\**\*.py" -Pattern "_get_main_window\(\)" -Recurse
# Manually verify each result has an if-guard on the next line
```

Each match from this search must be manually confirmed: the following line must be `if mw` or `if mw is None: return`. Any match without a guard is a potential `AttributeError` on `None`.
