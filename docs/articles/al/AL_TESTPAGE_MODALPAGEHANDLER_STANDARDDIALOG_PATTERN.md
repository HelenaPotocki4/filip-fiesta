# AL Pattern: Testing a `StandardDialog` Modal Page with `TestPage` + `[ModalPageHandler]`

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL Language, Business Central, Testing, TestPage, ModalPageHandler, StandardDialog, UI Testing
**Date Added**: 2026-07-06

______________________________________________________________________

## Problem

Some AL behavior only exists in the wiring between a page action and a modal dialog — e.g. a
`VoidCard` action that opens a `StandardDialog` page to capture a reason, then passes that
reason into a codeunit procedure. Testing the codeunit procedure directly (`VoidGiftCard(No, Reason)`) proves the procedure works, but proves nothing about whether the *dialog* actually
captures and forwards the reason — that's a distinct, UI-level bug surface (e.g. a hardcoded
blank string was passed for months before anyone added a dialog).

## Pattern

Drive the actual page action via `TestPage`, and supply the modal dialog's input via a
`[ModalPageHandler]` — a separate procedure, registered on the `[Test]` via
`[HandlerFunctions(...)]`, that runs when the modal page opens and closes it programmatically.

```al
[Test]
[HandlerFunctions('VoidGiftCardDlgHandler')]
procedure TestVoidGiftCard_ReasonCaptured()
var
    GiftCardMgt: Codeunit "Ret. Gift Card Mgt-RetBET";
    GCType: Record "Retail GC Type-RetBET";
    GiftCard: Record "Retail Gift Card-RetBET";
    GiftCardCardPage: TestPage "Retail Gift Card Card-RetBET";
    CardNo: Code[20];
begin
    // [GIVEN] An active gift card
    Initialize();
    CreateGCType(GCType, 100, false, 0, 0, 12);
    CardNo := GiftCardMgt.IssueGiftCard(GCType.Code, 100, '', '');
    GiftCard.Get(CardNo);

    // [WHEN] VoidCard is invoked from the card page and a reason is entered in the dialog
    GiftCardCardPage.OpenEdit();
    GiftCardCardPage.GoToRecord(GiftCard);
    GiftCardCardPage.VoidCard.Invoke();
    GiftCardCardPage.Close();

    // [THEN] The card is Voided and the dialog's reason was captured, not blank
    GiftCard.Get(CardNo);
    Assert.AreEqual(GiftCard.Status::Voided, GiftCard.Status, 'Card should be Voided.');
    Assert.AreEqual(VoidReasonEnteredTxt, GiftCard."Void Reason", 'Void Reason should match what was entered in the dialog.');
end;

[ModalPageHandler]
procedure VoidGiftCardDlgHandler(var VoidDlg: TestPage "Ret. GC Void Dlg-RetBET")
begin
    VoidDlg.Reason.SetValue(VoidReasonEnteredTxt);
    VoidDlg.OK().Invoke();
end;
```

Key mechanics:

- **`TestPage "<SourcePage>"`** wraps the actual page object — `.GoToRecord()` positions it on a
  specific record, and `.<ActionName>.Invoke()` fires the page action exactly as a user clicking
  it would, including opening any modal dialog the action's `OnAction` trigger calls
  `RunModal()` on.
- **`[ModalPageHandler]`** procedures are AL's way of supplying "what a human would type/click"
  into a modal page that pops up mid-test. The handler receives a `TestPage` wrapping the modal
  page itself, sets field values with `.<Field>.SetValue(...)`, and closes it via
  `.OK().Invoke()` or `.Cancel().Invoke()` — **`StandardDialog` pages expose `OK()`/`Cancel()`
  even though the page's own AL definition never declares an `actions` section**; the platform
  generates them.
- **`[HandlerFunctions('HandlerName')]`** on the `[Test]` procedure registers which handler(s)
  the test run will use when a modal page opens. Without this, a modal page opening during a
  test throws instead of pausing for handler input.

## When to Use

Any time a page action's `OnAction` trigger does more than call a codeunit procedure directly —
specifically, when it opens a dialog and the dialog's captured input is part of what needs
verifying. If the codeunit procedure already has direct unit test coverage, this pattern is only
needed to prove the *wiring*, not to re-test the procedure's own logic.

## Related

- `AL_TEST_PATTERNS_FROM_MICROSOFT.md` — general AL test-writing conventions this project
  follows.
- TM #107 — a different but adjacent AL-testing gotcha (`asserterror` and transaction rollback)
  found in the same session as this pattern's first use.

## Source

Session 2026-07-06 — first use of this pattern in `Be-Terna Retail.Test`
(`GiftCardMgtTestRetBET.Codeunit.al`, `TestVoidGiftCard_ReasonCaptured`). No prior
`TestPage`/`ModalPageHandler` usage existed anywhere in this test app (confirmed via grep before
writing it) — captured here so the next dialog-wiring test in this codebase has a template to
follow instead of starting from scratch.
