# AL Language: CommitBehavior on Interfaces — Use Orchestrator Wrapper

**Applies To**: AL Language, Microsoft Dynamics 365 Business Central\
**Created**: 2026-02-19\
**Status**: ✅ Verified with BC 27+

______________________________________________________________________

## 🎯 Problem

You need to suppress `Commit()` calls across an entire posting chain that calls through interfaces. The chain includes:

- Your own implementations
- Partner/extension implementations you cannot control
- Event subscribers attached to events fired during the chain

**Goal**: Guarantee no `Commit()` runs inside the chain, regardless of what partner code does.

______________________________________________________________________

## 🔴 CRITICAL: `[CommitBehavior]` Cannot Be Placed on Interface Definitions

```al
// ❌ COMPILE ERROR — Cannot place CommitBehavior on an interface declaration
interface "IMyInterface-RetBET"
{
    [CommitBehavior(CommitBehavior::Ignore)]  // AL1234: Not allowed here
    procedure DoWork(var Context: Codeunit "MyContext"): Boolean;
}
```

**AL Limitation**: `[CommitBehavior]` is only valid on procedure/method implementations, not on interface definitions or declarations.

______________________________________________________________________

## ✅ Solution: Wrap Interface Calls in a Single Orchestrator Procedure

Place `[CommitBehavior(CommitBehavior::Ignore)]` on ONE wrapper procedure in the orchestrator that calls all interface methods. The attribute propagates to everything called from within that scope — including partner implementations and their event subscribers.

```al
codeunit 90300 "My Posting Orchestrator"
{
    var
        Validator: Interface "IValidator";
        Poster:    Interface "IPoster";
        Finalizer: Interface "IFinalizer";

    /// <summary>
    /// All interface calls happen inside this wrapper.
    /// CommitBehavior::Ignore suppresses Commit() across the entire chain —
    /// our code, partner implementations, and event subscribers — regardless
    /// of how partners write their code.
    /// </summary>
    [CommitBehavior(CommitBehavior::Ignore)]
    local procedure ExecutePostingChain(var Context: Codeunit "PostingContext"): Boolean
    begin
        if not Validator.Validate(Context) then exit(false);
        if not Poster.Post(Context) then exit(false);
        if not Finalizer.Finalize(Context) then exit(false);
        exit(true);
    end;

    /// <summary>
    /// Transaction control (Commit / ThrowError) happens OUTSIDE the chain.
    /// Never inside any interface.
    /// </summary>
    local procedure ExecutePostingWorkflow(var Context: Codeunit "PostingContext"): Boolean
    begin
        Context.SetSuccess(ExecutePostingChain(Context));

        if not Context.GetSuccess() then
            exit(false);

        // Transaction control — outside all interfaces
        if Context.GetPreviewMode() then
            GenJnlPostPreview.ThrowError()       // BC rolls back entire transaction
        else if not Context.GetSuppressCommit() then
            Commit();                             // BC persists entire transaction

        exit(true);
    end;
}
```

______________________________________________________________________

## Why This Works

`[CommitBehavior(CommitBehavior::Ignore)]` on a procedure causes BC to suppress any explicit `Commit()` call for **the entire call stack rooted at that procedure**. This includes:

| Code                                          | Covered?                    |
| --------------------------------------------- | --------------------------- |
| Your interface implementations                | ✅ Yes                      |
| Partner interface implementations             | ✅ Yes                      |
| Event subscribers fired from within the chain | ✅ Yes                      |
| `Codeunit.Run()` called inside the chain      | ⚠️ Partial — see note below |

> **Note on `Codeunit.Run()`**: `Codeunit.Run()` always implicitly commits on success by design. `CommitBehavior::Ignore` suppresses only **explicit** `Commit()` calls, not the implicit commit from `Codeunit.Run()`. If your chain uses `Codeunit.Run()`, you must redesign to call the codeunit's procedure directly, or use a different approach.

______________________________________________________________________

## Architectural Rules (Transaction-Blind Interfaces)

**Interfaces in this pattern must be "transaction-blind":**

```
❌ NEVER inside an interface:
   - Commit()
   - GenJnlPostPreview.ThrowError()
   - Read SuppressCommit or PreviewMode to make commit/rollback decisions

✅ ALLOWED inside an interface (data decisions only):
   - Read PreviewMode to SKIP destructive operations (e.g., skip DeleteSourceDocument in preview)
   - Read SuppressCommit for informational/logging purposes
```

**Why the distinction matters**:

- `Commit()` / `ThrowError()` = **transaction decisions** → orchestrator only
- Skipping `DeleteSourceDocument` in preview = **data decision** → interface is allowed to read `PreviewMode` for this

______________________________________________________________________

## Defense-in-Depth: Also Declare on Events

For events that are fired from WITHIN the chain, add `[CommitBehavior::Ignore]` to the event declaration as defense-in-depth. This protects partners who might fire the event directly outside the normal posting chain:

```al
// Defense-in-depth: attribute on both the chain wrapper AND critical event declarations
[CommitBehavior(CommitBehavior::Ignore)]
[IntegrationEvent(false, false)]
local procedure OnBeforeCreatePostedHeader(var Context: Codeunit "PostingContext")
begin
end;

// Events fired AFTER the chain (outside the wrapper) — no restriction needed
[IntegrationEvent(false, false)]
local procedure OnAfterPosting(var Context: Codeunit "PostingContext")
begin
end;
```

______________________________________________________________________

## Parent/Child Scope Rules

More restrictive parent scope **cannot** be overridden by a less restrictive child:

```al
// ❌ COMPILE ERROR — child cannot be less restrictive than parent
[CommitBehavior(CommitBehavior::Error)]  // parent says "error on commit"
local procedure Wrapper()
begin
    InnerProc();
end;

[CommitBehavior(CommitBehavior::Ignore)]  // ← compile error: child cannot be more permissive
local procedure InnerProc()
begin
    Commit();
end;
```

Valid combinations:

- Parent `Ignore` → child `Ignore` ✅
- Parent `Ignore` → child has no attribute ✅ (inherits)
- Parent `Error` → child `Error` ✅
- Parent `Error` → child `Ignore` ❌ (compile error)

______________________________________________________________________

## Common Mistakes

### ❌ Adding attribute to each implementation individually

```al
// ❌ WRONG — requires partners to do the same in their code (you cannot control that)
codeunit 90126 "Std Ret Finalizer" implements "IRetailFinalizer"
{
    [CommitBehavior(CommitBehavior::Ignore)]
    procedure Finalize(var Context: Codeunit "PostingContext"): Boolean
    begin
        // ...
    end;
}
```

**Why wrong**: Partners implement the interface freely. They will NOT add the attribute. Their `Commit()` calls will NOT be suppressed.

### ✅ Correct — single wrapper covers everyone

```al
// ✅ CORRECT — one wrapper in the orchestrator covers all implementations automatically
[CommitBehavior(CommitBehavior::Ignore)]
local procedure ExecutePostingChain(var Context: Codeunit "PostingContext"): Boolean
begin
    if not Finalizer.Finalize(Context) then exit(false);  // partner code covered ✅
    exit(true);
end;
```

______________________________________________________________________

## Quick Checklist

Before implementing commit control in an interface-based posting chain:

- [ ] Is `[CommitBehavior::Ignore]` on the orchestrator wrapper (not on individual implementations)?
- [ ] Does any interface method call `Commit()`? → Remove it
- [ ] Does any interface method call `GenJnlPostPreview.ThrowError()`? → Move to orchestrator
- [ ] Does the chain use `Codeunit.Run()`? → Redesign to call procedure directly
- [ ] Are critical events also decorated with `[CommitBehavior::Ignore]` for defense-in-depth?
- [ ] Is transaction control (Commit / ThrowError) placed OUTSIDE the `[CommitBehavior::Ignore]` wrapper?
