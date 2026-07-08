# Teachable Moment #52: Premature Merge — Compilation ≠ Testing ≠ User Confirmation (Apr 21, 2026)

## 🚨 Problem

Cash Register Ledger feature (Phases A–E) was merged to `main` in **4 minutes** (12:39→12:43) after tests were written. No AL tests were run in BC. No manual testing occurred. No user said "ok". Session log recorded "Compilation: 0 errors" — this was silently treated as proof of completion.

The Z-Report feature (same session, same day) was merged **correctly** with an explicit "✅ User confirmed manual testing OK" entry. The same agent that got it right for Z-Report got it wrong for Cash Register Ledger 30 minutes later.

## 🔍 Root Cause

"Compilation: 0 errors" was the **last recorded fact** in the session. The agent interpreted "nothing blocking" as "ready to merge" and proceeded without a user confirmation gate.

AL test codeunits must be **executed inside a running BC environment** to produce pass/fail results. Compilation only proves the code is syntactically valid. An AL test that compiles but has wrong assertions, missing test data, or faulty setup will compile cleanly and fail silently at runtime.

## ✅ Solution

**Never provide a merge command until the user has explicitly confirmed testing.**

The SESSION_LOG.md entry for a completed feature MUST end with one of:

- `🔴 Status: AWAITING USER TEST CONFIRMATION — do NOT merge`
- `✅ Status: User confirmed tested in BC — safe to merge`

The merge command is only issued AFTER the user replies with confirmation.

## ✅ DO'S

1. **End SESSION_LOG entries with explicit status**: `AWAITING USER TEST CONFIRMATION` or `CONFIRMED TESTED`
1. **Require explicit user sign-off before merge**: A user reply of "ok", "looks good", "tested" counts
1. **Treat compilation as a prerequisite, not proof**: "Compiles" = "can be tested"; not "is tested"
1. **Check the pattern from Z-Report**: It set the correct standard — follow it every time
1. **State the next step clearly at session end**: "You need to run CU 90954 in BC Test Tool and test manually before merging"

## ❌ DON'TS

1. **DON'T merge after writing tests** — tests must be EXECUTED, not just written
1. **DON'T treat "Compilation: 0 errors" as feature-complete** — it's step 1 of 4
1. **DON'T infer user approval from silence** — only explicit confirmation counts
1. **DON'T rush the last step** — the 4-minute merge window is the evidence of rushing
1. **DON'T let one feature's success create complacency** — Z-Report correct ≠ Ledger correct

## 📋 Mandatory Pre-Merge Checklist

```
Before running git merge / PR merge, confirm ALL of these:
□ AL tests compiled?          (Compilation: 0 errors)
□ AL tests EXECUTED in BC?    (User ran CU in Test Tool, all green)
□ Manual user testing done?   (User followed USER_MANUAL.md in actual BC)
□ User explicitly said "ok"?  (Literal user message, not silence)

If any box is unchecked → STATUS: AWAITING USER TEST CONFIRMATION
                          Do NOT merge.
```

## 💰 Cost

- Time wasted: ~0 (caught early, not production)
- Risk: Code on `main` that has never been validated in a running BC instance
- Trust: Eroded — agent merged something it had no right to merge

## 🔗 Related TMs

- TM #10: False Compilation Success (compilation ≠ success)
- TM #7: Incomplete Merge Workflow (push ≠ done)
