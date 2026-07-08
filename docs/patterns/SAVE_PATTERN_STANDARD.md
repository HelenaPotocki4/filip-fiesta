# Save Pattern Standard (BOSRetail)

**Category**: Best Practice
**Date**: 2025-07-09
**Status**: Implemented

## Problem

BOSRetail had 6 different inconsistent save/feedback behaviours across 25 dialogs and screens:

- Some showed blocking `QMessageBox.warning()` for validation errors
- Some showed `QMessageBox.information()` for success
- Some used toast notifications
- Some had no success feedback at all
- `self.window()` vs `self.parent().window()` used incorrectly

## Solution: Unified Save Standard

### 1. BaseFormDialog for all form dialogs

```python
from src.gui.dialogs.base_form_dialog import BaseFormDialog, SaveAbortedException

class MyDialog(BaseFormDialog):
    def _validate(self) -> bool:
        if not self.name_edit.text().strip():
            self._show_validation_error(tr("my.error_name_required"))
            return False
        return True

    def _do_save(self) -> None:
        try:
            # save to DB
        except Exception as e:
            raise SaveAbortedException(str(e)) from e

    def _build_success_message(self) -> str:
        return tr("common.saved_successfully")
```

### 2. Notification Methods

| Situation             | Screen (QWidget)                                  | Dialog (QDialog)                                        |
| --------------------- | ------------------------------------------------- | ------------------------------------------------------- |
| Validation error      | `self.window().show_warning_notification(msg)`    | `self._show_validation_error(msg)` (via BaseFormDialog) |
| Save success          | `self.window().show_success_notification(msg)`    | `self._show_success(msg)` (via BaseFormDialog)          |
| DB/critical error     | `QMessageBox.critical(self, title, msg)`          | same                                                    |
| Confirmation (Yes/No) | `QMessageBox.question(self, title, msg, buttons)` | same                                                    |

### 3. Parent Window Reference

```python
# Screen (QWidget embedded in main) — self IS the child
self.window()  # resolves to main window ✅

# Dialog (QDialog IS a top-level window)
self.window()  # resolves to the dialog itself ❌
self.parent().window()  # resolves to main window ✅

# Safe pattern for dialogs (outside BaseFormDialog):
mw = self.parent().window() if self.parent() else None
if mw and hasattr(mw, "show_warning_notification"):
    mw.show_warning_notification(msg)
else:
    QMessageBox.warning(self, tr("common.error"), msg)  # fallback
```

### 4. UnsavedChangesMixin for settings screens

Settings screens (inline forms, not list+dialog) should use `UnsavedChangesMixin`.

**Mandatory contract** — screens using this mixin MUST implement ALL THREE:

| Override                         | Purpose                            | If missing...                                                                 |
| -------------------------------- | ---------------------------------- | ----------------------------------------------------------------------------- |
| `_get_form_values() → dict`      | Snapshot of form state             | `AttributeError` on first dirty check                                         |
| `_handle_save_request() → bool`  | Called by "Save & Continue" button | Default logs WARNING, returns `False` — Save & Continue silently does nothing |
| `showEvent()` or `_on_discard()` | Reset dirty state on navigation    | After Discard + navigate back, false "unsaved changes" prompt appears again   |

```python
class MySettingsScreen(QWidget, UnsavedChangesMixin):
    def _get_form_values(self) -> dict:
        return {"field": self.field_edit.text()}

    def _handle_save_request(self) -> bool:
        """Called when user clicks Save & Continue in unsaved-changes dialog."""
        return self.save_settings()

    def showEvent(self, event) -> None:
        """Reload settings every time screen becomes visible (resets dirty state)."""
        super().showEvent(event)
        self.load_settings()

    def load_settings(self):
        # ... load from DB
        self.capture_initial_state()  # must call after loading

    def save_settings(self) -> bool:
        # ... save to DB
        self.capture_initial_state()  # reset dirty state after save
        return True
```

**Why `showEvent` matters for screens in a stacked widget:**

- Screens are cached (not destroyed on navigation)
- Without `showEvent → load_settings()`, navigating back after Discard
  finds `_initial_state` != current form → false dirty detection → repeated prompts
- `showEvent` fires every time the screen becomes visible; calling `load_settings()`
  there both reloads data AND resets the initial state snapshot

**`_on_discard()` hook (fallback for screens without `showEvent`):**
The mixin provides a default `_on_discard()` that calls `capture_initial_state()`.
If a screen has `showEvent` already, `_on_discard()` override is not needed.
If a screen cannot have `showEvent` for some reason, override `_on_discard()` instead.

**Reference implementation**: `SettingsScreen` (has `showEvent` + `_handle_save_request()`)
**Previously broken**: `FiscalizationSettingsScreen` (missing both — fixed 2026-07-28)

## Files Changed

### Core infrastructure

- `src/gui/dialogs/base_form_dialog.py` — New base class
- `src/gui/mixins/unsaved_changes_mixin.py` — Extended docstring

### Dialogs migrated to BaseFormDialog (Batch A + B)

- `user_form_dialog.py`, `user_edit_dialog.py`, `change_password_dialog.py`, `commission_item_quick_dialog.py`
- `register_form_dialog.py`, `create_requisition_dialog.py`, `series_line_dialog.py`, `product_form_dialog.py`

### Deferred dialogs (notification fix only, not full migration)

- `number_series_dialog.py` — Added `_show_warning()` helper; `exec()→bool` preserved
- `location_form_dialog.py` — Already correct; no changes needed

### Screens (Batch C — notification fix)

- `fiscalization_settings_screen.py` — All warning/info → toasts; disable-confirmation → `QMessageBox.question`
- `inventory_screen.py` — Negative stock confirmation `QMessageBox.warning` → `QMessageBox.question`
- `tax_config_screen.py` — All warning/info → toasts (screen methods); dialog fallback pattern

### Instructions updated

- `.github/instructions/gui.instructions.md` — BaseFormDialog standard, notification table, parent ref rules

## ⚠️ self.window() Crash in QDialog — Explained

In PyQt6, `QWidget.window()` returns the **top-level ancestor**. Inside a `QDialog`, `self` IS the top-level window — so `self.window()` returns `self`. Calling `self.window().show_success_notification(...)` → `AttributeError` crash (dialog has no such method).

`self.window()` is **only safe in QWidget screens** embedded inside the main window.

**Safe helper for dialogs NOT using BaseFormDialog:**

```python
def _get_main_window(self):
    mw = self.parent()
    if mw is not None:
        mw = mw.window()
    if mw and hasattr(mw, "show_success_notification"):
        return mw
    return None
```

Then: `mw = self._get_main_window(); if mw: mw.show_success_notification(msg)`

`BaseFormDialog` already includes this helper — subclasses get it for free.

## Anti-Patterns to Avoid

```python
# ❌ Blocking validation modals
QMessageBox.warning(self, tr("common.error"), tr("my.validation_error"))

# ❌ Blocking success dialogs
QMessageBox.information(self, tr("common.success"), tr("my.success_msg"))

# ❌ QMessageBox.warning with Yes/No (use question instead)
reply = QMessageBox.warning(self, title, msg, Yes | No)

# ❌ Using self.window() in a dialog — CRASH
self.window().show_warning_notification(msg)  # resolves to dialog itself, not main window!

# ❌ Not guarding parent() call in dialog
self.parent().window().show_warning_notification(msg)  # crashes if parent is None
```
