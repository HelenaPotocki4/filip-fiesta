# Best Practice: BaseFormDialog `_show_success` / `_build_success_message` Contract

**Category**: Best Practice
**Doc Type**: Knowledge
**Project**: BE-Retail (Python / PyQt6)
**Source**: April 28–29, 2026 code review — CRITICAL-1, IMPORTANT-5

______________________________________________________________________

## The Problem

Two related bugs were found in dialogs inheriting `BaseFormDialog`:

1. `_show_success()` was called **without** the required `message` argument → `TypeError` at runtime when save succeeds (silent in tests that don't exercise the success path).
1. `_build_success_message()` returned `""` (empty string) → broken/invisible success notification displayed to user.

______________________________________________________________________

## The Contract

### `_show_success(message: str)` — call site rule

- **Always** pass an explicit, non-empty `message` argument.
- The base class signature is `_show_success(self, message: str)` — no default value.

```python
# ✅ CORRECT
self._show_success(self._build_success_message())

# ❌ WRONG — TypeError at runtime
self._show_success()
```

### `_build_success_message() -> str` — override rule

- **Must** return a non-empty, human-readable string describing what was saved.
- Never return `""` or `None`.
- Include the entity name and action (created / updated / deleted).

```python
# ✅ CORRECT
def _build_success_message(self) -> str:
    action = tr("updated") if self._is_edit_mode else tr("created")
    return tr("User {name} {action} successfully.").format(
        name=self._entity.username, action=action
    )

# ❌ WRONG — empty message, silent notification
def _build_success_message(self) -> str:
    return ""
```

______________________________________________________________________

## Checklist for Every Dialog

When implementing or reviewing a `BaseFormDialog` subclass:

- [ ] `_build_success_message()` is overridden and returns a non-empty string
- [ ] All call sites of `_show_success()` pass `self._build_success_message()` (or equivalent)
- [ ] Success path is covered by at least one test

______________________________________________________________________

## Affected Files (as of April 2026)

- `src/gui/dialogs/location_form_dialog.py` — CRITICAL-1, IMPORTANT-6
- `src/gui/dialogs/register_form_dialog.py` — CRITICAL-1, IMPORTANT-6
- `src/gui/dialogs/user_form_dialog.py` — IMPORTANT-5
- `src/gui/dialogs/user_edit_dialog.py` — IMPORTANT-5
