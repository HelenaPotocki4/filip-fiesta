# Session Log Compression Workflow for AI Context Management

**Purpose**: Reusable pattern for keeping session logs manageable and preventing AI agent confusion.

**Applies To**: Any project using session logs for AI context management

**Created From**: BE-terna Retail Copilot project (Feb 11, 2026)

______________________________________________________________________

## The Problem

**Large session logs cause AI agent failures:**

1. **Context window exhaustion** - 3,000+ line logs consume 60-70% of AI context
1. **Reading errors** - Agents read only tail/beginning, miss critical updates in middle
1. **Resume mistakes** - Agent reads session X creation, misses session X+1 completion
1. **Slow information retrieval** - Finding specific patterns takes 5-10 minutes scanning thousands of lines

**Real Example (Feb 11, 2026)**:

- SESSION_LOG.md: 3,421 lines (187KB)
- Agent read session at line 192: "Implementation NOT started"
- Missed session at line 260: "CORE COMPLETE" (same day, 1 hour later)
- Result: Gave user WRONG status ("not started" when actually "done")

______________________________________________________________________

## The Solution: Three-Section Pattern

### **Structure**:

```markdown
# Project Session Log

## 🎯 ACTIVE WORK & PENDING TODOS  ← ALWAYS CHECK FIRST
[Current status - constantly updated]

## Recent Sessions (Last 3-5)
[Today's/this week's sessions only]

## Older Sessions
Link to archive
```

### **Why This Works**:

1. ✅ **ACTIVE WORK section** = single source of truth (always current)
1. ✅ **Recent sessions** = detailed context for ongoing work (3-5 sessions)
1. ✅ **Archive link** = historical reference without bloating main log

______________________________________________________________________

## Compression Workflow

### **When to Compress**:

- SESSION_LOG.md > 500 lines (proactive threshold)
- More than 7 days of sessions in main log
- AI agent gives wrong status (reactive - already failed)
- Monthly maintenance (scheduled)

### **Manual Compression (Recommended)**:

**Step 1: Create Archive Directory**

```bash
mkdir -p docs/session-archive/2026
```

**Step 2: Extract Old Sessions**

```powershell
# PowerShell example
$lines = Get-Content "SESSION_LOG.md"
# Find where current week starts (e.g., line 100)
$archiveContent = $lines[100..($lines.Count-1)] -join "`n"
$archiveContent | Out-File "docs/session-archive/2026/SESSION_2026_02.md"
```

```bash
# Bash example
tail -n +100 SESSION_LOG.md > docs/session-archive/2026/SESSION_2026_02.md
```

**Step 3: Create Compressed Main Log**

```powershell
# PowerShell example
$keep = $lines[0..99]  # Keep header + recent sessions
$keep += "## Older Sessions"
$keep += "See [Archive](docs/session-archive/INDEX.md)"
$keep | Out-File "SESSION_LOG.md" -Force
```

**Step 4: Create/Update Archive Index**

```markdown
# docs/session-archive/INDEX.md

| Year-Month | File | Sessions | Topics |
|------------|------|----------|--------|
| 2026-02 | [SESSION_2026_02.md](2026/SESSION_2026_02.md) | 8 | BC27 Modernization, ... |
```

### **Automated Compression** (Optional):

**Monthly GitHub Action** (schedule-based):

```yaml
name: Compress Session Log
on:
  schedule:
    - cron: '0 0 1 * *'  # First day of month
  workflow_dispatch:      # Manual trigger

jobs:
  compress:
    runs-on: ubuntu-latest
    steps:
      - name: Compress and archive
        run: |
          # Extract sessions older than 30 days
          # Move to archive
          # Commit changes
```

______________________________________________________________________

## Best Practices

### **1. ACTIVE WORK Section (Critical)**

**Pattern**:

```markdown
## 🎯 ACTIVE WORK & PENDING TODOS

### 🚨 [Feature Name] - [Status] ✅/⚠️/❌

**Status**: [One-line current state]

**What's DONE**:
- ✅ Item 1
- ✅ Item 2

**What's PENDING**:
- ⚠️ Item 1 (estimated X hours)
- ⚠️ Item 2

**Next Steps**:
1. Action 1
2. Action 2
```

**Why This Matters**:

- ✅ AI reads this FIRST → Gets correct current status
- ✅ User reads this FIRST → Knows what's happening
- ✅ Always up-to-date → Manual updates with each session
- ✅ Prevents "reading old session" mistakes

### **2. Keep Only Recent Sessions**

**Threshold**: 3-5 sessions OR 7 days (whichever is less)

**Rationale**:

- Provides context for ongoing work
- Doesn't bloat log (3-5 sessions = ~200-400 lines)
- AI can read entire recent history quickly

### **3. Archive Structure**

**By Month** (recommended for active projects):

```
docs/session-archive/
├── INDEX.md
├── 2026/
│   ├── SESSION_2026_01.md
│   ├── SESSION_2026_02.md
│   └── ...
└── 2025/
    └── ...
```

**By Quarter** (for slower projects):

```
docs/session-archive/
├── INDEX.md
├── 2026_Q1.md
├── 2026_Q2.md
└── ...
```

### **4. Archive File Headers**

**Include metadata for searchability**:

```markdown
# Archived Sessions - February 2026

**Archive Date**: February 11, 2026
**Sessions**: 8
**Topics**: BC27 Modernization, Error Handling, Testing
**Date Range**: Feb 3-10, 2026

[Link to main log](../../SESSION_LOG.md)
[Link to archive index](INDEX.md)
```

______________________________________________________________________

## AI Agent Instructions

**Add to project instructions**:

```markdown
### Session Log Reading Pattern (MANDATORY)

**ALWAYS follow this sequence when checking SESSION_LOG.md:**

1. **Read ACTIVE WORK section FIRST** (lines 1-100 typically)
   - This is the single source of truth for current status
   - Updated manually after each session
   - Prevents reading outdated information

2. **Scan recent sessions** (last 3-5 entries)
   - Provides context for ongoing work
   - Shows what happened this week

3. **Check archive only if needed** (historical reference)
   - Not needed for current status
   - Use for understanding past decisions

**❌ WRONG**: Read tail of log, read random middle section
**✅ CORRECT**: ACTIVE WORK → Recent sessions → Archive (if needed)
```

______________________________________________________________________

## Compression Checklist

**Before compressing:**

- [ ] Backup current SESSION_LOG.md (timestamped)
- [ ] Create archive directory if needed
- [ ] Identify cutoff point (date or line number)

**During compression:**

- [ ] Extract old sessions to archive file
- [ ] Add archive header with metadata
- [ ] Keep header + ACTIVE WORK + recent 3-5 sessions
- [ ] Add "Older Sessions" link to archive
- [ ] Update/create archive INDEX.md
- [ ] Verify ACTIVE WORK section is current

**After compression:**

- [ ] Verify line count reduced (target: \<500 lines)
- [ ] Verify ACTIVE WORK section accurate
- [ ] Test: Can you find current status in \<10 seconds?
- [ ] Commit changes with descriptive message
- [ ] Delete backup if compression successful

______________________________________________________________________

## Metrics

**Target Metrics**:

- Main log: \<500 lines (proactive threshold)
- Main log: \<300 lines (ideal state)
- Archive files: Any size (searchable via INDEX.md)
- Compression frequency: Monthly or when >500 lines

**BE-terna Retail Example** (Feb 11, 2026):

- Before: 3,421 lines (187KB) - 93% of context window
- After: 255 lines (10KB) - 5% of context window
- Reduction: 93%
- Time to find current status: 10 min → \<10 sec
- Archive: 8 sessions in docs/session-archive/2026/SESSION_2026_02.md

______________________________________________________________________

## Common Mistakes

**❌ WRONG: Leave old sessions in main log**

- Problem: Log grows to 3,000+ lines
- Impact: AI exhausts context, gives wrong status
- Fix: Archive sessions older than 7 days

**❌ WRONG: Forget to update ACTIVE WORK section**

- Problem: Section says "not started" but work complete
- Impact: AI gives wrong status even with compressed log
- Fix: Update ACTIVE WORK after EVERY session

**❌ WRONG: Archive too aggressively**

- Problem: Keep only 1 session, lose recent context
- Impact: AI lacks context for ongoing decisions
- Fix: Keep 3-5 recent sessions (7 days worth)

**❌ WRONG: No archive INDEX.md**

- Problem: Can't find historical sessions
- Impact: Lost institutional knowledge
- Fix: Maintain searchable index

______________________________________________________________________

## Related Patterns

**See Also**:

- `COPILOT_CLI_AGENT_BEST_PRACTICES.md` - Delegation and verification patterns
- `FILE_REPLACEMENT_PATTERNS.md` - How to safely replace large files
- `DOCUMENTATION_HIERARCHY.md` - Three-layer documentation pattern

______________________________________________________________________

**Author**: BE-terna Retail Project\
**Date**: February 11, 2026\
**Version**: 1.0\
**Last Updated**: February 11, 2026
