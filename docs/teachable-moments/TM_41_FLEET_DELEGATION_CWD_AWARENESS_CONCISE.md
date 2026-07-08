# TM #41: Fleet Delegation — Agents Use CWD, Not Git Root

**Date**: 2026-03-22
**Impact**: 12 files created in wrong directory, had to move all manually
**Category**: Delegation / Parallel Agent Dispatching

## Problem

Dispatched 4 parallel agents ("fleet") to create 16 documentation files. All agents created files under `.github/docs/` instead of repo root `docs/`.

## Root Cause

- CWD was `.github/` (Copilot CLI's own directory)
- Agent prompts used relative paths: `docs/user-guide/FILE.md`
- Agents resolved relative paths from CWD, NOT from git root
- Result: `.github/docs/user-guide/` created instead of repo root `docs/user-guide/`

## Solution

**ALWAYS use absolute paths in delegation prompts** or **instruct agents to discover git root first**.

### Pattern A: Absolute Paths (Preferred for file creation)

```
YOUR TASK: Create files at these ABSOLUTE paths:
- C:\Development\GitHub\BE-terna-Retail-Copilot\docs\user-guide\FILE.md

Use `create` tool with the full absolute path above.
```

### Pattern B: Git Root Discovery (Preferred for code tasks)

```
BEFORE creating any files:
1. Run: git rev-parse --show-toplevel
2. Use that path as the base for ALL file operations
3. Example: $gitRoot/docs/user-guide/FILE.md
```

### Pattern C: Explicit CWD Warning

```
⚠️ WARNING: Your CWD may NOT be the repository root.
The repository root is: [path]
ALL file paths must be relative to the REPOSITORY ROOT, not your CWD.
```

## Fleet Pattern Best Practices

1. **Pre-flight**: Determine absolute paths BEFORE dispatching agents
1. **Verify post-flight**: Check files exist at expected locations AFTER agents complete
1. **Recovery**: If files in wrong location, `Move-Item` to correct path
1. **Never trust agent "success"**: Always `Get-ChildItem` to verify (TM #1)

## Prevention Checklist

- [ ] Absolute paths in delegation prompt?
- [ ] OR git root discovery instruction included?
- [ ] Post-completion file verification planned?
- [ ] Recovery procedure ready (move files)?
