# TM #47: Authorized Users Should Self-Authorize — No Dialog Required

## Problem

`RequestAuthorization` always called `AuthProvider.Authenticate()` → showed
`ManagerOverrideDlg`. Even when the logged-in user was already an authorized
manager (had `Allow Return Override = true`), they had to enter their own
credentials into the dialog to authorize themselves.

## Root Cause

`RequestAuthorization` had no short-circuit for "current user is already
authorized." It always delegated to the auth provider (dialog).

## Solution

Before calling the auth provider, check if `UserId()` maps to an authorized
`Retail Operator` for the requested action. If yes → self-approve silently.

```al
// ✅ Self-auth short-circuit in RequestAuthorization
FiscOperator.SetLoadFields("User ID", "Allow Return Override", "Allow Transaction Void",
    "Allow Price Override", "Allow Discount Override", "Allow Error Resolution", "Allow Variance Approval");
if FiscOperator.Get(CopyStr(UserId(), 1, MaxStrLen(FiscOperator."User ID"))) then
    if IsAuthorizedForAction(FiscOperator, AuthAction) then begin
        ManagerUserId := CopyStr(UserId(), 1, MaxStrLen(ManagerUserId));
        exit(true); // No dialog shown
    end;
// Fall through to dialog only when current user lacks the permission
```

## General Rule

Any "request authorization" flow should first ask: **"Is the current user
already authorized?"** If yes → auto-approve. Only show the dialog when a
*different* (more privileged) user is needed.

## Benefits

- Applies universally: `ApplyManagerOverride`, `AuthorizeTransactionVoidIfRequired`,
  `CheckAndApproveVariance`, error resolution pages
- No dialog = no transaction-boundary issue (dialogs can't run inside Codeunit.Run)
- Audit still works: `ManagerUserId` is set to the current user

## Test Proof Pattern

```al
CreateFiscOperatorWithOverride(CopyStr(UserId, 1, 50), true); // current user = manager
CancelMockAuthorization(); // dialog would cancel → override not applied if shown
ReturnPolicy.ApplyManagerOverride(RetailHeader);
Assert.IsTrue(RetailHeader."Manager Override", 'Should self-authorize.');
Assert.AreEqual(CopyStr(UserId, 1, 50), RetailHeader."Manager Override User ID", 'Should use current user.');
```
