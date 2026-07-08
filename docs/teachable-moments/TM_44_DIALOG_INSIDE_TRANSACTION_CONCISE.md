# TM #44: BC Dialog Inside Write Transaction (Mar 27, 2026)

**Problem**: Cash register close → Codeunit.Run(GenerateZReport) → CheckVarianceThreshold →
Page.RunModal() → runtime error: "cannot open dialog inside write transaction."

**Root Cause**: Codeunit.Run creates implicit write transaction. Page.RunModal() is UI-interactive
and cannot execute inside a write transaction.

**Fix**: Moved CheckVarianceThreshold call outside Codeunit.Run boundary. Added public
CheckAndApproveVariance procedure called after Codeunit.Run succeeds.

**Rule**: Split processing into "data phase" (inside Codeunit.Run) and "UI phase" (after).
Add Modify(true) in the UI phase for any DB writes needed from user input.

**Agnostic**: `.github/Agnostic Instructions/BC_DIALOG_INSIDE_TRANSACTION_PATTERN.md`
