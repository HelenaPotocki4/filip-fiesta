# AL Manager Authorization Patterns

## Pattern 1: Enabling Flag Gate ("If Required" Procedures)

Every procedure named `XxxIfRequired` or `XxxWhenRequired` MUST read its
controlling flag from setup before performing any authorization or showing dialogs.

```al
// Step 1 — read only the relevant flag (SetLoadFields for performance)
RetailSetup.SetLoadFields("Return Requires Manager Override");
RetailSetup.Get();
if not RetailSetup."Return Requires Manager Override" then
    exit; // Silent exit when feature is off
// Step 2 — proceed with authorization (show dialog, call RequestAuthorization, etc.)
```

**Placement**: After document-type/value checks (avoid Setup reads for every doc),
BEFORE any dialog/auth logic.

**Why it matters**: Without this gate, the auth dialog fires for every document
regardless of configuration — a hard-to-diagnose bug because existing tests pass
if the mock always approves.

______________________________________________________________________

## Pattern 2: Self-Authorization Short-Circuit

Before showing a dialog to collect manager credentials, check if the CURRENT user
is already authorized for the requested action.

```al
// In RequestAuthorization — BEFORE AuthProvider.Authenticate()
FiscOperator.SetLoadFields("User ID", "Allow Return Override", "Allow Transaction Void",
    "Allow Price Override", "Allow Discount Override", "Allow Error Resolution", "Allow Variance Approval");
if FiscOperator.Get(CopyStr(UserId(), 1, MaxStrLen(FiscOperator."User ID"))) then
    if IsAuthorizedForAction(FiscOperator, AuthAction) then begin
        ManagerUserId := CopyStr(UserId(), 1, MaxStrLen(ManagerUserId));
        exit(true); // Self-authorized — dialog never shown
    end;
// Fall through: current user lacks permission → show dialog for different manager
```

**Why it matters**:

- Authorized managers should not have to authenticate themselves twice
- No dialog = safe to call inside or outside write transactions (see Dialog-in-Transaction pattern)
- Audit still works: `ManagerUserId` is set to the current user ID

**Applies to all `RequestAuthorization` callers universally** — no changes needed in callers.

______________________________________________________________________

## Pattern 3: Pre-Set vs Runtime Authorization

Two distinct authorization paths exist:

| Path              | Trigger                                       | Procedure                                                                       |
| ----------------- | --------------------------------------------- | ------------------------------------------------------------------------------- |
| Pre-posting (UI)  | Manager calls "Apply Manager Override" action | `ApplyManagerOverride` → `RequestAuthorization`                                 |
| Runtime (posting) | Posting orchestration                         | `AuthorizeTransactionVoidIfRequired` → checks `RetailHeader."Manager Override"` |

If `RetailHeader."Manager Override" = true` at posting time → already approved, log and exit.
If false AND flag is on → call `RequestAuthorization` (self-auth or dialog).

______________________________________________________________________

## Test Proof: "Dialog Not Shown"

```al
CancelMockAuthorization(); // dialog fires → op fails → test catches regression
LibraryRetail.PostRetailDocument(RetailHeader, true, true);
Assert.AreNotEqual('', PostedNo, 'Must post without dialog.');
```

`ResetManagerAuthContext()` always approves → MASKS unconditional-dialog bugs.
Explicitly call `CancelMockAuthorization()` in tests that verify dialog is bypassed.
