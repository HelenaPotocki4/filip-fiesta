# AL Notifications & Dialog Guide

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, Notification, Dialog, Message, Error, Confirm, Progress, non-intrusive UI, user communication
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

AL provides several mechanisms for communicating with users: `Notification` (non-intrusive, dismissible), `Dialog` (modal progress/input), and the built-in `Message`, `Error`, and `Confirm` functions.

______________________________________________________________________

## Choosing the Right Mechanism

| When                                     | Use                               |
| ---------------------------------------- | --------------------------------- |
| Inform user without blocking work        | `Notification`                    |
| Critical error that stops execution      | `Error()`                         |
| Informational pop-up (simple)            | `Message()`                       |
| Yes/No decision needed before continuing | `Confirm()` / `ConfirmManagement` |
| Show progress during long operation      | `Dialog.Open`                     |
| Collect simple text/integer input        | `Dialog.Open` with `#1` fields    |

______________________________________________________________________

## `Notification` — Non-Intrusive Alerts

`Notification` displays a bar at the top of the page without blocking the user. The user can dismiss it, or you can add action buttons.

```al
procedure NotifyLowInventory(ItemNo: Code[20]; Qty: Decimal)
var
    Notif: Notification;
    LowStockLbl: Label 'Item %1 has only %2 units remaining.';
begin
    Notif.Id := CreateGuid();    // stable GUID for recall/recall later
    Notif.Message(StrSubstNo(LowStockLbl, ItemNo, Qty));
    Notif.Scope(NotificationScope::LocalScope);

    // Optional: action button
    Notif.AddAction('View Item', Codeunit::"My Notification Handler", 'OpenItemCard');

    Notif.Send();
end;
```

### Notification Scope

| Scope                            | Meaning                                 |
| -------------------------------- | --------------------------------------- |
| `NotificationScope::LocalScope`  | Visible on the current page only        |
| `NotificationScope::GlobalScope` | Visible across all pages in the session |

### Recalling a Notification

```al
var
    Notif: Notification;
begin
    Notif.Id := MyFixedNotifGuid;   // must match the Id used when sending
    Notif.Recall();                 // removes the notification from the UI
end;
```

### Notification Action Handler

The action handler is a `procedure` in a `codeunit` (not `local`):

```al
codeunit 50110 "My Notification Handler"
{
    procedure OpenItemCard(Notif: Notification)
    var
        ItemNo: Code[20];
        ItemCard: Page "Item Card";
        Item: Record Item;
    begin
        ItemNo := Notif.GetData('ItemNo');   // read data stored in notification
        Item.Get(ItemNo);
        ItemCard.SetRecord(Item);
        ItemCard.Run();
    end;
}
```

Storing data on the notification:

```al
Notif.SetData('ItemNo', ItemNo);
Notif.AddAction('View Item', Codeunit::"My Notification Handler", 'OpenItemCard');
Notif.Send();
```

______________________________________________________________________

## `Message()` — Informational Pop-Up

Displays a modal dialog and pauses execution until the user dismisses it.

```al
// With Label (required for localization)
var
    PostedMsg: Label 'Document %1 has been posted.';
begin
    Message(PostedMsg, DocumentNo);
end;
```

**Rules:**

- Always use a `Label` variable — never a string literal.
- Do not use `Message` inside loops or for progress reporting (use `Dialog` instead).
- Not available in background sessions — use `Session.LogMessage` for background logging.

______________________________________________________________________

## `Error()` — Error and Stop

Throws an error, rolls back any open transaction, and displays an error dialog.

```al
var
    InvalidDateErr: Label 'Posting Date %1 is before the allowed period start %2.';
begin
    if PostingDate < AllowedFrom then
        Error(InvalidDateErr, PostingDate, AllowedFrom);
end;
```

### `ErrorInfo` for Actionable Errors (BC 23+)

```al
var
    ErrInfo: ErrorInfo;
    FixItLbl: Label 'Open Posting Setup';
begin
    ErrInfo.Title := 'Posting Date Not Allowed';
    ErrInfo.Message := 'The posting date falls outside the allowed period.';
    ErrInfo.DetailedMessage := 'Adjust the allowed posting dates in General Ledger Setup.';
    ErrInfo.AddAction(FixItLbl, Codeunit::"GL Setup Opener", 'OpenGeneralLedgerSetup');
    Error(ErrInfo);
end;
```

For comprehensive error handling patterns, see [AL Actionable Errors — FixIt & ShowIt Actions](AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md).

______________________________________________________________________

## `Confirm()` — Yes/No Dialog

Pauses execution, displays a yes/no question, and returns a `Boolean`. **Never call bare `Confirm()` directly — use `ConfirmManagement`** to support non-interactive test scenarios.

```al
// ❌ Avoid — blocks test automation
if Confirm('Post document %1?', true, DocumentNo) then
    Post();

// ✅ Use ConfirmManagement
var
    ConfirmMgmt: Codeunit "Confirm Management";
    PostQst: Label 'Post document %1?';
begin
    if ConfirmMgmt.GetResponseOrDefault(StrSubstNo(PostQst, DocumentNo), true) then
        Post();
end;
```

See the `ConfirmManagement` codeunit documentation for the full pattern.

______________________________________________________________________

## `Dialog` — Progress and Input

`Dialog.Open` displays a modal dialog for progress reporting or simple user input.

### Progress Dialog

```al
procedure ProcessAllCustomers()
var
    Dlg: Dialog;
    Customer: Record Customer;
    Counter: Integer;
    Total: Integer;
    ProgressTxt: Label 'Processing customer #1####################\\Done: #2### of #3###';
begin
    Total := Customer.Count();
    Dlg.Open(ProgressTxt);
    Customer.FindSet();
    repeat
        Counter += 1;
        Dlg.Update(1, Customer."No.");   // field #1 = customer no.
        Dlg.Update(2, Counter);          // field #2 = current iteration
        Dlg.Update(3, Total);            // field #3 = total count
        ProcessCustomer(Customer);
    until Customer.Next() = 0;
    Dlg.Close();
end;
```

### Dialog Template Syntax

| Pattern                  | Meaning                               |
| ------------------------ | ------------------------------------- |
| `#1`                     | 1-character wide field (numbered 1–9) |
| `#1##`                   | 3-character field starting at field 1 |
| `#1####################` | 20-character field                    |
| `\\`                     | New line in dialog text               |
| `@1@@@@`                 | Progress bar (percentage 0–100)       |

### Input Dialog

```al
procedure GetUserInput(): Text
var
    Dlg: Dialog;
    InputTxt: Text[50];
    InputLbl: Label 'Enter batch name: #1##################';
begin
    Dlg.Open(InputLbl);
    Dlg.Update(1, InputTxt);   // bind field #1 to InputTxt
    // Note: Dialog.Open does NOT wait for user input — it only displays
    // For actual user input, use a Page with input fields
    Dlg.Close();
    exit(InputTxt);
end;
```

> **Note:** `Dialog.Open` does not block for input — it is a display-only mechanism. For interactive user input, design a `Page` with a `RequestPage` or a `Modal Dialog` page type.

______________________________________________________________________

## Key Rules

| Rule                                     | Detail                                                                             |
| ---------------------------------------- | ---------------------------------------------------------------------------------- |
| `Notification` for non-blocking          | Use instead of `Message` when the user should not be interrupted                   |
| `Label` required                         | All user-facing strings (`Message`, `Error`, `Confirm`) must use `Label` variables |
| `ConfirmManagement` not bare `Confirm()` | Bare `Confirm()` blocks test automation                                            |
| `Dialog.Close()` always                  | Pair every `Dialog.Open()` with `Dialog.Close()` — even on error paths             |
| `Error()` rolls back                     | Any open transaction is rolled back when `Error()` is called                       |
| No `Message` in background sessions      | Background sessions have no UI — use telemetry instead                             |
