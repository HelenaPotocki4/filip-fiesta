# TM #50: AL Zero-Argument Built-in Functions Require () (Apr 17, 2026)

**Problem**: Used `CurrentDateTime` (no parentheses) across 14 files — compiler error:
`"You must specify open and close parenthesis after 'CurrentDateTime'"`

**Root Cause**: In AL, unlike properties in C# or fields in other languages, ALL built-in
functions require explicit parentheses even when they take zero arguments.

**Solution**: Always append `()` to zero-argument built-ins.

## Affected Functions (Always Need `()`)

| Function          | Returns  | Wrong | Correct             |
| ----------------- | -------- | ----- | ------------------- |
| `CurrentDateTime` | DateTime | ❌    | `CurrentDateTime()` |
| `Today`           | Date     | ❌    | `Today()`           |
| `Time`            | Time     | ❌    | `Time()`            |
| `CreateGuid`      | Guid     | ❌    | `CreateGuid()`      |
| `UserId`          | Text     | ❌    | `UserId()`          |
| `CompanyName`     | Text[30] | ❌    | `CompanyName()`     |
| `Database`        | Text     | ❌    | `Database()`        |
| `SessionId`       | Integer  | ❌    | `SessionId()`       |

## Fix Applied (Apr 17, 2026)

14 files fixed in this project — all occurrences of bare `CurrentDateTime` replaced
with `CurrentDateTime()` using regex `CurrentDateTime(?!\()`.

Files touched: RetailClosingShiftRetBET, RetailOpeningShiftRetBET, RetailZReportMgtRetBET,
RetCashRegErrMgtRetBET, RetailZReportHeaderRetBET, RetailJobRetBET, RetailManagementRetBET,
RetailCopyDocMgtRetBET, RetailQuoteExpirySvcRetBET, RetailDocumentHeaderRetBET,
RetailPriceAdjmtRetBET, RetailPricesMtgRetBET, RetailLocationPrices, RetailLogRetBET.

## Detection Pattern (PowerShell)

```powershell
# Find all bare zero-arg functions (add more to the alternation as needed)
Select-String -Path "src\**\*.al" -Pattern "\b(CurrentDateTime|Today|Time|CreateGuid|UserId|CompanyName|Database|SessionId)\b(?!\s*\()" -Recurse
```

## Fix Pattern (Regex)

```
Find:    CurrentDateTime(?!\()
Replace: CurrentDateTime()
```

**✅ DO:** Always write `FunctionName()` with parentheses — even if no arguments.
**❌ DON'T:** Treat AL built-ins as properties; they are always functions.

🔗 **Agnostic**: `.github/Agnostic Instructions/AL_CLEAN_CODE_CHECKLIST.md`
