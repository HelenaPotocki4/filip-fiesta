# Workaround: Qt Re-entrancy Fix via `QTimer.singleShot(0, fn)`

**Category**: Workaround
**Doc Type**: Knowledge
**Project**: BE-Retail (Python / PyQt6)
**Source**: April 29, 2026 session finding

______________________________________________________________________

## The Problem

Qt signal handlers (e.g., `stateChanged`, `currentIndexChanged`, `toggled`) are called **synchronously** while the Qt event loop is processing the triggering event. If the handler modifies widget state (sets values, enables/disables widgets, calls `setChecked`, etc.), it can trigger *another* signal before the first handler returns.

This re-entrant signal emission causes:

- Infinite loops
- `RuntimeError: wrapped C++ object has been deleted`
- Unexpected widget state (values toggled twice, reverting to original)
- Crashes that are hard to reproduce because they depend on signal ordering

______________________________________________________________________

## The Fix

Defer the handler body with `QTimer.singleShot(0, fn)`. This schedules `fn` to run after the current event loop iteration completes, breaking the re-entrant call chain.

### ❌ WRONG — Direct handler (can re-enter)

```python
def _on_checkbox_changed(self, state: int) -> None:
    # This may trigger another stateChanged before returning
    self.some_related_checkbox.setChecked(state == Qt.CheckState.Checked)
    self._update_dependent_widgets()
```

### ✅ CORRECT — Deferred handler

```python
def _on_checkbox_changed(self, state: int) -> None:
    QTimer.singleShot(0, lambda: self._apply_checkbox_change(state))

def _apply_checkbox_change(self, state: int) -> None:
    self.some_related_checkbox.setChecked(state == Qt.CheckState.Checked)
    self._update_dependent_widgets()
```

### Import

```python
from PyQt6.QtCore import QTimer
```

______________________________________________________________________

## When to Apply This Pattern

Apply `QTimer.singleShot(0, ...)` when:

- A signal handler modifies another widget that emits the **same** signal type
- A signal handler calls a method that blocks or recurses into the event loop
- You observe double-firing, widget state reverting, or re-entrancy crashes

Do **not** apply it blindly — unnecessary deferral hides logic bugs. Only use when re-entrancy is confirmed or suspected.

______________________________________________________________________

## Signals Commonly Affected in BE-Retail

- `QCheckBox.stateChanged`
- `QComboBox.currentIndexChanged`
- `QAbstractButton.toggled`
- `QLineEdit.textChanged` (when handler sets text programmatically)
