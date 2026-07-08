# Teachable Moment #9: Trust Git Root, Not Session Context (Feb 11, 2026)

**This is the CONCISE version for copilot-instructions.md**\
**Full narrative**: Available if needed (1,729 lines of compiler/symbols examples)\
**Related**: `docs/development/PATH_DOCUMENTATION_GUIDE.md`

______________________________________________________________________

## 🚨 THE PROBLEM

Modified files in WRONG repository. Changes didn't show in git status. Compilation still failed.

**User Question**: "Can .git be your guiding star?" → **YES!**

______________________________________________________________________

## 🔍 ROOT CAUSE

**Trusted session context path from different computer.**

- User works on multiple computers (laptop, desktop, servers)
- Session context: `C:\Development\GitHub\BE-terna-Retail` (old path)
- Actual repository: `C:\Development\GitHub\BE-terna-Retail-Copilot` (current)
- Agent trusted context → Modified OLD repository
- **This happened MULTIPLE TIMES**

______________________________________________________________________

## ✅ THE SOLUTION

**Always discover git root dynamically. Build ALL paths from it.**

```powershell
# STEP 1: Discover git root (works on ANY computer)
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')  # Windows paths

# STEP 2: Build ALL paths from git root
$filePath = Join-Path $gitRoot "Be-Terna Retail\src\MyFile.al"
$compiler = Join-Path $gitRoot ".github\Compiler\alc.exe"

# STEP 3: Verify after operation
git status --short  # Should show changes!
```

______________________________________________________________________

## 📚 DO'S

- ✅ **Use `git rev-parse --show-toplevel`** - Works everywhere, any computer, any path
- ✅ **Build ALL paths from git root** - Universal, multi-computer compatible
- ✅ **Verify with `git status` after edits** - Confirm changes in correct repo
- ✅ **Convert to Windows paths** - `Replace('/', '\')` for Windows compatibility
- ✅ **Check git root ends with correct repo name** - Quick sanity check
- ✅ **Apply to compilation paths** - Compiler, symbols, all resources

______________________________________________________________________

## ❌ DON'TS

- ❌ **Trust session context paths** - May be from different computer/session
- ❌ **Hardcode repository paths** - Breaks on other computers
- ❌ **Use relative paths blindly** - May be in wrong directory
- ❌ **Skip verification** - Silent failures in wrong location waste time
- ❌ **Assume path structure** - Every computer is different
- ❌ **Edit files before verifying git root** - Always discover root FIRST

______________________________________________________________________

## 📋 MANDATORY PATTERN

**BEFORE ANY file operation (edit, create, view, compile):**

```powershell
# 1. Discover git root
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')

# 2. Verify correct repository
Write-Host "Git Root: $gitRoot"  # Should end with BE-terna-Retail-Copilot

# 3. Build file path
$filePath = Join-Path $gitRoot "relative\path\to\file.al"

# 4. Verify file exists
if (-not (Test-Path $filePath)) {
    Write-Error "File not found: $filePath"
    exit 1
}

# 5. Perform operation
edit(path: $filePath, ...)

# 6. VERIFY changes appeared
git status --short
# Should show modified file - if not, WRONG REPOSITORY!
```

______________________________________________________________________

## 🔧 GITIGNORED RESOURCES PATTERN

**For compiler, symbols, and other gitignored tools:**

```powershell
# Discover git root (as always)
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')

# Build expected compiler path
$compiler = Join-Path $gitRoot ".github\Compiler\alc.exe"

# If not found, ask user
if (-not (Test-Path $compiler)) {
    Write-Host "❌ Compiler not found (gitignored)" -ForegroundColor Red
    Write-Host "Expected: $compiler" -ForegroundColor Yellow
    # ASK USER for location or copy instructions
}

# Same for .alpackages (symbols)
$mainPackages = Join-Path $gitRoot "Be-Terna Retail\.alpackages"
if (-not (Test-Path $mainPackages)) {
    # Gitignored - guide user
}
```

______________________________________________________________________

## 🔍 VERIFICATION CHECKLIST

**Before modifying any file:**

- [ ] Ran `git rev-parse --show-toplevel`
- [ ] Verified git root ends with correct repository name
- [ ] Built file path using `Join-Path` from git root
- [ ] Verified file exists with `Test-Path`
- [ ] After edit, ran `git status --short` to confirm changes
- [ ] If no changes shown → STOPPED and verified repository location

**This prevents:**

- ✅ Editing wrong repository
- ✅ Multi-computer path confusion
- ✅ Session context staleness
- ✅ Silent failures
- ✅ Wasted time

______________________________________________________________________

## 🔗 RELATED DOCUMENTATION

**Path documentation guide**: `docs/development/PATH_DOCUMENTATION_GUIDE.md`

- Absolute vs relative paths in documentation
- Remote repository considerations
- Path pattern best practices

**When to read full analysis** (if needed):

- Implementing compilation commands
- Setting up gitignored resources
- Debugging "changes not showing" issues
- Need complete compiler/symbols discovery pattern (200+ lines)

______________________________________________________________________

**Created**: Feb 11, 2026\
**Impact**: HIGH - Prevents all repository confusion in multi-computer setups\
**Status**: Concise version for instructions (80 lines), full narrative available (1,729 lines)\
**User's Wisdom**: "Can .git be your guiding star?" → YES - Only reliable anchor point
