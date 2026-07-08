# Session Log Management

**Managing Session History and Archives**

This document explains how to manage the `SESSION_LOG.md` file and archive old sessions to prevent unbounded growth.

______________________________________________________________________

## Overview

The `SESSION_LOG.md` file tracks all development sessions for your project. Over time, this file grows with each session and can become:

- Large and slow to load
- Difficult to navigate
- Inefficient for AI assistants to read

The **Session Log Compression** system solves this by:

- Keeping recent sessions in `SESSION_LOG.md`
- Archiving older sessions to `docs/session-archive/`
- Maintaining a searchable index of all sessions
- Preserving all history without data loss

______________________________________________________________________

## When to Compress

### Recommended Triggers

**Compress when**:

- `SESSION_LOG.md` exceeds 1,000 lines
- More than 15 sessions exist in the file
- File becomes noticeably slow to open
- Monthly maintenance (automated workflow available)

**Do NOT compress if**:

- File has fewer than 10 sessions
- You're actively referencing recent sessions
- Sessions are less than 1 month old

______________________________________________________________________

## Manual Compression

### Interactive Mode (Recommended for First Time)

```bash
# Run the compression script
python .github/scripts/compress_session_log.py
```

**What happens**:

1. Script analyzes `SESSION_LOG.md`
1. Shows preview of what will be archived
1. Asks for confirmation
1. Creates backup (`SESSION_LOG.md.backup`)
1. Archives old sessions to `docs/session-archive/`
1. Updates archive index
1. Rewrites `SESSION_LOG.md` with recent sessions
1. Shows summary of changes

**Example output**:

```
======================================================================
SESSION LOG COMPRESSION TOOL
======================================================================

📖 Reading SESSION_LOG.md...
   Found 12 sessions

📊 COMPRESSION SUMMARY
----------------------------------------------------------------------
   Keep recent sessions: 5
   Archive old sessions: 7

✅ Sessions to KEEP:
   - 2026-01-20: Feature X Implementation
   - 2026-01-21: Bug Fix: Workflow Issue
   - 2026-01-22: Documentation Update
   - 2026-01-23: Session Compression Feature
   - 2026-01-23: User Manual System

📦 Sessions to ARCHIVE:
   - 2026-01-10: Project Initialization
   - 2026-01-11: Database Schema Design
   ... (5 more)

🔄 Proceed with compression? (y/n): y

💾 Creating backup: SESSION_LOG.md.backup

📦 Creating/updating archive files...
   Creating new archive: docs/session-archive/2026/SESSION_2026_01.md

📝 Updating archive index...
   Archive index updated: docs/session-archive/INDEX.md

✏️  Rewriting SESSION_LOG.md...

======================================================================
COMPRESSION RESULTS
======================================================================
✅ Sessions kept in SESSION_LOG.md: 5
📦 Sessions archived: 7
📁 Archive files created/updated: 1
📄 New SESSION_LOG.md size: 450 lines (23,456 bytes)
======================================================================

🗑️  Remove backup file? (y/n): y
   Backup removed: SESSION_LOG.md.backup

✅ Compression complete!
```

______________________________________________________________________

### Command-Line Options

```bash
# Keep last 10 sessions (default is 5)
python .github/scripts/compress_session_log.py --keep-sessions 10

# Dry run - preview without making changes
python .github/scripts/compress_session_log.py --dry-run

# Automated mode - skip confirmations (for CI/CD)
python .github/scripts/compress_session_log.py --force --keep-sessions 5

# Custom archive directory
python .github/scripts/compress_session_log.py --output-dir my-custom-archive/

# Get help
python .github/scripts/compress_session_log.py --help
```

______________________________________________________________________

## Automated Compression

### GitHub Workflow

A GitHub workflow is available for automated compression.

**Location**: `.github/workflows/compress-sessions.yml`

#### Scheduled Compression (Monthly)

The workflow runs automatically on the 1st day of each month at midnight UTC.

**What it does**:

1. Runs compression script with `--force` flag
1. Keeps last 5 sessions in `SESSION_LOG.md`
1. Commits and pushes changes automatically
1. Creates archive files if needed

**To disable automatic compression**:

- Remove or comment out the `schedule:` section in the workflow file

#### Manual Trigger

You can manually trigger compression from GitHub Actions:

1. Go to your repository on GitHub
1. Click **Actions** tab
1. Select **Compress Session Log** workflow
1. Click **Run workflow** button
1. Configure options:
   - **Number of sessions to keep** (default: 5)
   - **Dry run** (checkbox to preview without changes)
1. Click **Run workflow**

**Options**:

- **keep_sessions**: How many recent sessions to keep (default: 5)
- **dry_run**: Check to preview without making changes

______________________________________________________________________

## Archive Structure

### Directory Layout

```
docs/session-archive/
├── INDEX.md                      # Searchable index
├── 2026/
│   ├── SESSION_2026_01.md       # January 2026 sessions
│   ├── SESSION_2026_02.md       # February 2026 sessions
│   └── ...
└── 2027/
    └── SESSION_2027_01.md       # Future archives
```

### Archive Index (INDEX.md)

The index provides:

- **Search by Date**: Table with links to archive files
- **Search by Topic**: Sessions grouped by topic
- **Statistics**: Total sessions, archive files, dates

**Example**:

```markdown
## Search by Date

| Year-Month | Archive File | Sessions Count | Topics |
|------------|--------------|----------------|--------|
| 2026-01 | [SESSION_2026_01.md](2026/SESSION_2026_01.md) | 7 | Init, Database, Features |
| 2025-12 | [SESSION_2025_12.md](2025/SESSION_2025_12.md) | 5 | Testing, Docs |
```

### Archive Files

Each archive file contains:

- **Header**: Metadata (date, topics, session count)
- **Sessions**: Full content of archived sessions
- **Links**: Back to main log and index

**Example**: `docs/session-archive/2026/SESSION_2026_01.md`

```markdown
# Archived Sessions - January 2026

**Archive Date**: February 01, 2026
**Sessions in this Archive**: 7
**Topics**: Project Init, Database Design, Feature X...

---

## Session: January 10, 2026 - Project Initialization

[Full session content]

---

## Session: January 11, 2026 - Database Schema Design

[Full session content]

...
```

______________________________________________________________________

## Searching Archives

### Method 1: Browse Archive Index

1. Open `docs/session-archive/INDEX.md`
1. Find the month you're looking for
1. Click link to archive file
1. Use Ctrl+F to search within the file

### Method 2: Command-Line Search

```bash
# Find all sessions about "database"
grep -r "database" docs/session-archive/

# Find sessions from January 2026
grep -r "January 2026" docs/session-archive/

# Search with context lines
grep -r -A 5 -B 5 "Feature X" docs/session-archive/

# Search specific file
grep "Bug Fix" docs/session-archive/2026/SESSION_2026_01.md
```

### Method 3: GitHub Search

1. Use GitHub's search bar
1. Search: `path:docs/session-archive/ your-search-term`
1. Filter by date or file

______________________________________________________________________

## Rollback / Restore

### If Compression Goes Wrong

**Before running compression**, a backup is automatically created: `SESSION_LOG.md.backup`

#### Restore from Backup

```bash
# Copy backup back to main file
cp SESSION_LOG.md.backup SESSION_LOG.md

# Remove created archives (if needed)
rm -rf docs/session-archive/

# Commit the restore
git add SESSION_LOG.md docs/
git commit -m "Restore SESSION_LOG.md from backup"
```

#### Restore from Git

```bash
# If you committed the compression
git revert HEAD

# If you haven't committed yet
git checkout SESSION_LOG.md
git clean -fd docs/session-archive/
```

______________________________________________________________________

## Best Practices

### For Developers

1. **Regular Compression**: Compress monthly or when file exceeds 1,000 lines
1. **Review Before Commit**: Check that archives are created correctly
1. **Keep Recent Work**: Don't archive sessions from the last 2 weeks
1. **Backup First**: Script does this automatically, but verify before committing
1. **Test Dry Run**: Use `--dry-run` first to preview changes

### For AI Assistants

1. **Check Archive Link**: `SESSION_LOG.md` will have a link to archives
1. **Recent Sessions**: Read recent sessions from main file as usual
1. **Historical Context**: If needed, follow links to archives
1. **After Compression**: Update session log normally - script handles future compressions

### For Teams

1. **Coordinate Compression**: Don't compress while others are actively committing
1. **Communicate**: Notify team before running automated compression
1. **Archive Policy**: Agree on how many sessions to keep (5-10 recommended)
1. **Review Archives**: Periodically check that archives are complete

______________________________________________________________________

## Troubleshooting

### Problem: Script says "No sessions found"

**Cause**: `SESSION_LOG.md` doesn't have sessions formatted correctly

**Solution**:

- Check that sessions start with `## Session:`
- Verify file structure matches template

### Problem: Sessions have "No date"

**Cause**: Session titles don't contain parseable dates

**Solution**:

- Use format: `## Session: January 23, 2026 - Title`
- Or ISO format: `## Session: 2026-01-23 - Title`
- Script will prompt for manual date entry

### Problem: Archive links broken

**Cause**: Files moved or repository structure changed

**Solution**:

- Check that archive files are in `docs/session-archive/`
- Verify links in INDEX.md point to correct locations
- Re-run compression to regenerate index

### Problem: Compression failed mid-way

**Cause**: Error during file writing or Git operation

**Solution**:

- Restore from backup: `cp SESSION_LOG.md.backup SESSION_LOG.md`
- Check error message
- Report issue if persistent

______________________________________________________________________

## Configuration

### Default Settings

- **Keep sessions**: 5 most recent
- **Archive directory**: `docs/session-archive/`
- **Grouping**: By month (YYYY_MM)
- **Backup**: Automatic before compression

### Customizing

Edit script constants if needed (advanced users):

```python
# In .github/scripts/compress_session_log.py
DEFAULT_KEEP_SESSIONS = 5
DEFAULT_ARCHIVE_DIR = "docs/session-archive"
```

Or use command-line options:

```bash
python .github/scripts/compress_session_log.py \
  --keep-sessions 10 \
  --output-dir custom-archive/
```

______________________________________________________________________

## FAQ

### Q: Will compression delete my session history?

**A**: No. All sessions are preserved in archive files. Compression only moves them from `SESSION_LOG.md` to `docs/session-archive/`.

### Q: How often should I compress?

**A**: Monthly is recommended, or when `SESSION_LOG.md` exceeds 1,000 lines or 15 sessions.

### Q: Can I customize how many sessions to keep?

**A**: Yes. Use `--keep-sessions N` flag. Recommended: 5-10 sessions.

### Q: What if I need to reference an old session?

**A**: Check `docs/session-archive/INDEX.md` to find the archive file, then open it. All content is preserved.

### Q: Can I run compression automatically?

**A**: Yes. The GitHub workflow runs monthly. You can also trigger it manually from Actions tab.

### Q: Is this safe to run on production?

**A**: Yes. The script creates a backup first and only modifies markdown files. Use `--dry-run` to preview first.

### Q: What about copilot-instructions.md?

**A**: That file doesn't need compression regularly. Consider removing language-specific sections not relevant to your project during initialization.

______________________________________________________________________

## Support

**Issues or Questions?**

- Check existing issues in repository
- Review the specification: `docs/specs/archive/FEATURE_SESSION_LOG_COMPRESSION_SPEC_IMPLEMENTED_2026-01-24.md`
- Create a new issue with details and error messages

**Script Location**: `.github/scripts/compress_session_log.py`

**Workflow Location**: `.github/workflows/compress-sessions.yml`

**Archive Location**: `docs/session-archive/`

______________________________________________________________________

**Last Updated**: January 23, 2026

**Related Documentation**:

- [SESSION_LOG.md Template](../SESSION_LOG.md)
- [Compression Specification](specs/archive/FEATURE_SESSION_LOG_COMPRESSION_SPEC_IMPLEMENTED_2026-01-24.md)
- [Archive Index](session-archive/INDEX.md) (created after first compression)
