# Repository Initialization Scripts

This directory contains scripts for initializing a new project from this template.

---

## Scripts Overview

### `update_template_config.py` ⭐ NEW

**Recommended approach** for template configuration management.

Python script for managing the template configuration JSON file (`.github/template-config.json`). This solves the GitHub Actions security restriction where workflows created by `GITHUB_TOKEN` won't automatically execute.

**Features**:
- ✅ Updates configuration instead of modifying workflow files
- 🔒 No `workflows: write` permission needed
- 📦 Centralized configuration in JSON file
- 🔍 Query configuration values
- ✅ Mark template as initialized

**Usage**:

```bash
# Update configuration (used by workflows)
python scripts/update_template_config.py \
  --project-name "MyProject" \
  --author "John Doe" \
  --author-email "john@example.com" \
  --language "Python" \
  --mark-initialized

# Check if template is initialized
python scripts/update_template_config.py --check-initialized

# Get a specific value
python scripts/update_template_config.py --get project.name

# Display entire configuration
python scripts/update_template_config.py --display
```

**Why use this instead of direct placeholder replacement?**

GitHub Actions workflows cannot create and automatically execute new workflows. When a workflow modifies `.github/workflows/*.yml` files, those changes won't take effect until:
- Manual trigger (`workflow_dispatch`)
- Human-approved PR merge  
- Commit using a PAT with `workflow` scope

This script updates a JSON configuration file instead, which:
- ✅ Works with default `GITHUB_TOKEN`
- ✅ Doesn't require `workflows: write` permission
- ✅ Allows workflows to continue functioning
- ✅ Provides centralized configuration

**See also**: `docs/TEMPLATE_CONFIG_SYSTEM.md` for complete documentation.

---

### `initialize_project.py`

Python script for interactive or automated placeholder replacement.

**Features**:
- 🎯 Interactive mode - Guides you through all options
- 💾 Config file support - Save/reuse configurations
- 🔍 Dry-run mode - Preview changes without applying
- 📝 Comprehensive - Handles all 35+ placeholders
- 🌍 Language-aware - Provides appropriate defaults per language

**Usage**:

```bash
# Interactive mode (asks for each value)
python scripts/initialize_project.py

# Using a config file
python scripts/initialize_project.py --config my-config.yml

# Preview without changes (dry-run)
python scripts/initialize_project.py --dry-run

# Create example config file
python scripts/initialize_project.py --create-config example-config.yml
```

**Example Config File** (`my-config.yml`):

```yaml
replacements:
  '{{PROJECT_NAME}}': 'TaskMaster'
  '{{PROJECT_DESCRIPTION}}': 'A task management application'
  '{{AUTHOR}}': 'John Doe'
  '{{AUTHOR_EMAIL}}': 'john@example.com'
  '{{GITHUB_USERNAME}}': 'johndoe'
  '{{PROGRAMMING_LANGUAGE}}': 'Python'
  '{{TECH_STACK}}': 'PyQt6, SQLAlchemy, pytest'
  '{{DATABASE}}': 'SQLite'
  '{{ARCHITECTURE_PATTERN}}': 'Layered Architecture'
  '{{GUI_FRAMEWORK}}': 'PyQt6'
  '{{TEST_FRAMEWORK}}': 'pytest'
  '{{VERSION}}': '0.1.0'
  '{{LICENSE}}': 'MIT'
```

**Dependencies**:
- Python 3.7+
- PyYAML (optional, for config file support)

Install dependencies:
```bash
pip install pyyaml
```

---

### `validate-workflow-permissions.sh`

Shell script for validating GitHub Actions workflow permissions.

**Features**:
- ✅ Checks critical workflows for required `workflows: write` permission
- 🔍 Scans all workflows for proper permissions configuration
- 📝 Validates YAML syntax of all workflow files
- 🚨 Identifies missing permissions that could cause deployment failures

**Usage**:

```bash
# Run validation
./scripts/validate-workflow-permissions.sh

# Expected output if everything is correct:
# ✅ All validations passed!
```

**What it checks**:
1. **Critical workflows** (initialize-repository.yml, add-al-app.yml):
   - Must have `workflows: write` if they modify `.github/workflows/` files
2. **All workflows**:
   - Proper permissions configuration
   - YAML syntax validity
3. **Common errors**:
   - Missing `workflows: write` when workflow modifies workflow files
   - Invalid YAML syntax

**When to run**:
- Before committing workflow changes
- After creating/modifying workflows
- As part of CI/CD validation
- When debugging permission errors

**Exit codes**:
- `0` - All validations passed
- `1` - Validation errors found

---

### Other Scripts

- `build_distribution.py` - Builds language-specific distributions
- `validate_distribution.py` - Validates distribution structure
- `sync_index.sh` - Synchronizes pending-updates index
- `compress_session_log.py` - Compresses old session log entries
- `convert-manual-to-docx.py` - Converts markdown manuals to DOCX format
- `test_template_detection.sh` - Tests template placeholder detection

---

## When to Use Which Method

### Use GitHub Action (Recommended) ⭐
- When you've created a repo from the template on GitHub
- Want automated, reviewable changes via PR
- Prefer web interface over command line
- Want language-specific defaults auto-filled

**Workflow**: Actions → 🚀 Initialize Repository

### Use Python Script
- Working locally before pushing to GitHub
- Want more control over the process
- Need to preview changes before applying
- Want to save/reuse configurations
- Prefer command line interface

**Command**: `python scripts/initialize_project.py`

### Manual Replacement
- Making targeted changes to specific files
- Already familiar with the codebase
- Only updating a few placeholders
- Prefer full manual control

**Tool**: VS Code Find & Replace (Ctrl+Shift+H)

---

## Tips & Tricks

### Interactive Mode Tips

1. **Required fields** - Some fields like PROJECT_NAME are required
2. **Defaults** - Press Enter to accept the default value shown in brackets
3. **Skip optional** - Press Enter to skip optional fields
4. **Review before confirm** - Script shows all values before applying

### Config File Tips

1. **Create example first** - Use `--create-config` to get a template
2. **Save for reuse** - Store config files for similar projects
3. **Version control** - Don't commit config with sensitive data
4. **Override selectively** - Only include placeholders you want to change

### Dry-Run Tips

1. **Always dry-run first** - Preview changes before applying
2. **Check file count** - Verify it finds expected number of files (~40-60)
3. **Spot check** - Review a few key files in the output
4. **Then run for real** - Remove `--dry-run` flag to apply changes

---

## Troubleshooting

### Issue: "PyYAML is required"

**Solution**: Install PyYAML
```bash
pip install pyyaml
```

Or use interactive mode instead (doesn't require PyYAML):
```bash
python scripts/initialize_project.py
```

### Issue: No files found with placeholders

**Solution**: 
- Make sure you're running from the project root
- Check that template files haven't already been initialized
- Use `--project-dir` to specify directory

### Issue: Script modifies unexpected files

**Solution**: Use `--dry-run` first to preview changes
```bash
python scripts/initialize_project.py --dry-run
```

### Issue: Some placeholders not replaced

**Solution**: 
- Check the config file has correct placeholder syntax: `'{{PLACEHOLDER}}'`
- Verify file extensions are in the search list (line ~196 in script)
- Some placeholders might be in binary or excluded files

---

## Advanced Usage

### Custom File Extensions

Edit `initialize_project.py` line ~196 to add more file types:

```python
text_extensions = {
    '.md', '.py', '.txt', '.yml', '.yaml', 
    '.json', '.sh', '.ps1', '.html', '.css',
    '.js', '.ts', '.cs', '.go', '.al',
    # Add your custom extensions here
    '.jsx', '.tsx', '.vue', '.php'
}
```

### Skip Certain Directories

Edit `initialize_project.py` line ~201 to skip directories:

```python
skip_dirs = {
    '.git', '__pycache__', 'node_modules', 
    'venv', '.vscode',
    # Add directories to skip here
    'dist', 'build', '.backup'
}
```

### Batch Processing

Initialize multiple projects using a loop:

```bash
for project in project1 project2 project3; do
  cp -r template $project
  cd $project
  python ../scripts/initialize_project.py --config ../configs/$project.yml
  cd ..
done
```

---

## Security Notes

⚠️ **Config Files**:
- Don't commit config files with sensitive data to git
- Add `*-config.yml` to `.gitignore` if needed
- Use environment variables for secrets

⚠️ **Backups**:
- Script modifies files in-place
- Create backups before running (or use dry-run first)
- GitHub workflow creates automatic backups in `.backup/`

---

## See Also

- **GitHub Workflow**: `.github/workflows/initialize-repository.yml`
- **Documentation**: `QUICK_START.md`
- **Test Scenarios**: `docs/test-scenarios/TEST_SCENARIO_REPOSITORY_INITIALIZATION.md`
- **Placeholder Reference**: `docs/PLACEHOLDER_REFERENCE.md`
- **Language-Specific Handling**: `docs/LANGUAGE_SPECIFIC_PLACEHOLDERS.md`

---

## 📄 convert-manual-to-docx.py

Convert Markdown user manuals to professional DOCX format for customer distribution.

### Purpose
- Convert `.md` manuals to `.docx` format
- Apply professional templates with branding
- Support multi-language translation
- Generate customer-ready documentation
- Support both modular and comprehensive manuals

### Manual Types

**Modular Manuals** (Per Feature/Module):
- One manual per feature or module
- Smaller, focused documentation
- Easy to maintain and update
- Example: `USER_MANUAL_LOGIN.md`, `USER_MANUAL_REPORTS.md`

**Comprehensive Manuals** (Full Application):
- Single manual covering entire application
- Complete documentation in one place
- Generated by merging modular manuals
- Example: `USER_MANUAL_COMPLETE.md`

### Requirements

**System Dependencies**:
```bash
# Install pandoc
# Ubuntu/Debian:
sudo apt-get install pandoc

# macOS:
brew install pandoc

# Windows:
# Download from https://pandoc.org/installing.html
```

**Python Dependencies**:
```bash
# Required
pip install python-docx

# Optional (for translation)
pip install deep-translator
```

### Usage

**Check Dependencies**:
```bash
python scripts/convert-manual-to-docx.py --check-only
```

**Basic Conversion** (Modular Manual):
```bash
python scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_LOGIN.md \
  --output docs/manuals/USER_MANUAL_LOGIN.docx
```

**With Template**:
```bash
python scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_LOGIN.md \
  --output docs/manuals/USER_MANUAL_LOGIN.docx \
  --template docs/manual-templates/docx-templates/default-template.docx
```

**With Translation**:
```bash
# Translate to German
python scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_LOGIN.md \
  --output docs/manuals/USER_MANUAL_LOGIN_DE.docx \
  --language de \
  --translate
```

### Command-Line Options

| Option | Short | Description | Required |
|--------|-------|-------------|----------|
| `--input` | `-i` | Input Markdown file path | ✅ Yes |
| `--output` | `-o` | Output DOCX file path | ✅ Yes |
| `--template` | `-t` | DOCX template file path | ❌ No |
| `--language` | `-l` | Target language code (default: en) | ❌ No |
| `--translate` | | Translate before conversion | ❌ No |
| `--check-only` | | Only check dependencies | ❌ No |

### Supported Languages

Translation codes (ISO 639-1):
- `en` - English (default)
- `de` - German
- `fr` - French
- `es` - Spanish
- `it` - Italian
- `pt` - Portuguese
- `nl` - Dutch
- `pl` - Polish
- `ru` - Russian
- `zh` - Chinese
- `ja` - Japanese
- `ko` - Korean

### Features

✅ **Automatic Table of Contents**
- Generated from headings (H1, H2, H3)
- Clickable links
- Page numbers

✅ **Template Support**
- Apply company branding
- Professional formatting
- Consistent styles

✅ **Multi-Language**
- Translate content automatically
- Or use pre-translated MD files

✅ **Modular or Comprehensive**
- Convert individual manuals
- Or merge multiple manuals into one

✅ **Preserves Formatting**
- Headings and structure
- Lists (bulleted, numbered)
- Code blocks
- Tables
- Emphasis (bold, italic)

### Output

Generated DOCX files are saved to:
- `docs/manuals/` folder (not tracked in Git by default)
- Or custom location specified in `--output`

File structure:
```
docs/manuals/
├── modular/                          # Per-feature manuals
│   ├── USER_MANUAL_LOGIN.docx
│   ├── USER_MANUAL_REPORTS.docx
│   └── USER_MANUAL_SETTINGS.docx
├── comprehensive/                    # Complete application manuals
│   ├── USER_MANUAL_COMPLETE_EN.docx
│   └── USER_MANUAL_COMPLETE_DE.docx
└── multi-language/                   # Translated versions
    ├── USER_MANUAL_LOGIN_DE.docx
    ├── USER_MANUAL_LOGIN_FR.docx
    └── ...
```

### Creating Comprehensive Manuals

**Approach 1: Merge MD files first, then convert**
```bash
# 1. Combine all modular manuals into one MD file
cat docs/test-scenarios/USER_MANUAL_*.md > USER_MANUAL_COMPLETE.md

# 2. Convert comprehensive manual to DOCX
python scripts/convert-manual-to-docx.py \
  --input USER_MANUAL_COMPLETE.md \
  --output docs/manuals/comprehensive/USER_MANUAL_COMPLETE.docx \
  --template docs/manual-templates/docx-templates/default-template.docx
```

**Approach 2: Use merge script (future)**
```bash
# Merge and convert in one step (to be implemented)
python scripts/merge-manuals-to-docx.py \
  --inputs "docs/test-scenarios/USER_MANUAL_*.md" \
  --output docs/manuals/comprehensive/USER_MANUAL_COMPLETE.docx \
  --template docs/manual-templates/docx-templates/default-template.docx
```

### Troubleshooting

**Error: "pandoc not found"**
- Install pandoc (see Requirements above)
- Ensure pandoc is in your PATH

**Error: "python-docx not found"**
- Run: `pip install python-docx`

**Translation not working**
- Install: `pip install deep-translator`
- Check internet connection (uses Google Translate API)

**Template not applied**
- Verify template file exists
- Check template file is a valid DOCX
- Ensure template path is correct

**Poor translation quality**
- Use manual translation instead
- Create translated MD file first
- Then convert without `--translate` flag

### Examples

**Example 1: Modular Manuals**
```bash
# Convert each feature manual separately
python scripts/convert-manual-to-docx.py \
  -i docs/test-scenarios/USER_MANUAL_LOGIN.md \
  -o docs/manuals/modular/USER_MANUAL_LOGIN.docx \
  -t docs/manual-templates/docx-templates/default-template.docx

python scripts/convert-manual-to-docx.py \
  -i docs/test-scenarios/USER_MANUAL_REPORTS.md \
  -o docs/manuals/modular/USER_MANUAL_REPORTS.docx \
  -t docs/manual-templates/docx-templates/default-template.docx
```

**Example 2: Comprehensive Manual**
```bash
# Merge all manuals and convert
cat docs/test-scenarios/USER_MANUAL_*.md > /tmp/comprehensive.md

python scripts/convert-manual-to-docx.py \
  -i /tmp/comprehensive.md \
  -o docs/manuals/comprehensive/APPLICATION_MANUAL.docx \
  -t docs/manual-templates/docx-templates/default-template.docx
```

**Example 3: Multi-Language Distribution**
```bash
# Generate comprehensive manual in 3 languages
for lang in en de fr; do
  python scripts/convert-manual-to-docx.py \
    -i USER_MANUAL_COMPLETE.md \
    -o docs/manuals/comprehensive/USER_MANUAL_COMPLETE_${lang}.docx \
    -l ${lang} \
    --translate \
    -t docs/manual-templates/docx-templates/default-template.docx
done
```

**Example 4: Batch Conversion**
```bash
# Convert all modular manuals to DOCX
for md_file in docs/test-scenarios/USER_MANUAL_*.md; do
  base_name=$(basename "$md_file" .md)
  python scripts/convert-manual-to-docx.py \
    -i "$md_file" \
    -o "docs/manuals/modular/${base_name}.docx" \
    -t docs/manual-templates/docx-templates/default-template.docx
done
```

### Best Practices

**Modular Approach**:
- ✅ Create one manual per feature/module
- ✅ Keep each manual focused and concise
- ✅ Easy to update individual features
- ✅ Users can reference specific features
- ✅ Better for online documentation

**Comprehensive Approach**:
- ✅ Merge modular manuals for complete reference
- ✅ Better for offline distribution
- ✅ Users have everything in one place
- ✅ Easier to print
- ✅ Better for training materials

**Hybrid Approach** (Recommended):
- ✅ Maintain modular MD manuals in repository
- ✅ Generate both modular and comprehensive DOCX versions
- ✅ Distribute modular for online use
- ✅ Distribute comprehensive for offline/print

### Related Documentation

- [Manual Templates Guide](../docs/manual-templates/README.md)
- [User Manual Template](../docs/test-scenarios/USER_MANUAL_TEMPLATE.md)
- [Test Scenarios README](../docs/test-scenarios/README.md)

---

**Last Updated**: January 23, 2026

---

## 📦 compress_session_log.py

Compress `SESSION_LOG.md` by archiving old sessions to maintain a manageable file size.

### Purpose
- Keep recent sessions in `SESSION_LOG.md` for easy access
- Archive older sessions to `docs/session-archive/` for reference
- Prevent unbounded growth of the session log
- Maintain searchable index of all sessions
- Preserve all history without data loss

### The Problem
Over time, `SESSION_LOG.md` grows with each development session and can become:
- Large and slow to load (>1000 lines)
- Difficult to navigate
- Inefficient for AI assistants to read
- Contains 15+ session entries

### The Solution
Compression script that:
- Keeps N most recent sessions in main file (default: 5)
- Archives older sessions grouped by month
- Maintains searchable index with topics
- Creates automatic backup before changes
- Preserves all data (no information loss)

### Requirements

**Python**: 3.8+ (standard library only, no external dependencies)

### Usage

**Interactive Mode** (Recommended):
```bash
# Run with confirmation prompts
python scripts/compress_session_log.py
```

**Preview Changes** (Dry Run):
```bash
# See what would be done without making changes
python scripts/compress_session_log.py --dry-run
```

**Automated Mode** (for CI/CD):
```bash
# Skip confirmations
python scripts/compress_session_log.py --force --keep-sessions 5
```

**Custom Configuration**:
```bash
# Keep last 10 sessions
python scripts/compress_session_log.py --keep-sessions 10

# Custom archive directory
python scripts/compress_session_log.py --output-dir my-archive/
```

**Get Help**:
```bash
python scripts/compress_session_log.py --help
```

### Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--keep-sessions N` | Number of recent sessions to keep | 5 |
| `--dry-run` | Preview without making changes | False |
| `--force` | Skip confirmation prompts | False |
| `--output-dir PATH` | Archive directory location | `docs/session-archive/` |

### When to Run

**Run compression when**:
- `SESSION_LOG.md` exceeds 1,000 lines
- More than 15 sessions exist
- File becomes noticeably slow to open
- Monthly maintenance (automated workflow available)

**Don't compress if**:
- File has fewer than 10 sessions
- All sessions are less than 1 month old
- Actively referencing recent sessions

### What It Does

1. **Analyzes** `SESSION_LOG.md`:
   - Parses sessions and dates
   - Identifies recent vs. old sessions

2. **Creates backup**: `SESSION_LOG.md.backup`

3. **Archives old sessions**:
   - Groups by year-month
   - Creates/updates archive files in `docs/session-archive/YYYY/`
   - Example: `docs/session-archive/2026/SESSION_2026_01.md`

4. **Updates archive index**:
   - Creates/updates `docs/session-archive/INDEX.md`
   - Searchable by date and topic

5. **Rewrites** `SESSION_LOG.md`:
   - Keeps "Current Project State" section
   - Keeps N recent sessions
   - Adds link to archive

6. **Reports summary**:
   - Sessions kept/archived
   - Files created/updated
   - New file size

### Example Output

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

✅ Compression complete!
```

### Archive Structure

After compression, archives are organized as:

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

### Searching Archives

**Method 1: Browse index**
```bash
# Open and search
cat docs/session-archive/INDEX.md
```

**Method 2: Command-line search**
```bash
# Find sessions about "database"
grep -r "database" docs/session-archive/

# Find sessions from January 2026
grep -r "January 2026" docs/session-archive/
```

**Method 3: GitHub search**
- Use GitHub's search: `path:docs/session-archive/ search-term`

### Rollback / Restore

**From automatic backup**:
```bash
# Restore from backup
cp SESSION_LOG.md.backup SESSION_LOG.md

# Remove archives if needed
rm -rf docs/session-archive/
```

**From Git**:
```bash
# Revert commit
git revert HEAD

# Or reset changes
git checkout SESSION_LOG.md
git clean -fd docs/session-archive/
```

### GitHub Workflow

**Automated compression** available via GitHub Actions:

**Location**: `.github/workflows/compress-sessions.yml`

**Scheduled**: Monthly (1st day at midnight UTC)

**Manual trigger**:
1. Go to **Actions** tab
2. Select **Compress Session Log** workflow
3. Click **Run workflow**
4. Configure options:
   - Number of sessions to keep
   - Dry run checkbox

### Features

✅ **Safe**:
- Automatic backup before compression
- Dry-run mode to preview
- No data loss (archives everything)

✅ **Smart**:
- Parses dates from session titles
- Groups by month automatically
- Maintains chronological order

✅ **Searchable**:
- Creates index with topics
- Links to archive files
- Supports grep/search

✅ **Automated**:
- GitHub workflow for monthly compression
- Command-line friendly
- CI/CD compatible

✅ **Minimal dependencies**:
- Python 3.8+ standard library only
- No external packages required

### Troubleshooting

**Error: "No sessions found"**
- Check sessions start with `## Session:`
- Verify file structure matches template

**Error: Sessions have "No date"**
- Use format: `## Session: January 23, 2026 - Title`
- Or ISO format: `## Session: 2026-01-23 - Title`

**Error: Archive links broken**
- Verify files in `docs/session-archive/`
- Re-run compression to regenerate index

**Error: Compression failed**
- Restore from backup: `cp SESSION_LOG.md.backup SESSION_LOG.md`
- Check error message
- Report issue if persistent

### Best Practices

**For Developers**:
- Compress monthly or when file exceeds 1,000 lines
- Use `--dry-run` first to preview
- Review archives before committing
- Don't archive very recent sessions

**For AI Assistants**:
- Check archive link in `SESSION_LOG.md`
- Read recent sessions from main file
- Follow links to archives if needed
- Update session log normally after compression

**For Teams**:
- Coordinate compression timing
- Notify team before automated runs
- Agree on retention policy (5-10 sessions recommended)
- Review archives periodically

### Related Documentation

- [Session Log Management Guide](../docs/SESSION_LOG_MANAGEMENT.md) - Complete guide
- [Compression Specification](../docs/pending-updates/FEATURE_SESSION_LOG_COMPRESSION_SPEC.md) - Technical spec
- [Archive Index](../docs/session-archive/INDEX.md) - Created after first compression

---

**Compression Script Version**: 1.0.0  
**Last Updated**: January 23, 2026
