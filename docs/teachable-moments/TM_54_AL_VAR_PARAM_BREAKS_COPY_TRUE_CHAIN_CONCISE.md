# TM #54: AL `var` Parameter Can Break `Copy(true)` Temp Record Sharing Chain

**Date**: Apr 27–28, 2026\
**Impact**: 5 unit tests failing with "VAT Amount Line does not exist" despite correct upstream population

______________________________________________________________________

## Problem

After restoring `Copy(Source, true)` in all 4 `VATManagerRetBET` getter/setter methods, tests still failed:

```
"VAT Amount Line does not exist. Identification fields: VAT Identifier='REDUCED',
 VAT Calculation Type='Normal VAT', Tax Group Code='', Use Tax='No', Positive='Yes'"
```

`TempVATAmountLine` appeared completely empty in `DivideAmount.Get()` despite `CalcVATAmountLines` inserting rows correctly upstream.

______________________________________________________________________

## Root Cause

A `var` keyword on one intermediate procedure parameter broke AL's temporary record backing-store pointer chain.

In AL:

- `Record.Copy(Source, true)` makes the variable **share** the same in-memory dataset as `Source`.
- All variables pointing to the same shared store see the same rows.
- Passing a temp record `var` vs. **by-value** to a procedure changes whether the callee operates on the **same** backing store as the caller or a copy of the record descriptor.
- When `var` is incorrectly placed on an intermediate procedure that passes the record onward, the callee receives its **own independent store** instead of the caller's shared store — silently severing the chain.

Result: rows inserted upstream are invisible downstream.

______________________________________________________________________

## Symptom Pattern

1. Temp record is populated correctly (can verify by inspection before the call chain).
1. Downstream `Get()` or `FindSet()` returns nothing.
1. No error during population phase — only at the access point.
1. Adding `var` debug logging in the intermediate procedure reveals an empty record.

______________________________________________________________________

## Fix

Audit every `var` / by-value annotation on procedure parameters that carry a temp record through a `Copy(true)` sharing chain. Remove `var` from any parameter where the procedure does NOT need to rebind the caller's variable.

```al
// ❌ WRONG — var breaks the sharing chain for callee
local procedure SetupVATLines(var TempVATLine: Record "VAT Amount Line" temporary)
begin
    VATManager.SetTempVATAmountLine(TempVATLine);
end;

// ✅ CORRECT — by-value preserves the shared backing-store reference
local procedure SetupVATLines(TempVATLine: Record "VAT Amount Line" temporary)
begin
    VATManager.SetTempVATAmountLine(TempVATLine);
end;
```

______________________________________________________________________

## Key Rules

1. **Do NOT use `var` on a temp record parameter unless** the callee must write back to the caller's variable (e.g., `Copy(newSource, true)` that should rebind the caller).
1. **By-value temp record parameters** still share the backing store if `Copy(true)` was used — rows are visible to both caller and callee.
1. **`var` + `Copy(true)` in the callee** rebinds the caller's variable — intentional only when you want to replace the caller's entire dataset.
1. When debugging "temp record empty despite correct population": check every `var` annotation in the path from population to consumption.

______________________________________________________________________

## Related

- **TM #13**: AL codeunit parameters create copies (stateful codeunits must be globals)
- **`AL_TEMP_RECORD_VAR_PARAMETER_COPY_CHAIN.md`**: Agnostic instruction with full diagram
- `Be-Terna Retail/src/Posting/Codeunits/StandardPostingRetBET.Codeunit.al` — `InitializeLineProcessing`, `DivideAmount`
- `Be-Terna Retail/src/Posting/Codeunits/VATManagerRetBET.Codeunit.al` — getter/setter chain
