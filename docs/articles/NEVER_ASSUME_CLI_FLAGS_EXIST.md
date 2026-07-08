# Best Practice: Never Assume CLI Flags or Script Parameters Exist

**Doc Type**: Knowledge

## Category

⭐ Best Practice | AI Agent Behaviour | Anti-Hallucination | Command Execution

## Problem

An AI agent uses a flag or parameter in a CLI command without first verifying it exists.
The command runs with an unrecognized flag, silently ignores it, or triggers **unintended default behaviour** — causing wasted time, unnecessary work, or side effects.

## Real Example (Triggered May 2026)

```powershell
# ❌ Agent assumed -SkipBOS and -SkipPOS flags existed
& ".\build-config\build_sandbox.ps1" -SkipBOS -SkipPOS -KeepVenv
```

**What actually happened**: PowerShell bound unknown parameters silently.
The script ran a **full rebuild of all 4 components** (~3 minutes), not just the API.
User had explicitly not asked for a full rebuild.

**Root cause**: Agent never read `build_sandbox.ps1` or its parameter block before invoking it.

## Rule (Non-Negotiable)

> **Before using ANY flag or parameter on a script or CLI tool, verify that flag exists.**

This is an extension of CRITICAL RULE #0 (Never Assume — Always Verify):
applying that rule specifically to **command-line parameters and script flags**.

## Verification Methods

### Method 1 — Read the script's parameter block (PowerShell)

```powershell
# Read just the top of the script to see Param() block
Get-Content "path\to\script.ps1" | Select-Object -First 30
```

### Method 2 — Grep for the parameter name

```powershell
# Check if -SkipBOS is actually a declared parameter
Select-String -Path "path\to\script.ps1" -Pattern "SkipBOS"
```

### Method 3 — Check --help / -h for CLI tools

```bash
./tool --help
./tool -h
```

### Method 4 — Read the script with view tool

Use the `view` tool with `view_range` to read the `Param(...)` block at the top of the script.

## When This Rule Applies

- ✅ PowerShell scripts with `Param(...)` blocks (build scripts, deploy scripts)
- ✅ Python CLI scripts using `argparse` or `click`
- ✅ Shell scripts using `getopts`
- ✅ Any CLI tool where you infer flag names by analogy instead of reading docs
- ✅ Especially when the flag "sounds like it should exist" — that feeling = hallucination risk

## Anti-Pattern vs Correct Pattern

```text
// ❌ WRONG — inventing flags by analogy
"The script probably has -SkipBOS and -SkipPOS because it has -SkipBuild"
→ Run command with assumed flags
→ Trigger full rebuild accidentally
```

```text
// ✅ CORRECT — verify first
view("build-config/build_sandbox.ps1", view_range=[1, 30])
# Read Param() block → see what flags actually exist
# Only -KeepVenv, -FreshData, -SkipBuild are declared
# Adjust command to use only declared flags
```

## Consequences of Getting This Wrong

- Unnecessary full rebuilds (3+ minutes wasted)
- Incorrect operations silently executed (e.g., data wiped, services restarted)
- User trust eroded — "this is irresponsible behaviour"
- Harder to debug because the wrong command masked the intended operation

## Why This Matters

Script parameter names cannot be guessed by "common sense" or analogy.
A script having `-SkipBuild` does not mean it has `-SkipBOS` or `-SkipPOS`.
Even if such flags "should" exist from a design standpoint, they may not be implemented.
**The only reliable source of truth is the script itself.**

## Related

- `NO_HALLUCINATION_VERIFY_BEFORE_STATING.md` — parent rule (verify file state before claiming it)
- `MANDATORY_READ_BEFORE_STARTING.md` — read scripts/docs before executing
- `BUILD_COMPLETION_TIMESTAMP_CHECK_PATTERN.md` — another build-related verification discipline
- `AGENT_CLI_COMMAND_VALIDATION_PATTERN.md` — validate commands before running in agent context
