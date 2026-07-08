# Git Root Discovery Pattern - Multi-Computer Path Management

**Pattern Type**: Universal Git Workflow\
**Applies To**: Any git-based project, any programming language\
**Problem**: Multi-computer development with different repository paths\
**Solution**: Use `.git` as guiding star - dynamically discover repository root

______________________________________________________________________

## The Problem

**Multi-Computer Development Scenario**:

```
Developer Laptop:     C:\Development\GitHub\MyProject
Developer Desktop:    D:\Code\Projects\MyProject
CI/CD Server:         /home/runner/work/MyProject
Colleague's Machine:  /Users/john/workspace/MyProject
```

**Traditional Approach (FAILS)**:

```python
# ❌ Hardcoded path - only works on one computer
file_path = "C:/Development/GitHub/MyProject/src/main.py"

# ❌ Session context path - may be stale from different computer
file_path = context.get_path("src/main.py")  

# ❌ Assumes current directory - fragile
file_path = "../src/main.py"
```

**Result**:

- Code breaks on different computers
- Session context has stale paths
- Files modified in wrong repository
- Silent failures (edit succeeds but wrong location)

______________________________________________________________________

## The Solution: Git Root Discovery

**Universal Pattern** (works on ANY computer):

### PowerShell

```powershell
# STEP 1: Discover repository root dynamically
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')  # Convert to Windows paths

# STEP 2: Build ALL paths from git root
$srcPath = Join-Path $gitRoot "src"
$filePath = Join-Path $gitRoot "src\main.py"
$testPath = Join-Path $gitRoot "tests\test_main.py"

# STEP 3: Use these paths - they work EVERYWHERE
Get-Content $filePath
```

### Bash/Linux

```bash
# STEP 1: Discover repository root
GIT_ROOT=$(git rev-parse --show-toplevel)

# STEP 2: Build paths
SRC_PATH="$GIT_ROOT/src"
FILE_PATH="$GIT_ROOT/src/main.py"
TEST_PATH="$GIT_ROOT/tests/test_main.py"

# STEP 3: Use paths
cat "$FILE_PATH"
```

### Python

```python
import subprocess
from pathlib import Path

# STEP 1: Discover repository root
git_root = subprocess.check_output(
    ['git', 'rev-parse', '--show-toplevel'],
    text=True
).strip()
git_root = Path(git_root)

# STEP 2: Build paths
src_path = git_root / "src"
file_path = git_root / "src" / "main.py"
test_path = git_root / "tests" / "test_main.py"

# STEP 3: Use paths
with open(file_path) as f:
    content = f.read()
```

### Node.js/JavaScript

```javascript
const { execSync } = require('child_process');
const path = require('path');

// STEP 1: Discover repository root
const gitRoot = execSync('git rev-parse --show-toplevel', {
    encoding: 'utf-8'
}).trim();

// STEP 2: Build paths
const srcPath = path.join(gitRoot, 'src');
const filePath = path.join(gitRoot, 'src', 'main.js');
const testPath = path.join(gitRoot, 'tests', 'test_main.js');

// STEP 3: Use paths
const fs = require('fs');
const content = fs.readFileSync(filePath, 'utf-8');
```

______________________________________________________________________

## Why Git Root Discovery Works

**Benefits**:

1. **✅ Multi-Computer Compatible**

   - Works on laptop, desktop, server, CI/CD
   - No path assumptions
   - No hardcoded drive letters or directories

1. **✅ Session Context Independent**

   - Doesn't rely on session initialization
   - No stale paths from previous computers
   - Always current, always accurate

1. **✅ Operating System Agnostic**

   - Works on Windows, Linux, macOS
   - Git handles path separators
   - Universal tool availability

1. **✅ Repository Name Independent**

   - Works with any repository name
   - Works with renamed repositories
   - Works with cloned repositories

1. **✅ Symbolic Link Safe**

   - Git resolves symbolic links correctly
   - Works in submodules
   - Works with worktrees

1. **✅ Reliable Anchor Point**

   - `.git` directory is ALWAYS at repository root
   - Git command always finds it
   - No ambiguity or guesswork

______________________________________________________________________

## Verification Pattern

**After ANY file operation, verify changes appeared:**

### PowerShell

```powershell
# Modify file
edit(path: $filePath, ...)

# VERIFY changes in git status
$changes = git status --short
if (-not $changes) {
    Write-Error "❌ No changes detected - WRONG REPOSITORY!"
    
    # Debug: Show where we are
    $currentGitRoot = git rev-parse --show-toplevel
    Write-Host "Current git root: $currentGitRoot"
    Write-Host "Expected: [your repository path]"
    exit 1
}

Write-Host "✅ Changes detected in correct repository"
git status --short
```

### Bash

```bash
# Modify file
# ... make changes ...

# VERIFY changes in git status
if [ -z "$(git status --short)" ]; then
    echo "❌ No changes detected - WRONG REPOSITORY!"
    
    # Debug: Show where we are
    CURRENT_GIT_ROOT=$(git rev-parse --show-toplevel)
    echo "Current git root: $CURRENT_GIT_ROOT"
    exit 1
fi

echo "✅ Changes detected in correct repository"
git status --short
```

______________________________________________________________________

## Common Mistakes

### ❌ WRONG: Trust Session Context

```python
# Session context may have stale path from different computer
repo_path = session.context.repository_path  # ❌ May be wrong!
file_path = f"{repo_path}/src/main.py"
```

### ❌ WRONG: Hardcode Paths

```powershell
# Only works on one specific computer
$filePath = "C:\Development\GitHub\MyProject\src\main.py"  # ❌ Breaks on other computers
```

### ❌ WRONG: Assume Current Directory

```bash
# Fragile - depends on where script is run from
FILE_PATH="../src/main.py"  # ❌ Breaks if run from different directory
```

### ✅ CORRECT: Discover Git Root

```powershell
# Works on ANY computer, ANY path
$gitRoot = git rev-parse --show-toplevel
$filePath = Join-Path $gitRoot "src\main.py"  # ✅ Universal!
```

______________________________________________________________________

## Real-World Example: Multi-Computer Development

**Scenario**: Developer uses 3 computers

**Computer 1 (Laptop)**:

```
Repository: C:\Development\GitHub\MyProject
```

**Computer 2 (Desktop)**:

```
Repository: D:\Code\Projects\MyProject
```

**Computer 3 (Linux Server)**:

```
Repository: /home/user/workspace/MyProject
```

**Traditional Approach** (FAILS):

```python
# Hardcoded for Computer 1
file_path = "C:/Development/GitHub/MyProject/src/main.py"

# Works on Computer 1 ✅
# FAILS on Computer 2 ❌ (wrong drive)
# FAILS on Computer 3 ❌ (Windows path on Linux)
```

**Git Root Discovery** (WORKS EVERYWHERE):

```python
# Universal pattern
git_root = subprocess.check_output(
    ['git', 'rev-parse', '--show-toplevel'],
    text=True
).strip()
file_path = Path(git_root) / "src" / "main.py"

# Works on Computer 1 ✅
# Works on Computer 2 ✅
# Works on Computer 3 ✅
# Works on ANY computer ✅
```

______________________________________________________________________

## AI Agent Implementation

**For AI agents working with git repositories:**

### Pattern 1: Initialize Once, Use Everywhere

```python
class GitAwareAgent:
    def __init__(self):
        # Discover git root at initialization
        self.git_root = self._discover_git_root()
    
    def _discover_git_root(self) -> Path:
        """Discover git repository root dynamically."""
        result = subprocess.check_output(
            ['git', 'rev-parse', '--show-toplevel'],
            text=True
        ).strip()
        return Path(result)
    
    def get_file_path(self, relative_path: str) -> Path:
        """Build absolute path from git root."""
        return self.git_root / relative_path
    
    def edit_file(self, relative_path: str, content: str):
        """Edit file using git-root-relative path."""
        file_path = self.get_file_path(relative_path)
        
        # Verify file exists
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Modify file
        file_path.write_text(content)
        
        # VERIFY changes appeared
        self._verify_changes_in_git()
    
    def _verify_changes_in_git(self):
        """Verify changes appeared in git status."""
        result = subprocess.check_output(
            ['git', 'status', '--short'],
            text=True
        )
        
        if not result.strip():
            raise RuntimeError(
                "❌ No changes detected in git status - WRONG REPOSITORY!\n"
                f"Current git root: {self.git_root}"
            )
        
        print(f"✅ Changes detected:\n{result}")
```

### Pattern 2: Verification Wrapper

```python
def with_git_root_discovery(func):
    """Decorator to ensure git root is discovered before operation."""
    def wrapper(*args, **kwargs):
        # Discover git root
        git_root = Path(subprocess.check_output(
            ['git', 'rev-parse', '--show-toplevel'],
            text=True
        ).strip())
        
        # Add to kwargs
        kwargs['git_root'] = git_root
        
        # Execute function
        result = func(*args, **kwargs)
        
        # Verify changes
        changes = subprocess.check_output(
            ['git', 'status', '--short'],
            text=True
        )
        
        if not changes.strip():
            print(f"⚠️  No git changes detected")
        else:
            print(f"✅ Changes detected in {git_root}")
        
        return result
    
    return wrapper

@with_git_root_discovery
def edit_config(config_key: str, config_value: str, git_root: Path):
    """Edit configuration file."""
    config_file = git_root / "config" / "settings.json"
    # ... edit logic ...
```

______________________________________________________________________

## Prevention Checklist

**Before ANY file operation:**

- [ ] Run `git rev-parse --show-toplevel` to discover repository root
- [ ] Verify git root ends with expected repository name
- [ ] Build file path using path joining (Join-Path, path.join, Path.join)
- [ ] Verify file exists before operation
- [ ] After operation, check `git status --short` shows changes
- [ ] If no changes → STOP and verify repository location

**This prevents:**

- ✅ Editing wrong repository
- ✅ Multi-computer path confusion
- ✅ Session context staleness
- ✅ Silent failures
- ✅ Lost work

______________________________________________________________________

## When NOT to Use Git Root Discovery

**Cases where git root discovery is NOT appropriate:**

1. **Non-git projects** - No `.git` directory exists
1. **External files** - Files outside repository (system configs, /tmp, etc.)
1. **User-specific paths** - User home directory, downloads, etc.
1. **Network paths** - UNC paths, SMB shares, NFS mounts
1. **Temporary files** - OS temp directories

**For these cases**, use appropriate path discovery:

- Environment variables (`$HOME`, `$TEMP`)
- Configuration files
- User input
- Operating system APIs

______________________________________________________________________

## Summary

**The Pattern**:

```
1. Discover git root: git rev-parse --show-toplevel
2. Build paths from git root
3. Verify changes with git status
```

**The Benefits**:

- ✅ Works on any computer
- ✅ Works with any path
- ✅ Independent of session context
- ✅ Reliable and verifiable

**The Key Insight**:

> `.git` is the guiding star - it's always at repository root,\
> always findable, always reliable, on any computer.

**User Quote**:

> "Can .git be your guiding star?"\
> **Answer: YES!** Git root discovery is the universal solution.

______________________________________________________________________

**Created**: 2026-02-11\
**Pattern Category**: Git Workflow, Multi-Computer Development\
**Reusability**: Universal (any language, any OS, any git project)

______________________________________________________________________

## Extension: Handling Gitignored Resources

**Common Scenario**: Some project resources are gitignored (too large, generated, or user-specific).

**Examples**:

- Compilers/toolchains (100+ MB executables)
- Downloaded dependencies (node_modules, vendor, .alpackages)
- Build artifacts (bin, obj, dist)
- IDE settings (.vscode, .idea)
- Local configuration files

**Challenge**: These resources exist in different locations per computer.

______________________________________________________________________

### Discovery Pattern for Gitignored Resources

**Pattern**: Build expected path from git root, verify, ask user if missing.

```powershell
# STEP 1: Discover git root (as always)
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')

# STEP 2: Build expected resource path
$compilerPath = Join-Path $gitRoot "tools\compiler\mycompiler.exe"

# STEP 3: Check if resource exists
if (-not (Test-Path $compilerPath)) {
    Write-Host "❌ Compiler not found at: $compilerPath" -ForegroundColor Red
    Write-Host "ℹ️  Compiler is gitignored (too large for repository)" -ForegroundColor Yellow
    Write-Host "📍 Expected location: $compilerPath" -ForegroundColor Cyan
    
    # STEP 4: Ask user for alternative location
    Write-Host "`nOptions:" -ForegroundColor White
    Write-Host "1. Copy compiler to expected location" -ForegroundColor Gray
    Write-Host "2. Provide alternative path" -ForegroundColor Gray
    Write-Host "3. Download/install compiler" -ForegroundColor Gray
    
    $userPath = Read-Host "`nEnter compiler path (or press Enter to skip)"
    
    if ($userPath -and (Test-Path $userPath)) {
        $compilerPath = $userPath
        Write-Host "✅ Using compiler at: $compilerPath" -ForegroundColor Green
    } else {
        Write-Error "Cannot proceed without compiler"
        exit 1
    }
} else {
    Write-Host "✅ Compiler found: $compilerPath" -ForegroundColor Green
}

# STEP 5: Use discovered resource
& $compilerPath build
```

______________________________________________________________________

### Real-World Example: AL Language Compilation

**Scenario**: Business Central AL project

**Gitignored Resources**:

1. AL Compiler (alc.exe) - ~100 MB, not committed
1. Symbol packages (.alpackages) - Downloaded dependencies

**Expected Structure**:

```
BE-terna-Retail-Copilot/
├── .git/                           ← Git root anchor
├── copilot-win32-x64/
│   └── Compiler/
│       └── alc.exe                 ← Gitignored (too large)
├── Be-Terna Retail/
│   ├── app.json
│   └── .alpackages/                ← Gitignored (downloaded)
│       ├── Microsoft_Application_27.0.0.0.app
│       └── Microsoft_System_1.0.0.0.app
└── Be-Terna Retail.Test/
    ├── app.json
    └── .alpackages/                ← Gitignored (downloaded)
        ├── Microsoft_Test_27.0.0.0.app
        └── ...
```

**Discovery Implementation**:

```powershell
# STEP 1: Discover git root
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')

# STEP 2: Build expected paths
$compiler = Join-Path $gitRoot "copilot-win32-x64\Compiler\alc.exe"
$mainApp = Join-Path $gitRoot "Be-Terna Retail"
$mainPackages = Join-Path $mainApp ".alpackages"
$testApp = Join-Path $gitRoot "Be-Terna Retail.Test"
$testPackages = Join-Path $testApp ".alpackages"

# STEP 3: Verify resources with user guidance
Write-Host "📋 Verifying Compilation Resources`n" -ForegroundColor Cyan

# Check compiler
if (Test-Path $compiler) {
    Write-Host "✅ Compiler: $compiler" -ForegroundColor Green
} else {
    Write-Host "❌ Compiler NOT found" -ForegroundColor Red
    Write-Host "   Expected: $compiler" -ForegroundColor Gray
    Write-Host "   Reason: Gitignored (too large to commit)" -ForegroundColor Yellow
    Write-Host "   Action: Please provide compiler location or copy alc.exe to expected path`n" -ForegroundColor Cyan
    
    $userCompiler = Read-Host "Enter compiler path"
    if ($userCompiler -and (Test-Path $userCompiler)) {
        $compiler = $userCompiler
    } else {
        Write-Error "Cannot compile without compiler"
        exit 1
    }
}

# Check main app packages
if (Test-Path $mainPackages) {
    $count = (Get-ChildItem $mainPackages -Filter "*.app").Count
    Write-Host "✅ Main App Packages: $count package(s)" -ForegroundColor Green
} else {
    Write-Host "❌ Main app packages NOT found" -ForegroundColor Red
    Write-Host "   Expected: $mainPackages" -ForegroundColor Gray
    Write-Host "   Reason: Gitignored (downloaded dependencies)" -ForegroundColor Yellow
    Write-Host "   Action: Download dependencies or provide .alpackages location`n" -ForegroundColor Cyan
    
    $userPackages = Read-Host "Enter main app .alpackages path"
    if ($userPackages -and (Test-Path $userPackages)) {
        $mainPackages = $userPackages
    } else {
        Write-Error "Cannot compile without symbols"
        exit 1
    }
}

# Check test app packages
if (Test-Path $testPackages) {
    $count = (Get-ChildItem $testPackages -Filter "*.app").Count
    Write-Host "✅ Test App Packages: $count package(s)" -ForegroundColor Green
} else {
    Write-Host "⚠️  Test app packages not found (optional for main app compilation)" -ForegroundColor Yellow
}

# STEP 4: Compile with discovered paths
Write-Host "`n🔨 Compiling Main App..." -ForegroundColor Cyan
& $compiler /project:$mainApp /packagecachepath:$mainPackages
```

______________________________________________________________________

### Verification Checklist for Gitignored Resources

**Before running tools dependent on gitignored resources:**

- [ ] Discover git root: `git rev-parse --show-toplevel`
- [ ] Build expected resource path from git root
- [ ] Check if resource exists: `Test-Path`
- [ ] If missing:
  - [ ] Show expected location
  - [ ] Explain WHY missing (gitignored, downloaded, etc.)
  - [ ] Provide guidance (copy here, download, or provide alternative)
  - [ ] Ask user for location
  - [ ] Verify user-provided path exists
- [ ] If found, verify it's functional (version check, test run)
- [ ] Use discovered path in commands

**Benefits**:

- ✅ Clear error messages when resources missing
- ✅ User knows exactly what to do
- ✅ Flexible (user can provide alternative location)
- ✅ Works on any computer setup

______________________________________________________________________

### Common Gitignored Resources by Technology

**Node.js/JavaScript**:

```javascript
// node_modules (gitignored - npm install)
const gitRoot = execSync('git rev-parse --show-toplevel').toString().trim();
const nodeModules = path.join(gitRoot, 'node_modules');

if (!fs.existsSync(nodeModules)) {
    console.error('❌ node_modules not found');
    console.log('ℹ️  Run: npm install');
    process.exit(1);
}
```

**Python**:

```python
# venv (gitignored - python -m venv)
git_root = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip()
venv_path = Path(git_root) / 'venv'

if not venv_path.exists():
    print('❌ Virtual environment not found')
    print('ℹ️  Run: python -m venv venv')
    sys.exit(1)
```

**Java**:

```bash
# Maven dependencies (gitignored - mvn install)
GIT_ROOT=$(git rev-parse --show-toplevel)
M2_REPO="$HOME/.m2/repository"

if [ ! -d "$M2_REPO" ]; then
    echo "❌ Maven repository not found"
    echo "ℹ️  Run: mvn install"
    exit 1
fi
```

**C#/.NET**:

```powershell
# NuGet packages (gitignored - dotnet restore)
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')
$packages = Join-Path $gitRoot "packages"

if (-not (Test-Path $packages)) {
    Write-Host "❌ NuGet packages not found"
    Write-Host "ℹ️  Run: dotnet restore"
    exit 1
}
```

______________________________________________________________________

### Summary: Multi-Computer + Gitignored Resources

**The Complete Pattern**:

```
1. Discover git root (works on any computer)
   → git rev-parse --show-toplevel

2. Build expected paths from git root
   → Join-Path $gitRoot "relative\path"

3. Verify resources exist
   → Test-Path, if missing → ask user

4. Use discovered paths
   → Universal, no hardcoded paths

5. Verify operations succeeded
   → git status, test output
```

**Key Principles**:

- ✅ Git root is the anchor point
- ✅ Build all paths from git root
- ✅ Never assume resources exist
- ✅ Always verify and provide guidance
- ✅ Support alternative user locations
- ✅ Clear error messages with solutions

**User Quote**:

> "Can .git be your guiding star? If you are working with git of course."\
> **Answer: YES!** Git root + verification = universal multi-computer pattern.

______________________________________________________________________

## 🚨 CRITICAL: Task Tool Agent Working Directory Issue

**Special Case**: When using AI task tool to delegate work to agents

**Problem Discovered**: Feb 15, 2026 - Instructions Compression Project

**Context**:

- Coordinator launches multiple agents via task tool
- Uses relative paths: `.github/copilot-instructions.md`
- **50% failure rate**: 2 of 4 agents couldn't find file

**Root Cause**:

- Task tool agents start in **unpredictable working directories**
- Agents don't inherit coordinator's `pwd`
- Each agent starts in different location
- Relative paths fail when `pwd` is wrong

**Example Failure**:

```typescript
// Coordinator launches 4 agents with relative paths
task(agent_type='general-purpose', 
     prompt='Edit .github/copilot-instructions.md...')
task(agent_type='general-purpose',
     prompt='Edit .github/copilot-instructions.md...')
task(agent_type='general-purpose',
     prompt='Edit .github/copilot-instructions.md...')
task(agent_type='general-purpose',
     prompt='Edit .github/copilot-instructions.md...')

// Result: 
// Agents 1-2: ✅ Found file (lucky pwd)
// Agents 3-4: ❌ ENOENT - file not found (wrong pwd)
```

**Solution**: ALWAYS use absolute paths in task tool prompts

```powershell
# BEFORE launching task agents, discover git root
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')

# Convert to absolute path
$instructionsFile = Join-Path $gitRoot ".github\copilot-instructions.md"

# Provide absolute path in task prompt
task(agent_type='general-purpose',
     prompt="""
     **GIT ROOT**: $gitRoot
     **FILE TO EDIT**: $instructionsFile
     
     Edit the file at the absolute path above...
     """)
```

**Pattern for Task Tool Delegation**:

```typescript
// STEP 1: Discover git root (coordinator does this once)
const gitRoot = execSync('git rev-parse --show-toplevel', {encoding: 'utf-8'}).trim();

// STEP 2: Build absolute paths from git root
const instructionsFile = path.join(gitRoot, '.github', 'copilot-instructions.md');
const tmDetailFile = path.join(gitRoot, 'docs', 'teachable-moments', 'TM_01_DETAILED.md');

// STEP 3: Provide absolute paths in task prompts
task({
  agent_type: 'general-purpose',
  prompt: `
    **CRITICAL**: Use these absolute paths (agents have unpredictable working directories)
    
    **GIT ROOT**: ${gitRoot}
    **SOURCE FILE**: ${instructionsFile}
    **TARGET FILE**: ${tmDetailFile}
    
    Task: Extract TM #1 from source to target...
    
    IMPORTANT:
    - Use absolute paths provided above
    - Do NOT use relative paths (will fail)
    - Verify file exists before editing
    - Show git status after changes
  `
});
```

**Verification After Task Completion**:

```powershell
# After agents complete, verify changes in correct repository
git status --short

# Should show modified files
# If empty → agents worked in wrong location!
```

**Key Learning**:

- ✅ Task agents start in unpredictable directories
- ✅ Relative paths have 50% failure rate
- ✅ Absolute paths work 100% of the time
- ✅ Git root discovery enables absolute paths
- ✅ Verify changes with `git status` after delegation

**Prevention Checklist for Task Tool Delegation**:

- [ ] Discover git root BEFORE launching agents
- [ ] Build absolute paths from git root
- [ ] Provide absolute paths in task prompts
- [ ] Explicitly state "use absolute paths" in prompt
- [ ] Verify changes with `git status` after agents complete
- [ ] If no changes → agents worked in wrong location

**Related**:

- **Teachable Moment #18**: Task Agent Working Directory Issues (detailed analysis)
- **Pattern Category**: Multi-Agent Coordination, Git Workflow
- **Applies To**: ANY task tool delegation with file operations

______________________________________________________________________

**Created**: 2026-02-11\
**Updated**: 2026-02-15 (added task tool agent section)\
**Pattern Category**: Git Workflow, Multi-Computer Development, Multi-Agent Coordination\
**Reusability**: Universal (any language, any OS, any git project)

______________________________________________________________________
