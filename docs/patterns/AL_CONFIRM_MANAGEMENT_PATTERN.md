# AL Confirm Management Pattern

## Rule

**Never use bare `Confirm()` for irreversible actions. Always use `Codeunit "Confirm Management"`.**

```al
// ❌ WRONG — breaks automated AL tests (non-interactive mode shows dialog and hangs)
if not Confirm('Do you want to post %1? This action cannot be undone.', false, Header."No.") then
    exit;

// ✅ CORRECT — returns default (false) in non-interactive/test mode without a dialog
var
    ConfirmManagement: Codeunit "Confirm Management";
begin
    if not ConfirmManagement.GetResponseOrDefault(
        StrSubstNo(ConfirmPostQst, Header."No."), false) then
        exit;
end;
```

## Why

- `Confirm()` in automated AL test runs either errors or blocks on a dialog.
- `ConfirmManagement.GetResponseOrDefault(Question, Default)` returns `Default` silently
  in non-interactive mode — tests pass without test handler boilerplate.
- `false` as default = safe (user must explicitly confirm, not accidentally skip).

## Label Pattern

Always define the question text as a Label:

```al
var
    ConfirmPostQst: Label 'Do you want to post %1? This action cannot be undone.';
    ConfirmManagement: Codeunit "Confirm Management";
```

## When to Use

- Any action that **cannot be undone** (posting, deletion, reset)
- Any action with **side effects outside the current record** (GL entries, inventory)
- Any action the user might trigger accidentally from a button

## When NOT to Use

- Read-only operations (no side effects)
- Actions that can be reversed (e.g., undoing a draft)
- Internal validation — use `Error()` / `ErrorInfo` instead

## Linked TM

- See TM #28 for broader context on AL transaction patterns.
