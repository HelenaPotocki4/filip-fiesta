# Teachable Moment #13: AL Codeunit Parameters Create Copies, Not References (Feb 13, 2026)

**This is the CONCISE version for copilot-instructions.md**\
**Full analysis**: `docs/SALES_ERROR_PATTERN_COMPREHENSIVE_ANALYSIS.md`

______________________________________________________________________

##🚨 THE PROBLEM

Validation failed but `GetErrors()` returned 0 errors despite validation logging multiple errors.

**User Impact**: PRODUCTION BUG - Users saw validation fail but got NO error messages explaining why.

______________________________________________________________________

## 🔍 ROOT CAUSE

**AL creates COPIES of codeunit parameters, even with `var` keyword.**

```al
// Main code:
GlobalErrorMessageMgt.Activate(handler);  // Original instance
ValidateField(GlobalErrorMessageMgt);  // AL creates COPY

// Helper receives COPY with separate internal state:
procedure ValidateField(var ErrorMessageMgt: Codeunit "Error Message Management")
begin
    ErrorMessageMgt.LogError(...);  // Logs to COPY's buffer
end;

// Main code retrieves from ORIGINAL (empty!):
GlobalErrorMessageMgt.GetErrors(...);  // Returns 0 errors
```

**Evidence**: Searched entire BC codebase for `ErrorMessageMgt` as parameter → **0 occurrences**. Microsoft NEVER passes it as parameter.

______________________________________________________________________

## ✅ THE SOLUTION

**Use global variable directly. NEVER pass stateful codeunits as parameters.**

```al
// CORRECT Pattern:
codeunit DocumentValidator
{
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
}
```

______________________________________________________________________

## 📚 DO'S

- ✅ **Use `GlobalErrorMessageMgt.LogError()`** - Direct access to shared instance
- ✅ **Declare as global variable** - Shared state across all procedures
- ✅ **Follow Microsoft pattern** - They NEVER pass ErrorMessageMgt as parameter
- ✅ **Check BC source code** - Verify pattern before implementing
- ✅ **Apply to ALL stateful codeunits** - Context, Config, State managers
- ✅ **Test error collection** - Verify `GetErrors()` returns expected count

______________________________________________________________________

## ❌ DON'TS

- ❌ **Pass ErrorMessageMgt as parameter** - Creates copy, errors logged to copy not original
- ❌ **Assume `var` makes it reference** - Only true for Records and Simple Types, NOT codeunits
- ❌ **Pass any stateful codeunit** - Context managers, Config, any codeunit with internal state
- ❌ **Think "it compiles = it works"** - Runtime behavior issue, compiler doesn't catch it
- ❌ **Skip testing error collection** - Always verify `GetErrors()` returns expected errors
- ❌ **Ignore Microsoft patterns** - They avoid this issue entirely, learn from them

______________________________________________________________________

## 🔍 WHEN TO READ FULL ANALYSIS

**Before implementing error collection logic**:

- Read: `docs/SALES_ERROR_PATTERN_COMPREHENSIVE_ANALYSIS.md`
- See: Microsoft's actual patterns (lines 50-150)
- Understand: Why parameters create copies (lines 200-280)
- Apply: Decision matrix for when to pass codeunits (lines 300-350)

**When debugging "0 errors collected"**:

- Problem matches this pattern → Read full analysis
- Verify: Are you passing stateful codeunit as parameter?
- Solution: Use global variable instead

______________________________________________________________________

## 📋 DECISION MATRIX: When to Pass Codeunits

| Codeunit Type   | Has Internal State?       | Pass as Parameter? | Pattern         |
| --------------- | ------------------------- | ------------------ | --------------- |
| ErrorMessageMgt | ✅ Yes (error buffer)     | ❌ NO              | Global variable |
| Context/Config  | ✅ Yes (settings, state)  | ❌ NO              | Global/Property |
| Pure Logic      | ❌ No (stateless utility) | ✅ YES             | Can pass safely |
| Calculation     | ❌ No (input → output)    | ✅ YES             | Can pass safely |

**Rule**: If codeunit maintains state between calls → Don't pass, use global/property access

______________________________________________________________________

## 🔗 RELATED PATTERNS

**AL Language Specifics**:

- `Agnostic Instructions/AL_CODEUNIT_PARAMETER_COPY_BEHAVIOR.md` - Language-agnostic pattern
- Records: `var MyRecord` → TRUE reference (different from codeunits!)
- Simple Types: `var MyInt` → TRUE reference (different from codeunits!)

**Microsoft Patterns**:

- Gen. Jnl.-Check Line: Uses LOCAL ErrorMessageMgt in each procedure
- Sales Posting: Subscription-based error collection (not instance-based)
- Test Code: ErrorMessageHandler subscription, not parameter passing

______________________________________________________________________

**Created**: Feb 13, 2026\
**Impact**: HIGH - Prevents silent production failures, documents AL quirk\
**Status**: Concise version for instructions (60 lines), full analysis in external docs (238 lines)

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_13_AL_CODEUNIT_PARAMETER_COPIES.md`
