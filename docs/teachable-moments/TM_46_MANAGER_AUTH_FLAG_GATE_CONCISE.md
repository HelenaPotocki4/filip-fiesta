# TM #46: Authorization Procedure Must Check Its Enabling Flag

## Problem

`AuthorizeTransactionVoidIfRequired` showed the manager auth dialog for every
Credit Memo/Return Order that had `Original Posted Invoice No.` set — regardless
of whether `Return Requires Manager Override` was turned on in Retail Setup.

## Root Cause

The procedure never read `RetailSetup."Return Requires Manager Override"`.
It hard-coded the assumption that void authorization is always required.

## Solution

Every "do X if required" procedure MUST read its enabling flag and exit early
when the feature is off.

```al
// ✅ Correct pattern
RetailSetup.SetLoadFields("Return Requires Manager Override");
RetailSetup.Get();
if not RetailSetup."Return Requires Manager Override" then
    exit;
```

Place the gate AFTER the document-type checks (avoid reading Setup for every
invoice) but BEFORE any authorization or dialog logic.

## General Rule

**"If required" = read the flag. No flag check = unconditional behavior = bug.**

Applied to: `AuthorizeTransactionVoidIfRequired`, `CheckAndApproveVariance`,
any procedure whose name contains "IfRequired" or "WhenRequired".

## Test Proof Pattern

Use `CancelMockAuthorization()` before posting. If the flag gate is missing,
the mock cancel causes posting to fail → test catches the regression:

```al
ConfigureReturnPolicy(30, true, true, false); // flag = false
CancelMockAuthorization();                    // would fail if dialog fires
PostedCrMemoNo := LibraryRetail.PostRetailDocument(RetailHeader, true, true);
Assert.AreNotEqual('', PostedCrMemoNo, 'Must post without dialog.');
```

## Impact

Bug existed silently — tests passed because `ResetManagerAuthContext()` always
configured the mock to approve. Cancel mock exposes the regression.
