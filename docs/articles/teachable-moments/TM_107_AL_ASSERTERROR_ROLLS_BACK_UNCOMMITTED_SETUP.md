# TM #107: `asserterror` Rolls Back ALL Uncommitted Writes, Not Just the Failing Call's Own

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, Testing, asserterror, Commit, Transaction Rollback, Test Isolation, Test Runner
**Date Added**: 2026-07-06

______________________________________________________________________

## What Happened

Two new AL unit tests failed on a manual BC Test Tool run:

```text
Assert.ExpectedError failed. Expected: exceeds the maximum reload amount.
Actual: Gift card GL00000030 does not exist.
-- TestReloadGiftCard_RespectsMinMax

Gift card GL00000033 does not exist.
-- TestRefundToCard_StrictModeRequiresGCTender, inside RefundToCard
```

Both tests followed the same shape:

```al
CardNo := GiftCardMgt.IssueGiftCard(GCType.Code, 100, '', '');

asserterror GiftCardMgt.ReloadGiftCard(CardNo, 10, 'DOC001', '');   // expected: below-minimum error
Assert.ExpectedError('below the minimum reload amount');

asserterror GiftCardMgt.ReloadGiftCard(CardNo, 300, 'DOC002', '');  // expected: above-maximum error
Assert.ExpectedError('exceeds the maximum reload amount');          // <-- FAILED: card gone
```

The first `asserterror` passed — it got the expected "below minimum" error, proving the card
existed and `Get()` succeeded at that point. The second call, on the *same* `CardNo`, moments
later, failed with "does not exist" instead of reaching the max-amount validation.

## Root Cause

In AL, an `Error()` — even one caught by `asserterror` — rolls back **all uncommitted database
changes back to the last explicit `Commit()`**, not just the changes made by the call that
raised the error. `asserterror` only suppresses the error from failing the test; it does nothing
to protect the transaction from the rollback that already happened.

`CardNo := GiftCardMgt.IssueGiftCard(...)` was never committed. When the first `asserterror`
triggered an `Error()` inside `ReloadGiftCard`, the runtime rolled back the transaction to the
last commit point — which, since nothing had been committed yet in this test method, meant the
`IssueGiftCard` insert was rolled back too. The card record was gone by the time the second call
ran.

This is easy to miss because most test methods in this codebase only ever have **one**
`asserterror` per method, or the code after an `asserterror` doesn't depend on state created
before it — so the failure mode never surfaces. It only appears when a test does:

```text
create record → asserterror (expects failure) → reuse that same record for something real
```

Note this is distinct from `Test Runner - Isol. Codeunit`'s per-METHOD rollback (see
`BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md` / TM #88's `IsInitialized` gotcha) — that
rollback happens once, at the end of the whole test method. This rollback happens **per error**,
mid-method, and is a completely separate mechanism.

## Fix

Add an explicit `Commit()` after setup, before the first `asserterror`, whenever later code in
the same test method needs that setup to survive an intentional error:

```al
CardNo := GiftCardMgt.IssueGiftCard(GCType.Code, 100, '', '');
Commit();                                                          // <-- protects the card

asserterror GiftCardMgt.ReloadGiftCard(CardNo, 10, 'DOC001', '');
Assert.ExpectedError('below the minimum reload amount');

asserterror GiftCardMgt.ReloadGiftCard(CardNo, 300, 'DOC002', '');
Assert.ExpectedError('exceeds the maximum reload amount');          // now passes — card survives
```

One `Commit()` before the first `asserterror` is enough to protect everything committed up to
that point, across any number of subsequent `asserterror` calls in the same method — each
rollback only reverts to that commit point, not further back.

## Signals This Bug Is Present

- A test method has more than one `asserterror`, OR one `asserterror` followed by a real
  (non-error-expecting) operation, both touching the same record created earlier in the method.
- The actual error message names a record as missing/nonexistent, while the *expected* error
  was a validation message from later in the procedure body — a strong sign the code never
  reached the intended validation because the record it needed was already gone.
- The same record lookup succeeded moments earlier in the same test run (proving it's not a
  setup bug, but a state-loss-between-statements bug).

## Related

- `BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md` — the separate, once-per-method rollback
  mechanism (`Test Runner - Isol. Codeunit`); don't conflate the two.
- TM #88 — `IsInitialized` staying `true` across the per-method rollback is a related but
  distinct trap in the same isolation codeunit.
- TM #71 — a different test-verification discipline (parse the XUnit XML, don't trust
  streaming output); relevant to the same "verify the actual mechanism, not the summary" theme.

## Source

Session 2026-07-06 — Gift Card Phase 1 implementation
(`FEATURE_GIFT_CARD_PHASE1_LIFECYCLE_SPEC.md`), `GiftCardMgtTestRetBET.Codeunit.al`. Found via a
manual BC Test Tool run against a Docker container (`bcreatillatest`); fixed by adding `Commit()`
to `TestReloadGiftCard_RespectsMinMax` and `TestRefundToCard_StrictModeRequiresGCTender`,
confirmed passing on re-run.
