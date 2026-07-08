# Pattern: Abstract Method Contract in Mixin Chains

**Doc Type**: Knowledge

## Category

Best Practice / Bug Fix Pattern

## Problem

A base class uses a mixin that calls an abstract method (`_get_form_values()`).
Subclasses that don't implement the method cause the mixin to silently fail —
the error is caught and logged, but functionality is broken.

**Specific manifestation in BOSRetail:**
`BaseFormDialog` inherits `UnsavedChangesMixin`.
`UnsavedChangesMixin.capture_initial_state()` calls `self._get_form_values()`.
If the subclass omits `_get_form_values()`, `NotImplementedError` is caught → `_initial_state = {}`.
Result: unsaved-changes tracking is permanently broken for that dialog.

## Symptoms to Watch For

- Errors in log: `"Failed to capture initial state: Subclass must implement _get_form_values()"`
- Errors in log: `"Failed to mark as saved: Subclass must implement _get_form_values()"`
- Unsaved-changes prompt appears even after save (dirty flag never resets)
- No crash — dialog works normally except for unsaved-changes feature

## Solution

Every `BaseFormDialog` subclass MUST implement:

```python
def _get_form_values(self) -> dict:
    """Return current form field values for unsaved-changes tracking."""
    return {
        "field_name": self.widget.text().strip(),
        # ... all form fields
    }
```

### Widget → Value Quick Reference

| Widget type                   | Read value with                  |
| ----------------------------- | -------------------------------- |
| `QLineEdit`                   | `.text().strip()`                |
| `QTextEdit`                   | `.toPlainText().strip()`         |
| `QCheckBox`                   | `.isChecked()`                   |
| `QComboBox`                   | `.currentData()`                 |
| `QSpinBox` / `QDoubleSpinBox` | `.value()`                       |
| `QDateEdit`                   | `.date().toString("yyyy-MM-dd")` |
| `QRadioButton`                | `.isChecked()`                   |

### Placement Convention

Insert `_get_form_values()` immediately **before `_validate()`** in the dialog class.

## General Pattern: Silent Abstract Method Contract

When designing mixin/base-class "contract" methods that subclasses must implement:

**Option A — raise in base class (strict):**

```python
def _get_form_values(self) -> dict:
    raise NotImplementedError("Subclass must implement _get_form_values()")
```

- Pros: Crash fast, obvious failure
- Cons: If caller catches all exceptions (as in mixins), becomes a silent fail

**Option B — return empty in base class (lenient fallback):**

```python
def _get_form_values(self) -> dict:
    return {}  # Default: no fields tracked
```

- Pros: Never crashes; good for optional contracts
- Cons: Silently degrades — must compensate with logging

**Option C — abstract method (ABC):**

```python
from abc import abstractmethod
@abstractmethod
def _get_form_values(self) -> dict: ...
```

- Pros: Static analysis catches violations; cannot instantiate without implementing
- Cons: Requires ABC in class hierarchy

**BOSRetail uses Option A** — but the mixin catches and logs the error. Consider switching to Option C (ABC) in future refactors for compile-time safety.

## Detection Script

```bash
# Find all subclasses of BaseFormDialog
grep -rn "BaseFormDialog" src/gui/ --include="*.py" | grep "class "
# For each, check if _get_form_values is present
grep -rn "_get_form_values" src/gui/ --include="*.py"
```

## Related Files

- `src/gui/dialogs/base_form_dialog.py` — Base class
- `src/gui/mixins/unsaved_changes_mixin.py` — Mixin with capture_initial_state()
- `src/gui/dialogs/number_series_dialog.py` — Fixed (commit 510560a)
- `src/gui/dialogs/location_form_dialog.py` — Fixed (commit 510560a)
- `src/gui/dialogs/register_form_dialog.py` — Fixed (commit 510560a)
- `src/gui/screens/customer_groups_screen.py` — Fixed (commit 510560a)

## Also Related: Top-Level vs Embedded Windows and Notifications

`NumberSeriesListScreen` is opened as a **separate top-level window** (no parent):

```python
# bos_main_window.py
NumberSeriesListScreen(self.user)  # No parent=self !
```

Because `_get_main_window()` walks `self.parent().window()` but finds no `BOSMainWindow`,
it falls back to `QMessageBox.warning(self, ...)` — **blocking popup, not toast notification**.

This is **intentionally correct**: a non-blocking notification on the hidden main window
would be invisible to the user in a separate top-level window.

**Rule**: If a dialog/screen is opened without a parent, it will always use `QMessageBox`
for feedback, not the toast notification system.
