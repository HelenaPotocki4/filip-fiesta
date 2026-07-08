# Teachable Moment #53: CodeCop AA0137 Auto-Fix Deleted a Live Function Call (Apr 27, 2026)

## 🚨 Problem

Phase 2 CodeCop cleanup (AA0137 — "variable assigned but never used") removed the entire statement:

```al
GLEntryNo := PostInvoicePostBufferLine(Context, RetailHeader, TempInvoicePostBuffer);
```

inside the `PostInvoicePostBuffer` loop in `StandardPostingRetBET`. The loop still ran but **never posted anything**. Result: 5 test failures (no VAT entry, Amount=0, Open=false, wrong sign). The bug was only discovered after 5 more CodeCop phases were stacked on top.

## 🔍 Root Cause

The agent treated all AA0137 cases identically: "variable unused → delete the assignment statement." This is correct for dead expressions (`SomeVar := x + y;`) but **wrong for function calls with side effects**. The function `PostInvoicePostBufferLine` creates GL and VAT entries — its return value was unused, but the call itself was essential.

Compounded by: **no test run between phases**. If tests had been run after Phase 2, 38 failures would have appeared before Phases 3–6 were started.

## ✅ Solution

For AA0137 on a function-call assignment, the fix is **not** to delete the line — it is to drop the capture variable and keep the call:

```al
// ❌ WRONG auto-fix (what Phase 2 did)
- GLEntryNo := PostInvoicePostBufferLine(Context, RetailHeader, Buffer);

// ✅ CORRECT fix — keep the call, drop the unused capture
  PostInvoicePostBufferLine(Context, RetailHeader, Buffer);
```

AL allows discarding return values. No warning is raised.

## ✅ DO'S

1. **Distinguish dead expressions from side-effectful calls**: `X := Proc()` where X is unused → keep `Proc()`, remove variable
1. **Run all tests after every CodeCop phase** before starting the next phase
1. **Review any removal of a procedure-call line as a behavioral change** — it requires human judgment, not automation
1. **Treat AA0137 on function calls as a rename/restructure**, not a delete

## ❌ DON'TS

1. **DON'T auto-delete entire lines where the RHS is a function call** — side effects may be the whole point
1. **DON'T stack multiple CodeCop phases without test runs between them** — failures compound silently
1. **DON'T treat "0 warnings after cleanup" as proof of correctness** — behavioral deletions produce no warnings
1. **DON'T assume unused return value = unused call**

## 📋 AA0137 Decision Rule

```
Is the RHS a function/procedure call?
  YES → Keep the call, just remove the variable and capture:
          Before: SomeVar := MyProc(args);
          After:  MyProc(args);
  NO  → Safe to delete the entire statement:
          Before: SomeVar := x + y;
          After:  (deleted)
```

## 💰 Cost

- 38 unit tests broken across 6 codeunits
- Survived undetected through 5 additional CodeCop phases
- Root cause analysis + fix: ~2 hours

## 🔗 Related TMs

- TM #10: False Compilation Success (0 errors ≠ correct behavior)
- TM #52: Premature Merge (compilation ≠ tested)
