# Pattern: No Hallucination — Verify Before Stating File State

**Doc Type**: Knowledge

## Category

Best Practice | AI Agent Behaviour | Anti-Hallucination

## Problem

AI agents state that a file is "unchanged", "already correct", or "still the same" without
actually checking. This is a hallucination — the agent is asserting a fact it has not
verified, which can mask bugs and break trust.

## Real Example (CRITICAL RULE #0)

> Agent said a build script was unmodified without checking.\
> In reality, a prior session had accidentally added a sandbox deploy section to it.\
> The user correctly escalated this as hallucination.

## Rule (Non-Negotiable)

> **Never state that a file is unchanged without verifying it.**
> Use modification time (`git log --oneline -1 -- <file>` or `Get-Item | LastWriteTime`)
> or read the relevant section of the file before making any claim about its state.

## Verification Methods

### Check if file was recently modified (git)

```bash
git log --oneline -3 -- path/to/file
```

### Check modification timestamp (PowerShell)

```powershell
Get-Item "path\to\file" | Select-Object LastWriteTime
```

### Check modification timestamp (Unix)

```bash
stat path/to/file
# or
ls -la path/to/file
```

### Read relevant section before claiming it is correct

Use `view` / `read_file` with `view_range` to confirm the specific section you are
claiming is intact.

## Applies To

- Source files ("this file was not changed")
- Config files ("the config is still correct")
- Build scripts ("the script is unchanged")
- Database state ("the data is still there")
- Any file or resource whose state you have not explicitly verified in the current session

## Anti-Pattern

```text
// ❌ WRONG — asserting without checking
"The build script is unchanged from last session."
"This file should still have the correct content."
"I didn't touch that file, it's fine."
```

```bash
// ✅ CORRECT — verify first
git log --oneline -1 -- build-config/build_sandbox.ps1
# → confirms no recent commit touching this file
# THEN state: "Last modified in commit abc1234, no changes since."
```

## Why This Matters

- Hallucinated file states mask real bugs
- Erodes user trust when the claim turns out to be wrong
- Can cause downstream failures (deploying wrong code, skipping needed fixes)

## Related

- `BUILD_COMPLETION_TIMESTAMP_CHECK_PATTERN.md` — same principle applied to build artefacts
- `MANDATORY_READ_BEFORE_STARTING.md` — verify state before acting
- `NO_SHORTCUTS_THOROUGHNESS_MANTRA.md` — accuracy over speed
