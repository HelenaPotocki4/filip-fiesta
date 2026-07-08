# Session Log Compression - Quick Reference

**Doc Type**: Knowledge

## Overview

Keep SESSION_LOG.md manageable by archiving old sessions.

## Quick Commands

```bash
# Preview changes (recommended first)
python .github/scripts/compress_session_log.py --dry-run

# Interactive compression
python .github/scripts/compress_session_log.py

# Keep more sessions
python .github/scripts/compress_session_log.py --keep-sessions 10

# Automated (CI/CD)
python .github/scripts/compress_session_log.py --force --keep-sessions 5
```

## How It Works

### Before Compression

```text
SESSION_LOG.md (1,200 lines)
├── Current Project State
├── Session 1 (oldest)
├── Session 2
├── Session 3
├── Session 4
├── Session 5
├── Session 6
├── Session 7
├── Session 8
├── Session 9
├── Session 10
├── Session 11
└── Session 12 (newest)
```

### After Compression (keep last 5)

```text
SESSION_LOG.md (500 lines)
├── 📚 Link to Archive
├── Current Project State
├── Session 8
├── Session 9
├── Session 10
├── Session 11
└── Session 12 (newest)

docs/session-archive/
├── INDEX.md (searchable)
├── 2026/
│   └── SESSION_2026_01.md
│       ├── Session 1
│       ├── Session 2
│       ├── Session 3
│       ├── Session 4
│       ├── Session 5
│       ├── Session 6
│       └── Session 7
```

## Archive Structure

```text
docs/session-archive/
├── INDEX.md                      # Searchable index
│   ├── Search by Date
│   ├── Search by Topic
│   └── Statistics
├── 2026/
│   ├── SESSION_2026_01.md       # January 2026
│   ├── SESSION_2026_02.md       # February 2026
│   └── ...
└── 2027/
    └── SESSION_2027_01.md
```

## When to Compress

✅ **Compress when**:

- SESSION_LOG.md > 1,000 lines
- More than 15 sessions
- File slow to open
- Monthly maintenance

❌ **Don't compress if**:

- < 10 sessions total
- All sessions < 1 month old
- Actively referencing recent sessions

## Searching Archives

### Method 1: Browse Index

```bash
# Open archive index
cat docs/session-archive/INDEX.md
```

### Method 2: Command-line Search

```bash
# Find all sessions about "database"
grep -r "database" docs/session-archive/

# Find January 2026 sessions
cat docs/session-archive/2026/SESSION_2026_01.md
```

### Method 3: GitHub Search

Search: `path:docs/session-archive/ your-search-term`

## GitHub Workflow

**Automated monthly compression**:

- Runs 1st day of each month at midnight UTC
- Keeps last 5 sessions
- Commits and pushes automatically

**Manual trigger**:

1. Go to **Actions** tab
1. Select **Compress Session Log**
1. Click **Run workflow**
1. Configure options (keep_sessions, dry_run)

## Rollback

```bash
# From backup
cp SESSION_LOG.md.backup SESSION_LOG.md
rm -rf docs/session-archive/

# From Git
git revert HEAD
# or
git checkout SESSION_LOG.md
git clean -fd docs/session-archive/
```

## Safety Features

✅ Automatic backup before compression\
✅ Dry-run mode to preview\
✅ No data loss (archives everything)\
✅ Git-friendly (easy rollback)\
✅ Idempotent (safe to run multiple times)

## Documentation

- **Complete Guide**: [SESSION_LOG_MANAGEMENT.md](../SESSION_LOG_MANAGEMENT.md)
- **Specification**: [../specs/archive/FEATURE_SESSION_LOG_COMPRESSION_SPEC_IMPLEMENTED_2026-01-24.md](../specs/archive/FEATURE_SESSION_LOG_COMPRESSION_SPEC_IMPLEMENTED_2026-01-24.md)
- **Script Docs**: [../../.github/scripts/README.md](../../.github/scripts/README.md)

## Example Output

```text
======================================================================
SESSION LOG COMPRESSION TOOL
======================================================================

📖 Reading SESSION_LOG.md...
   Found 12 sessions

📊 COMPRESSION SUMMARY
   Keep recent sessions: 5
   Archive old sessions: 7

✅ Sessions to KEEP: [5 most recent]
📦 Sessions to ARCHIVE: [7 oldest]

🔄 Proceed? (y/n): y

💾 Creating backup: SESSION_LOG.md.backup
📦 Creating/updating archive files...
📝 Updating archive index...
✏️  Rewriting SESSION_LOG.md...

======================================================================
COMPRESSION RESULTS
======================================================================
✅ Sessions kept: 5
📦 Sessions archived: 7
📁 Archive files: 1
📄 New size: 450 lines (23,456 bytes)
======================================================================

✅ Compression complete!
```

______________________________________________________________________

**Version**: 1.0.0\
**Last Updated**: January 23, 2026
