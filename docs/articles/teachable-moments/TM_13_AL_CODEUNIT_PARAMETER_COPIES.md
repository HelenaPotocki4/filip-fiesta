# Teachable Moment #13: AL Codeunit Parameters Create Copies (Feb 13, 2026)

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, codeunit, parameter, copy behavior, ErrorMessageMgt, stateful codeunit
**Date Added**: 2026-02-13

______________________________________________________________________

## 🚨 PROBLEM

Validation failed but `GetErrors()` returned 0 errors. PRODUCTION BUG - users got NO error messages.

## 🔍 ROOT CAUSE

AL creates COPIES of codeunit parameters. Helper receives COPY → logs errors to copy → original empty.

## ✅ SOLUTION

Use global variable directly. NEVER pass stateful codeunits as parameters.

## 📚 DO'S

- ✅ Use `GlobalErrorMessageMgt.LogError()` - Direct access to shared instance
- ✅ Declare as global variable - Shared state across procedures
- ✅ Follow Microsoft pattern - They NEVER pass ErrorMessageMgt as parameter (0 occurrences in BC code)
- ✅ Apply to ALL stateful codeunits - Context, Config, State managers

## ❌ DON'TS

- ❌ Pass ErrorMessageMgt as parameter - Creates copy, loses errors
- ❌ Assume `var` makes it reference - Only for Records/Simple Types, NOT codeunits
- ❌ Pass any stateful codeunit - Context, Config, any with internal state
- ❌ Think "compiles = works" - Runtime issue, compiler doesn't catch

## Pattern

```al
var GlobalErrorMessageMgt: Codeunit "Error Message Management";  // Global

procedure Validate()
begin
    GlobalErrorMessageMgt.Activate(handler);
    ValidateField();  // Don't pass GlobalErrorMessageMgt!
end;

local procedure ValidateField()
begin
    GlobalErrorMessageMgt.LogError(...);  // Use global directly
end;
```

## Decision Matrix

| Codeunit Type   | Has State? | Pass as Parameter? | Pattern         |
| --------------- | ---------- | ------------------ | --------------- |
| ErrorMessageMgt | Yes        | ❌ NO              | Global variable |
| Context/Config  | Yes        | ❌ NO              | Global/Property |
| Pure Logic      | No         | ✅ YES             | Can pass safely |

## 🔗 DETAILED ANALYSIS

- Full investigation: `docs/SALES_ERROR_PATTERN_COMPREHENSIVE_ANALYSIS.md` (19KB, 8.5 hours of discovery)
- Agnostic pattern: `Agnostic Instructions/AL_CODEUNIT_PARAMETER_COPY_BEHAVIOR.md`
- Microsoft patterns studied, 0 occurrences of ErrorMessageMgt as parameter found

## Source

Observed February 13, 2026. Production bug: sales validation ran but `GetErrors()` returned 0 errors
to the user — error messages silently lost. Root cause: `ErrorMessageMgt` passed as a codeunit
parameter, which AL copies by value, so the helper's logged errors were discarded. Fix: declare as
global variable.
Full analysis: `docs/SALES_ERROR_PATTERN_COMPREHENSIVE_ANALYSIS.md`
