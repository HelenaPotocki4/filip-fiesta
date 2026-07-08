# AL AA0005: Dangling Else False Positive

**Doc Type**: AL Language

## Problem

AA0005 fires on `if A then begin if B then stmt; end else stmt2` because the `begin..end` wraps a single statement.
**Removing it changes program logic** — the `else` silently rebinds to the inner `if`.

## Pattern: NEVER Remove begin..end When else Follows

```al
// ✅ CORRECT — begin..end REQUIRED (else belongs to outer if)
if OuterCondition then begin
    if InnerCondition then
        stmt1;
end else
    stmt2;

// ❌ WRONG — AA0005 "fix" breaks logic (else now belongs to InnerCondition)
if OuterCondition then
    if InnerCondition then
        stmt1
else               // ← binds to InnerCondition, NOT OuterCondition!
    stmt2;
```

## What Goes Wrong

| OuterCondition | InnerCondition | Expected | Broken Result |
| -------------- | -------------- | -------- | ------------- |
| true           | true           | stmt1    | stmt1 ✓       |
| true           | false          | nothing  | stmt2 ✗       |
| false          | —              | stmt2    | nothing ✗     |

## Real Example (BE-terna Retail)

`DocumentManagerRetBET.AssignPostingNumber` — `Posting No. Series` was never assigned for Invoice documents because the outer `else` (Invoice branch) stopped executing.

`RetailLineRetBET` — quantity sign validation was skipped for non-credit document types.

## Rule

**Before removing `begin..end` for AA0005**: check if there is an `else` after the closing `end`.\
If yes → **keep the `begin..end`**. Add `#pragma warning disable AA0005` on that line if needed.

```al
// Safe to remove: no else after end
if Condition then begin
    SingleStatement();
end;

// NOT safe to remove: else follows
if Condition then begin  // ← KEEP begin..end
    if Inner then
        stmt;
end else
    otherStmt;
```
