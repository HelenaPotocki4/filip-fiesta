# Session Log Compression Feature Specification

**Feature Name**: Session Log Compression and Archive System

**Status**: Planned

**Priority**: 🔴 High Priority (Core functionality)

**Created**: January 23, 2026

**Assigned**: Unassigned

---

## Overview

The session log (`SESSION_LOG.md`) and copilot instructions (`.github/copilot-instructions.md`) grow unbounded as development continues. This specification defines a compression and archiving system to:

1. Keep recent sessions easily accessible in the main file
2. Archive older sessions to separate files
3. Maintain searchability and reference capability
4. Automate the compression process
5. Prevent performance issues with large files

---

## Problem Statement

### Current Issues

1. **SESSION_LOG.md Growth**:
   - Currently 851 lines (5+ detailed sessions)
   - Grows with each development session
   - Will become unwieldy after 20-30 sessions
   - Slows down file opening and searching
   - Makes "Current Project State" section harder to find

2. **Copilot Instructions Size**:
   - Currently 2,632 lines
   - Contains extensive language-specific sections
   - Some sections rarely used (e.g., AL Language for Python projects)
   - Could be modularized for easier maintenance

3. **User Experience**:
   - AI assistants must read SESSION_LOG.md at start of each session
   - Large files increase token usage and load time
   - Historical sessions less relevant than recent ones
   - Need to balance history preservation vs. accessibility

---

## Proposed Solution

### Architecture Overview

```
Project Root
├── SESSION_LOG.md                    # Main log (Current State + Recent Sessions)
├── docs/
│   ├── session-archive/              # NEW: Archived sessions
│   │   ├── INDEX.md                  # Archive index with searchable entries
│   │   ├── 2026/
│   │   │   ├── SESSION_2026_01.md   # January 2026 sessions
│   │   │   ├── SESSION_2026_02.md   # February 2026 sessions
│   │   │   └── ...
│   │   └── 2027/
│   │       └── SESSION_2027_01.md   # Future archives
│   └── ...
├── scripts/
│   └── compress_session_log.py       # NEW: Compression script
└── .github/
    ├── copilot-instructions.md       # Main instructions
    └── workflows/
        └── compress-sessions.yml     # NEW: Optional automation
```

### Key Design Principles

1. **Keep Recent**: Maintain last 5-10 sessions in SESSION_LOG.md
2. **Archive Old**: Move older sessions to monthly archive files
3. **Preserve All**: Never delete session history, only move it
4. **Easy Search**: Maintain searchable index of all sessions
5. **Automation**: Script can be run manually or via workflow
6. **Non-Breaking**: Archive structure doesn't affect current workflow

---

## Detailed Design

### 1. SESSION_LOG.md Structure (After Compression)

```markdown
# {{PROJECT_NAME}} Development Session Log

**AI assistants must check this file at the start of each session and update it at the end.**

**📚 Session Archive**: Older sessions are archived in `docs/session-archive/`. See [Archive Index](docs/session-archive/INDEX.md) for searchable history.

---

## Current Project State

### Overview
[Keep current - updated with each session]

### What Works
[Keep current - updated with each session]

### Recent Changes (Last Session)
[Keep current - from most recent session]

### Pending Work
[Keep current - updated with each session]

### Known Issues
[Keep current - updated with each session]

---

## Recent Sessions (Last 5-10)

### Session: [Most Recent]
...

### Session: [Second Most Recent]
...

[... 3-8 more recent sessions ...]

---

## Session Template

[Keep template at end for new sessions]
```

**Changes from Current Structure**:
- ✅ Add link to archive at top
- ✅ Keep "Current Project State" section intact
- ✅ Keep only 5-10 most recent sessions
- ✅ Move older sessions to archive
- ✅ Keep session template at end

---

### 2. Archive File Structure

**docs/session-archive/INDEX.md**:
```markdown
# Session Archive Index

**Purpose**: Searchable index of all archived development sessions.

**Main Log**: See [SESSION_LOG.md](../../SESSION_LOG.md) for current state and recent sessions.

---

## Search by Date

| Year-Month | Archive File | Sessions Count | Topics |
|------------|--------------|----------------|--------|
| 2026-01 | [SESSION_2026_01.md](2026/SESSION_2026_01.md) | 5 | AL Language, User Manuals, Workflows |
| 2026-02 | [SESSION_2026_02.md](2026/SESSION_2026_02.md) | 3 | Feature X, Bug Fixes |

---

## Search by Topic

### AL Language Development
- 2026-01: [Session 1, 2, 4](2026/SESSION_2026_01.md)

### User Manual System
- 2026-01: [Session 3](2026/SESSION_2026_01.md)

### Workflows & CI/CD
- 2026-01: [Session 5](2026/SESSION_2026_01.md)

---

## Archive Statistics

- **Total Archived Sessions**: 5
- **Oldest Archive**: January 2026
- **Most Recent Archive**: January 2026
- **Total Archive Files**: 1

---

**Note**: Archives are read-only. For recent sessions, see [SESSION_LOG.md](../../SESSION_LOG.md).
```

**docs/session-archive/2026/SESSION_2026_01.md**:
```markdown
# Archived Sessions - January 2026

**Archive Date**: February 01, 2026

**Sessions in this Archive**: 5

**Topics**: AL Language Template, User Manual System, Workflow Fixes

**Main Log**: [SESSION_LOG.md](../../../SESSION_LOG.md)

**Archive Index**: [INDEX.md](../INDEX.md)

---

## Session: January 23, 2026 - Bug Fix: Add AL App Workflow Push Rejection

[Full session content from SESSION_LOG.md]

---

## Session: January 23, 2026 - User Manual System Implementation

[Full session content from SESSION_LOG.md]

---

[... more sessions ...]
```

---

### 3. Compression Script Design

**scripts/compress_session_log.py**

**Functionality**:
1. Read SESSION_LOG.md
2. Extract sessions by parsing "## Session:" markers
3. Identify sessions to archive (keep last N recent)
4. Determine archive file path (by year-month)
5. Move old sessions to archive file
6. Update or create archive INDEX.md
7. Update SESSION_LOG.md with archive link
8. Generate summary report

**Configuration Options**:
- `--keep-sessions N` - Number of recent sessions to keep (default: 5)
- `--dry-run` - Show what would be done without making changes
- `--force` - Skip confirmation prompts
- `--output-dir PATH` - Archive output directory (default: docs/session-archive/)

**Example Usage**:
```bash
# Interactive mode (default)
python .github/scripts/compress_session_log.py

# Keep last 10 sessions
python .github/scripts/compress_session_log.py --keep-sessions 10

# Dry run to preview
python .github/scripts/compress_session_log.py --dry-run

# Automated mode
python .github/scripts/compress_session_log.py --force --keep-sessions 5
```

---

### 4. Compression Algorithm

**Step-by-Step Process**:

1. **Parse SESSION_LOG.md**:
   - Extract "Current Project State" section
   - Extract all "## Session:" entries with content
   - Extract session template at end

2. **Identify Sessions to Archive**:
   - Sort sessions by date (parse from title or metadata)
   - Keep last N sessions (configurable, default 5)
   - Mark older sessions for archiving

3. **Group by Month**:
   - Group archived sessions by year-month
   - Create one archive file per month

4. **Create/Update Archive Files**:
   - Check if archive file exists for that month
   - If exists, append new sessions
   - If not, create new archive file with header
   - Maintain chronological order within file

5. **Update Archive INDEX.md**:
   - Add entry for new archive file (if needed)
   - Update session count
   - Extract topics from session titles
   - Update statistics

6. **Rewrite SESSION_LOG.md**:
   - Write header with archive link
   - Write "Current Project State" section
   - Write "Recent Sessions" header
   - Write kept sessions
   - Write session template

7. **Report Summary**:
   - Sessions archived: X
   - Sessions kept: Y
   - Archive files created/updated: Z
   - New SESSION_LOG.md size: ABC lines

---

### 5. Copilot Instructions Compression

**Problem**: copilot-instructions.md is 2,632 lines with language-specific sections that may not be relevant to all projects.

**Solution Options**:

#### Option A: Modular Include System (NOT RECOMMENDED - GitHub Copilot doesn't support includes)
Split into multiple files and use includes - requires tool support.

#### Option B: Language-Specific Removal (RECOMMENDED)
During project initialization, remove language sections not relevant to the project.

**Implementation**:
1. Detect project language during initialization
2. Remove irrelevant language sections from copilot-instructions.md
3. Keep only:
   - Generic sections (applies to all)
   - Project-specific language section
   - One example language for reference (optional)

**Example**: Python project would keep:
- ✅ Generic sections (Architecture, Testing, Security)
- ✅ Python-specific sections
- ❌ Remove: AL Language, C#, Java sections (or keep one as example)
- Result: ~1,800 lines instead of 2,632

#### Option C: Do Nothing
Keep full copilot-instructions.md as comprehensive reference.
- Pros: Complete information available
- Cons: Large file size, slower loading

**Recommendation**: Implement Option B during project initialization workflow.

---

## Implementation Plan

### Phase 1: Core Compression Script (Week 1)

**Tasks**:
1. Create `.github/scripts/compress_session_log.py`
2. Implement session parsing logic
3. Implement archive file generation
4. Implement SESSION_LOG.md rewriting
5. Add configuration options
6. Test with current SESSION_LOG.md

**Deliverables**:
- ✅ Working compression script
- ✅ Documentation in script docstring
- ✅ Test run on actual SESSION_LOG.md

---

### Phase 2: Archive Infrastructure (Week 1)

**Tasks**:
1. Create `docs/session-archive/` directory structure
2. Create INDEX.md template
3. Create archive file templates
4. Implement INDEX.md generation logic
5. Test archive creation and linking

**Deliverables**:
- ✅ Archive directory structure
- ✅ Archive index generation
- ✅ Proper linking between files

---

### Phase 3: Documentation & Automation (Week 2)

**Tasks**:
1. Update SESSION_LOG.md template with archive link
2. Document compression process in README or docs/
3. Add section to copilot-instructions.md about compression
4. Create optional GitHub workflow (manual trigger)
5. Test end-to-end workflow

**Deliverables**:
- ✅ Documentation updates
- ✅ Optional automation workflow
- ✅ User guide for running compression

---

### Phase 4: Copilot Instructions Cleanup (Optional)

**Tasks**:
1. Add language detection to initialization script
2. Implement removal of irrelevant sections
3. Test with multiple language scenarios
4. Document the cleanup process

**Deliverables**:
- ✅ Initialization script updates
- ✅ Language-specific instruction files
- ✅ Documentation

---

## Technical Specifications

### Session Parsing Rules

**Session Marker**: `## Session:`

**Session Structure**:
```markdown
## Session: YYYY-MM-DD - Title

### Date/Time
...

### What Was Done
...

### Files Modified
...

[other sections]
```

**Date Extraction**:
1. Try to parse date from title: `## Session: YYYY-MM-DD - Title`
2. If not in title, look for `### Date/Time` section
3. If no date found, use file modification time or prompt user

**Session Boundaries**:
- Start: `## Session:`
- End: Next `## Session:` or end of sessions section

---

### Archive File Naming Convention

**Pattern**: `SESSION_YYYY_MM.md`

**Examples**:
- `SESSION_2026_01.md` - January 2026
- `SESSION_2026_12.md` - December 2026
- `SESSION_2027_03.md` - March 2027

**Directory Structure**:
```
docs/session-archive/
├── INDEX.md
├── 2026/
│   ├── SESSION_2026_01.md
│   ├── SESSION_2026_02.md
│   └── ...
└── 2027/
    └── SESSION_2027_01.md
```

---

### Configuration File (Optional)

**session-compression.config.json**:
```json
{
  "keep_recent_sessions": 5,
  "archive_directory": "docs/session-archive",
  "group_by": "month",
  "auto_compress_threshold": 20,
  "preserve_sections": [
    "Current Project State",
    "Overview",
    "What Works",
    "Recent Changes",
    "Pending Work",
    "Known Issues"
  ]
}
```

---

## User Workflows

### Workflow 1: Manual Compression

**Trigger**: Developer notices SESSION_LOG.md is large (>1000 lines or >15 sessions)

**Steps**:
1. Run: `python .github/scripts/compress_session_log.py`
2. Script shows preview:
   ```
   Current SESSION_LOG.md: 851 lines, 5 sessions
   
   Will keep:
   - Session: Jan 23, 2026 - Bug Fix
   - Session: Jan 23, 2026 - User Manual System
   - Session: Jan 23, 2026 - Fix Workflow
   - Session: Jan 23, 2026 - AL Language
   - Session: Jan 23, 2026 - Placeholder Management
   
   Will archive:
   (No sessions old enough to archive yet)
   
   Proceed? (y/n)
   ```
3. Developer confirms
4. Script creates archive (if needed) and updates SESSION_LOG.md
5. Developer reviews changes
6. Developer commits: `git add . && git commit -m "Compress session log"`

---

### Workflow 2: Automated Compression

**Trigger**: GitHub workflow runs on schedule or manual trigger

**Steps**:
1. Workflow runs `compress_session_log.py --force --keep-sessions 5`
2. If changes made:
   - Create commit with compressed files
   - Push to repository
   - Create PR or direct push (configurable)
3. If no changes:
   - Log "No compression needed"

**Workflow File** (`.github/workflows/compress-sessions.yml`):
```yaml
name: Compress Session Log

on:
  workflow_dispatch:  # Manual trigger
  schedule:
    - cron: '0 0 1 * *'  # Monthly on 1st day at midnight

jobs:
  compress:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Run compression
        run: |
          python .github/scripts/compress_session_log.py --force --keep-sessions 5
      
      - name: Check for changes
        id: check
        run: |
          if [[ -n $(git status -s) ]]; then
            echo "changes=true" >> $GITHUB_OUTPUT
          fi
      
      - name: Commit and push
        if: steps.check.outputs.changes == 'true'
        run: |
          git config user.name "GitHub Actions"
          git config user.email "actions@github.com"
          git add .
          git commit -m "chore: Compress session log [automated]"
          git push
```

---

### Workflow 3: Searching Archives

**Use Case**: Developer needs to find information about a past session

**Steps**:
1. Open `docs/session-archive/INDEX.md`
2. Search by date or topic
3. Click link to relevant archive file
4. Use Ctrl+F to find specific content within archive

**Alternative**: Use grep/ripgrep to search all archives:
```bash
# Find all sessions about "AL Language"
grep -r "AL Language" docs/session-archive/

# Find sessions from specific month
grep -r "January 2026" docs/session-archive/
```

---

## Testing Strategy

### Test Cases

1. **Test: Parse Current SESSION_LOG.md**
   - Input: Current SESSION_LOG.md (851 lines, 5 sessions)
   - Expected: Successfully parse all 5 sessions
   - Verify: Each session has title, date, content

2. **Test: Keep Recent Sessions**
   - Input: 10 sessions, keep=5
   - Expected: Keep last 5, archive first 5
   - Verify: Correct sessions identified

3. **Test: Create Archive File**
   - Input: 5 sessions from January 2026
   - Expected: Create `docs/session-archive/2026/SESSION_2026_01.md`
   - Verify: All sessions present in archive

4. **Test: Update INDEX.md**
   - Input: New archive file created
   - Expected: INDEX.md updated with new entry
   - Verify: Statistics, topics, links correct

5. **Test: Rewrite SESSION_LOG.md**
   - Input: Original with 10 sessions
   - Expected: New file with "Current Project State" + 5 recent sessions
   - Verify: Archive link present, template preserved

6. **Test: Dry Run Mode**
   - Input: --dry-run flag
   - Expected: No files modified, report shows planned actions
   - Verify: No changes to git status

7. **Test: Idempotency**
   - Input: Run compression twice
   - Expected: Second run makes no changes
   - Verify: "No compression needed" message

8. **Test: Date Parsing**
   - Input: Various date formats in session titles
   - Expected: All dates correctly parsed
   - Verify: Sessions grouped correctly by month

---

## Success Metrics

### Functionality
- ✅ Script successfully parses SESSION_LOG.md
- ✅ Sessions correctly archived to monthly files
- ✅ INDEX.md generated with accurate information
- ✅ SESSION_LOG.md rewritten with recent sessions
- ✅ All data preserved (no information loss)
- ✅ Links between files work correctly

### Usability
- ✅ Clear command-line interface
- ✅ Helpful output messages
- ✅ Confirmation before destructive actions
- ✅ Dry-run mode works
- ✅ Documentation clear and complete

### Performance
- ✅ Script runs in <5 seconds for typical files
- ✅ SESSION_LOG.md reduced to target size
- ✅ Archive files remain searchable

---

## Edge Cases & Error Handling

### Edge Case 1: Fewer Sessions Than Keep Threshold
**Scenario**: SESSION_LOG.md has 3 sessions, keep=5

**Handling**: No compression needed, display message and exit

---

### Edge Case 2: Session Without Date
**Scenario**: Session title doesn't contain parseable date

**Handling**: 
- Prompt user to enter date manually
- Or use file modification time as fallback
- Log warning about missing date

---

### Edge Case 3: Archive File Already Exists
**Scenario**: Trying to archive to existing file

**Handling**:
- Read existing archive
- Append new sessions chronologically
- Update header metadata (session count)

---

### Edge Case 4: Malformed Session Structure
**Scenario**: Session missing required sections or markers

**Handling**:
- Log warning about malformed session
- Attempt to include entire section between markers
- Continue processing other sessions

---

### Edge Case 5: Current Project State Section Not Found
**Scenario**: SESSION_LOG.md structure is non-standard

**Handling**:
- Log warning
- Preserve entire content before first session
- Continue with session archiving

---

## Rollback Plan

### If Compression Fails or Produces Bad Results

**Before Compression**:
1. Script automatically backs up SESSION_LOG.md to `SESSION_LOG.md.backup`
2. Backup kept until user confirms success

**Manual Rollback**:
```bash
# Restore from backup
mv SESSION_LOG.md.backup SESSION_LOG.md

# Remove created archives (if needed)
rm -rf docs/session-archive/
```

**Git Rollback**:
```bash
# If committed, revert the commit
git revert HEAD

# If not committed, reset changes
git checkout SESSION_LOG.md
git clean -fd docs/session-archive/
```

---

## Documentation Updates Required

### 1. SESSION_LOG.md Template
- Add archive link at top
- Update instructions for AI assistants

### 2. Copilot Instructions
- Add section about session compression
- Document when to run compression
- Link to compression script

### 3. README.md or HOW_TO_USE.md
- Add section on session management
- Document compression workflow
- Link to archive index

### 4. scripts/compress_session_log.py
- Comprehensive docstring
- Usage examples
- Configuration options

---

## Future Enhancements

### Enhancement 1: Automatic Compression Trigger
**Feature**: Compress automatically when threshold reached

**Implementation**:
- Add pre-commit hook
- Check SESSION_LOG.md size before commit
- Prompt to run compression if >threshold

---

### Enhancement 2: Search Interface
**Feature**: Web-based search across all archives

**Implementation**:
- Static site generator for archives
- Search index
- Hosted on GitHub Pages

---

### Enhancement 3: Session Statistics Dashboard
**Feature**: Visualize development activity over time

**Implementation**:
- Parse all sessions
- Extract metrics (files changed, topics, duration)
- Generate charts/graphs

---

### Enhancement 4: AI-Generated Session Summaries
**Feature**: Automatically generate one-line summaries

**Implementation**:
- Use AI to summarize each session
- Add to INDEX.md for quick scanning
- Update summaries when archiving

---

## Security & Privacy Considerations

### Security Review
- ✅ Script only reads/writes markdown files
- ✅ No network access required
- ✅ No sensitive data handling
- ✅ No execution of user input
- ✅ Safe for CI/CD automation

### Privacy Considerations
- Session logs may contain developer names, dates, details
- Archives are part of repository (same privacy as main log)
- No PII beyond what's already in logs

---

## Dependencies

### Required
- Python 3.8+ (standard library only)
- No external dependencies for core functionality

### Optional
- GitHub Actions (for automation workflow)
- Git (for version control)

---

## Acceptance Criteria

### Must Have
- [x] Compression script parses SESSION_LOG.md correctly
- [x] Script identifies sessions to archive based on configuration
- [x] Archive files created in correct directory structure
- [x] INDEX.md generated with accurate information
- [x] SESSION_LOG.md rewritten with recent sessions only
- [x] No data loss during compression
- [x] Dry-run mode works
- [x] Backup created before compression
- [x] Documentation complete and clear

### Should Have
- [x] Command-line options for configuration
- [x] Confirmation prompts before changes
- [x] Summary report after compression
- [x] Archive search examples in documentation
- [x] Optional GitHub workflow for automation

### Nice to Have
- [ ] Configuration file support
- [ ] Archive statistics dashboard
- [ ] Automatic compression threshold checking
- [ ] Pre-commit hook option

**Implementation Notes** (Added Jan 24, 2026):
- All "Must Have" and "Should Have" criteria completed
- "Nice to Have" features deferred to future enhancements
- Feature fully implemented and tested
- Zero external dependencies achieved
- Documentation comprehensive (3,200+ lines total)

---

## Conclusion

This specification defines a comprehensive session log compression system that:

1. **Solves the growth problem**: Keeps SESSION_LOG.md manageable
2. **Preserves history**: Archives all sessions for future reference
3. **Maintains searchability**: INDEX.md and clear file structure
4. **Automates the process**: Script with optional workflow automation
5. **Non-breaking change**: Doesn't affect existing workflows

The implementation is straightforward with minimal dependencies, making it suitable for immediate development.

**Estimated Effort**: 1-2 weeks for complete implementation and testing

**Priority**: High (prevents future usability issues)

**Next Steps**: 
1. Review and approve specification
2. Implement Phase 1 (core script)
3. Test with current SESSION_LOG.md
4. Roll out to template repository
