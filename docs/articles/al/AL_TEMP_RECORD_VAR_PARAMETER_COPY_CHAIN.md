# AL Temporary Record `Copy(true)` Chain — `var` vs By-Value Parameter Trap

**Doc Type**: AL Language

## Background

`Record.Copy(Source, true)` makes two AL record variables share **the same in-memory backing store**:

```al
TempA.Copy(TempB, true);  // TempA and TempB now share the same dataset
TempB.Insert(false);       // TempA also sees this row — same store
```

This is the standard way to share a temporary table dataset across multiple procedures or codeunits without duplicating data.

______________________________________________________________________

## The Trap: `var` Annotation on Intermediate Procedure

When passing a shared temp record through multiple procedure calls, the `var` vs. by-value annotation matters:

### By-Value (no `var`) — Safe for sharing

```al
// CALLER
TempVAT.Copy(Source, true);   // TempVAT shares store with Source
CallHelper(TempVAT);           // by-value: helper gets a copy of the descriptor
                               // BUT copy still points to the SAME backing store

local procedure CallHelper(TempVAT: Record "VAT Amount Line" temporary)
begin
    Consumer.SetTempVATLine(TempVAT);  // Consumer also gets same store → OK
end;
```

The caller's `TempVAT` backing store is **unchanged** after the call.\
Both caller and consumer still see the same rows.

### `var` — Dangerous if callee rebinds

```al
// CALLER
TempVAT.Copy(Source, true);   // TempVAT shares store with Source
CallHelper(var TempVAT);      // var: helper works on CALLER'S variable directly

local procedure CallHelper(var TempVAT: Record "VAT Amount Line" temporary)
begin
    // If something here calls Copy(AnotherSource, true) on TempVAT,
    // or BC internally rebinds TempVAT's backing store,
    // the CALLER'S TempVAT is also rebound → original rows lost
    Consumer.SetTempVATLine(TempVAT);
end;
```

If the callee does anything that rebinds `TempVAT`'s backing store, the **caller's** shared reference is severed.

______________________________________________________________________

## Symptom

- Temp record populated correctly upstream (e.g., `CalcVATAmountLines` inserts rows)
- Downstream `Get()` / `FindSet()` fails — "record does not exist" despite correct data
- No error during population phase

______________________________________________________________________

## Decision Rule

| Scenario                                                                                             | Parameter style                                    |
| ---------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| Callee reads rows or passes record onward (no rebind)                                                | **By-value** (no `var`)                            |
| Callee must rebind the caller's variable to a new dataset                                            | **`var`**                                          |
| Callee receives record and immediately does `Copy(newSource, true)`                                  | **`var`** (intentional rebind)                     |
| Callee receives record and immediately does `Copy(newSource, true)` BUT caller still needs old store | **Extract to separate variable; do NOT use `var`** |

______________________________________________________________________

## Debugging Checklist

When "temp record empty despite correct upstream population":

1. Find every procedure in the path from population (`Insert`) to consumption (`Get`/`FindSet`).
1. For each procedure, check if it has `var` on the temp record parameter.
1. Ask: does this procedure need to rebind the caller's variable? If NO → remove `var`.
1. Verify: does removing `var` fix the issue? → TM #54 root cause confirmed.

______________________________________________________________________

## Related

- **TM #54**: Specific incident — `TempVATAmountLine` empty in `DivideAmount` due to `var` chain break
- **TM #13**: AL codeunit parameters create copies — stateful codeunits must be globals
- **`AL_SOURCE_TABLE_TEMPORARY_COPY_GOTCHA.md`**: `SourceTableTemporary = true` on pages
- BC Docs: [Temporary Tables](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-temporary-tables)
