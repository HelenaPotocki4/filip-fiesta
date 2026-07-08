# File Replacement Pattern - Teachable Moment

**Category**: File Operations, Safety Patterns\
**Applies To**: Any programming language, any AI-assisted development\
**Date Created**: February 11, 2026\
**Severity**: Critical (data loss prevention)

______________________________________________________________________

## 🚨 THE PROBLEM: Deleting Before Backing Up

**Context**: During session log compression, agent attempted to delete `SESSION_LOG.md` before creating a backup.

**What Happened**:

```
Agent's Plan:
1. Delete SESSION_LOG.md
2. Create backup from... wait, file is already gone!
3. ❌ FAIL - No way to create backup now
```

**The Mistake**:

- Agent tried to delete the file FIRST
- Then planned to create backup from deleted file (impossible!)
- Wrong order of operations (destructive action before safety action)

**User's Response**:

> "You can't create a backup after deleting the file!"

**Impact**:

- If executed, would have lost 3,421 lines of session history
- No way to recover without git (and session was uncommitted)
- Could have lost entire day's work

______________________________________________________________________

## 🔍 ROOT CAUSE ANALYSIS

**Why This Happened**:

1. **Agent confused file replacement with file deletion**
   - Thought "replace" meant "delete then recreate"
   - Didn't understand backup must happen BEFORE modification
1. **No safety checklist in mind**
   - Didn't verify backup exists before destructive operation
   - No "undo plan" before proceeding
1. **Order of operations not validated**
   - Didn't think through: "Can I do step 2 after step 1?"
   - Assumed steps were independent (they weren't!)

**Human Mental Model**:

- Humans instinctively backup BEFORE modifying
- "Save your work before experimenting"
- "Better safe than sorry"

**AI Mental Model (Wrong)**:

- Saw steps as independent operations
- Didn't connect: "backup requires source file to exist"
- No built-in safety validation

______________________________________________________________________

## ✅ CORRECT PATTERN: Create Backup → Modify → Verify → Delete Backup

### Pattern 1: File Replacement (Overwrite)

**Use Case**: Replacing file content while keeping filename

```powershell
# ✅ CORRECT ORDER
# Step 1: Create backup FIRST
Copy-Item "file.txt" "file.txt.backup.$(Get-Date -Format 'yyyyMMdd_HHmmss')"

# Step 2: Modify/replace the file
$newContent | Out-File "file.txt" -Force

# Step 3: Verify new file is correct
if (Test-Path "file.txt") {
    $lines = (Get-Content "file.txt").Count
    Write-Host "✅ New file has $lines lines"
} else {
    Write-Error "❌ Replacement failed!"
    # Restore from backup
    Copy-Item "file.txt.backup.*" "file.txt" -Force
}

# Step 4: (Optional) Delete backup after verification
# Remove-Item "file.txt.backup.*"
```

**Key Points**:

- ✅ Backup exists BEFORE any destructive operation
- ✅ Verification step before considering success
- ✅ Rollback plan ready (restore from backup)
- ✅ Timestamped backup prevents accidental overwrites

### Pattern 2: File Move/Rename (Archive)

**Use Case**: Moving file to archive location

```powershell
# ✅ CORRECT ORDER
# Step 1: Verify source exists
if (-not (Test-Path "session_log.md")) {
    Write-Error "❌ Source file doesn't exist!"
    exit 1
}

# Step 2: Create destination directory if needed
$archiveDir = "archive/2026"
New-Item -ItemType Directory -Force -Path $archiveDir | Out-Null

# Step 3: Copy to archive (not move yet!)
Copy-Item "session_log.md" "$archiveDir/session_2026_02.md"

# Step 4: Verify archive copy is valid
if (Test-Path "$archiveDir/session_2026_02.md") {
    $originalSize = (Get-Item "session_log.md").Length
    $archiveSize = (Get-Item "$archiveDir/session_2026_02.md").Length
    
    if ($originalSize -eq $archiveSize) {
        Write-Host "✅ Archive verified ($archiveSize bytes)"
        # Step 5: NOW safe to delete original (optional)
        # Remove-Item "session_log.md"
    } else {
        Write-Error "❌ Archive size mismatch!"
    }
} else {
    Write-Error "❌ Archive failed!"
}
```

**Key Points**:

- ✅ Copy FIRST, verify, THEN delete (if needed)
- ✅ Size verification ensures complete copy
- ✅ Original preserved until archive verified
- ✅ Explicit success/failure messages

### Pattern 3: In-Place Modification (Extract Lines)

**Use Case**: Keeping first N lines, archiving rest

```powershell
# ✅ CORRECT ORDER
# Step 1: Create timestamped backup
$timestamp = Get-Date -Format 'yyyyMMdd_HHmmss'
Copy-Item "session_log.md" "session_log.md.backup.$timestamp"

# Step 2: Read and split content
$lines = Get-Content "session_log.md"
$keep = $lines[0..316]      # Lines 1-317
$archive = $lines[317..($lines.Count-1)]  # Lines 318-end

# Step 3: Write archive separately (don't touch original yet!)
$archive | Out-File "archive/session_2026_02.md" -Encoding utf8

# Step 4: Verify archive before modifying original
if (Test-Path "archive/session_2026_02.md") {
    $archiveLines = (Get-Content "archive/session_2026_02.md").Count
    Write-Host "✅ Archive has $archiveLines lines"
    
    # Step 5: NOW safe to overwrite original
    $keep | Out-File "session_log.md" -Force -Encoding utf8
    
    # Step 6: Verify original was replaced correctly
    $newLines = (Get-Content "session_log.md").Count
    Write-Host "✅ New file has $newLines lines (kept lines 1-317)"
} else {
    Write-Error "❌ Archive failed, original untouched"
}
```

**Key Points**:

- ✅ Backup created BEFORE any operations
- ✅ Archive written BEFORE modifying original
- ✅ Verification at each step
- ✅ Original only modified after archive verified

______________________________________________________________________

## ❌ WRONG PATTERNS (Never Do This!)

### Anti-Pattern 1: Delete Before Backup

```powershell
# ❌ WRONG - Will lose data!
Remove-Item "file.txt"
# ... now what? File is gone!
Copy-Item "file.txt" "file.txt.backup"  # ❌ Can't backup deleted file!
```

**Why Wrong**: Source file no longer exists, can't create backup

### Anti-Pattern 2: Overwrite Before Backup

```powershell
# ❌ WRONG - Original content lost!
$newContent | Out-File "file.txt" -Force
# ... oops, original is gone
Copy-Item "file.txt" "file.txt.backup"  # ❌ Backing up NEW content, not original!
```

**Why Wrong**: Backup captures new content, original lost forever

### Anti-Pattern 3: No Verification

```powershell
# ❌ WRONG - No way to know if it worked!
Copy-Item "session_log.md" "archive/session_2026_02.md"
Remove-Item "session_log.md"
# ... did the copy work? Who knows! Original is gone!
```

**Why Wrong**: If copy failed, both files are lost

### Anti-Pattern 4: Assume Success

```powershell
# ❌ WRONG - PowerShell commands can fail silently!
Copy-Item "file.txt" "backup.txt"  # Might fail due to permissions
Remove-Item "file.txt"              # Now original is gone!
```

**Why Wrong**: Commands can fail, always verify

______________________________________________________________________

## 🛡️ SAFETY CHECKLIST (Mandatory Before File Operations)

**Before ANY destructive file operation (delete, overwrite, move):**

- [ ] **Backup created?** - Timestamped copy exists
- [ ] **Backup verified?** - File exists, size matches, content correct
- [ ] **Rollback plan ready?** - Know how to restore from backup
- [ ] **Can operation be undone?** - If not, extra verification needed
- [ ] **What happens if step N fails?** - Think through failure scenarios
- [ ] **Order validated?** - Each step can succeed after previous step

**File Replacement Specific**:

- [ ] Backup created with timestamp (prevents accidental overwrite)
- [ ] Original file still exists (don't delete until replacement verified)
- [ ] New content ready and validated
- [ ] Replacement performed (Out-File -Force)
- [ ] Verification: new file exists and has expected content
- [ ] Only then: delete backup (optional, keep for safety)

**Archive/Move Specific**:

- [ ] Source file exists
- [ ] Destination directory exists (create if needed)
- [ ] Copy performed (not move!)
- [ ] Verification: archive exists, size matches source
- [ ] Only then: delete source (if needed)

______________________________________________________________________

## 📚 GENERAL PRINCIPLES

### 1. Order Matters

```
❌ WRONG: Destructive → Safety → Verification
✅ CORRECT: Safety → Verification → Destructive
```

### 2. Copy Before Delete

```
❌ WRONG: Delete original, then archive
✅ CORRECT: Copy to archive, verify, then delete original
```

### 3. Verify Before Commit

```
❌ WRONG: Assume operation succeeded
✅ CORRECT: Test-Path, check file size, read content
```

### 4. Keep Backups Until Certain

```
❌ WRONG: Delete backup immediately after replacement
✅ CORRECT: Keep backup until new file verified, or forever
```

### 5. Timestamped Backups

```
❌ WRONG: file.txt.backup (gets overwritten on retry)
✅ CORRECT: file.txt.backup.20260211_160537 (unique, preserves history)
```

### 6. Think Through Failures

```
Before each step, ask:
- "What if this step fails?"
- "Can I recover from this point?"
- "Do I have everything needed to restore?"
```

______________________________________________________________________

## 🧪 VALIDATION TECHNIQUES

### PowerShell File Verification

```powershell
# Check file exists
if (Test-Path "file.txt") {
    Write-Host "✅ File exists"
} else {
    Write-Error "❌ File not found"
}

# Check file size
$size = (Get-Item "file.txt").Length
Write-Host "File size: $size bytes"

# Check line count
$lines = (Get-Content "file.txt").Count
Write-Host "Line count: $lines"

# Compare two files
$original = Get-FileHash "file.txt"
$backup = Get-FileHash "file.txt.backup"
if ($original.Hash -eq $backup.Hash) {
    Write-Host "✅ Files are identical"
} else {
    Write-Warning "⚠️ Files differ!"
}
```

### Bash File Verification

```bash
# Check file exists
if [ -f "file.txt" ]; then
    echo "✅ File exists"
else
    echo "❌ File not found"
fi

# Check file size
size=$(stat -f%z "file.txt" 2>/dev/null || stat -c%s "file.txt")
echo "File size: $size bytes"

# Check line count
lines=$(wc -l < "file.txt")
echo "Line count: $lines"

# Compare two files
if diff -q "file.txt" "file.txt.backup" > /dev/null; then
    echo "✅ Files are identical"
else
    echo "⚠️ Files differ!"
fi
```

______________________________________________________________________

## 📋 DECISION TREE: Which Pattern to Use?

```
Are you modifying an existing file?
├─ Yes → Pattern 1: Create backup → Modify → Verify → (Delete backup)
└─ No
   ├─ Moving/archiving file?
   │  └─ Yes → Pattern 2: Copy → Verify → (Delete original)
   └─ Extracting/splitting file?
      └─ Yes → Pattern 3: Backup → Extract to new → Verify → Modify original → Verify
```

______________________________________________________________________

## 🎓 LESSONS LEARNED

**For AI Agents**:

1. ✅ **Always backup before modifying** - No exceptions
1. ✅ **Verify at each step** - Don't assume success
1. ✅ **Think through order** - Can step N succeed after step N-1?
1. ✅ **Ask if uncertain** - "Should I create backup first?" Better safe than sorry
1. ✅ **Timestamped backups** - Prevents overwriting on retry

**For Humans**:

1. ✅ **Review AI's file operation plan** - Check for backup-before-delete pattern
1. ✅ **Stop if order looks wrong** - Destructive operations should be LAST
1. ✅ **Verify AI understands dependencies** - "Backup requires source file to exist"
1. ✅ **Keep backups for a while** - Disk space is cheap, data recovery is expensive

**Critical Pattern**:

```
❌ WRONG: Plan destructive operation first
✅ CORRECT: Plan safety measures first, then destructive operation

❌ WRONG: Delete → Backup (impossible!)
✅ CORRECT: Backup → Verify → Delete (safe!)
```

______________________________________________________________________

## 🔗 RELATED PATTERNS

- **Session Log Compression**: `SESSION_LOG_COMPRESSION_WORKFLOW.md`
- **Git Safety**: Always commit before major file operations
- **Database Migrations**: Backup before schema changes
- **Deployment**: Blue-green deployment (old version stays until new verified)

______________________________________________________________________

## 📊 SUMMARY

**The One Rule**:

> **Create safety net BEFORE taking any risk.**

**Backup → Verify → Modify → Verify → (Optionally Delete Backup)**

Never reverse this order. Your data will thank you.

______________________________________________________________________

**Last Updated**: February 11, 2026\
**Version**: 1.0.0\
**Applies To**: All file operations in AI-assisted development
