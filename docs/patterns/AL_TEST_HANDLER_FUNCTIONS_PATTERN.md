# AL Test Handler Functions Pattern

## Problem

AL procedures that show UI dialogs (Confirm, Message, StrMenu, PageHandler, etc.) will
**hang or fail** in automated tests unless a matching handler is declared.

## Pattern

```al
[Test]
[HandlerFunctions('ConfirmYesHandler,MessageHandler')]
procedure MyTestProcedure()
begin
    // Code that triggers Confirm() and Message()
end;

[ConfirmHandler]
procedure ConfirmYesHandler(Question: Text[1024]; var Reply: Boolean)
begin
    Reply := true;  // Auto-answer Yes
end;

[MessageHandler]
procedure MessageHandler(Message: Text[1024])
begin
    // Swallow message — or assert on content:
    // Assert.IsSubstring(Message, 'expected text');
end;
```

## Available Handler Types

| Attribute                     | Catches                                | Signature                                                             |
| ----------------------------- | -------------------------------------- | --------------------------------------------------------------------- |
| `[ConfirmHandler]`            | `Confirm()`                            | `(Question: Text[1024]; var Reply: Boolean)`                          |
| `[MessageHandler]`            | `Message()`                            | `(Message: Text[1024])`                                               |
| `[StrMenuHandler]`            | `StrMenu()`                            | `(Options: Text[1024]; var Choice: Integer; Instruction: Text[1024])` |
| `[PageHandler]`               | `Page.Run/RunModal`                    | `(var Page: Page "Page Name")` or `(var Page: TestPage "Page Name")`  |
| `[ModalPageHandler]`          | `Page.RunModal`                        | `(var Page: TestPage "Page Name")`                                    |
| `[ReportHandler]`             | `Report.Run`                           | `(var Report: Report "Report Name")`                                  |
| `[RequestPageHandler]`        | Report request page                    | `(var RequestPage: TestRequestPage)`                                  |
| `[HyperlinkHandler]`          | `Hyperlink()`                          | `(Message: Text[1024])`                                               |
| `[SendNotificationHandler]`   | `Notification.Send`                    | `(var Notification: Notification): Boolean`                           |
| `[RecallNotificationHandler]` | `Notification.Recall`                  | `(var Notification: Notification): Boolean`                           |
| `[FilterPageHandler]`         | Filter page                            | `(var FilterPage: FilterPageBuilder): Boolean`                        |
| `[SessionSettingsHandler]`    | `SessionSettings.RequestSessionUpdate` | `(var Changed: Boolean)`                                              |

## Rules

1. **Every dialog = a handler**. If code path triggers `Confirm()`, the test MUST declare `[ConfirmHandler]`.
1. **Multiple handlers** are comma-separated: `[HandlerFunctions('ConfirmYesHandler,MessageHandler')]`.
1. **Handler must be consumed**. If declared but dialog never fires → test fails.
1. **Handler scope is per-test**. Each `[Test]` procedure declares its own handlers.
1. **One handler per type per test**. Cannot have two `[ConfirmHandler]` procedures for same test.
1. **Handler name in attribute must match procedure name exactly** (case-sensitive).

## Common Patterns

### Auto-Yes Confirm

```al
[ConfirmHandler]
procedure ConfirmYesHandler(Question: Text[1024]; var Reply: Boolean)
begin
    Reply := true;
end;
```

### Auto-No Confirm

```al
[ConfirmHandler]
procedure ConfirmNoHandler(Question: Text[1024]; var Reply: Boolean)
begin
    Reply := false;
end;
```

### Assert on Confirm Question

```al
[ConfirmHandler]
procedure ConfirmWithAssertHandler(Question: Text[1024]; var Reply: Boolean)
var
    Assert: Codeunit Assert;
begin
    Assert.IsSubstring(Question, 'manager override');
    Reply := true;
end;
```

### Swallow Message

```al
[MessageHandler]
procedure MessageHandler(Message: Text[1024])
begin
    // intentionally empty — just consume the dialog
end;
```

## Gotchas

- `asserterror` block: If the error occurs BEFORE the dialog, the handler won't fire
  and the test passes. If error occurs AFTER dialog, handler must be declared.
- `Error()` does NOT need a handler — `asserterror` catches it directly.
- Handlers in helper codeunits: handlers must be in the same test codeunit (or a
  subscriber codeunit with the right binding).
