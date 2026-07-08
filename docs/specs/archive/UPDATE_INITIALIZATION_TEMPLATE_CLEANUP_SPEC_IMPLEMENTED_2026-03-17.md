# Initialization Template Cleanup - Implementation Specification

**Version**: 1.1  
**Date**: 2026-02-06  
**Status**: ✅ Implemented — March 17, 2026  
**Priority**: Medium  
**Estimated Effort**: 15 hours (expanded scope)

---

## Implementation Notes (March 17, 2026)

Files created/modified:
- **`.github/scripts/cleanup_copilot_instructions.py`** — full Python cleanup script (STEP 0 analysis + STEP 1 identify + STEP 2 remove + STEP 3 file cleanup); handles placeholder detection, idempotency, backup, language aliases
- **`.github/scripts/test_cleanup.sh`** — automated test script; validates all 7 supported languages, checks backup creation, removal completeness, and idempotency
- **`.github/workflows/initialize-copilot-instructions-plan-b.yml`** — added cleanup step (`continue-on-error: true`); updated commit step to use `env:` variables for injection safety

All 7 languages tested: Python ✓, C# ✓, Java ✓, TypeScript ✓, BC AL ✓, Go ✓, Rust ✓

---

## Key Features Summary

### Core Functionality
1. **Post-initialization cleanup**: Automatically remove irrelevant technology examples from copilot-instructions.md AFTER initialization completes
2. **Repository analysis first**: Analyze the repository state to detect existing configuration and determine cleanup scope
3. **Selective removal**: Keep only examples relevant to the selected programming language
4. **Build script cleanup**: Remove language-specific build scripts and setup files for unselected languages
5. **Focused documentation**: Make documentation clearer and easier to understand for new developers joining the project

### User Experience
- Cleaner, more focused documentation after initialization
- No manual cleanup needed
- Reduced cognitive load when reading instructions

### Technical Changes Required
- Extend initialization workflow to include cleanup step
- Create script to identify and remove language-specific sections
- Update copilot-instructions.md structure with markers for cleanup

---

## Overview

**Post-Initialization Focus**: This feature activates AFTER successful repository initialization, when the project's PRIMARY_LANGUAGE has been determined and configuration is complete.

After running the initialization workflow, the `.github/copilot-instructions.md` file contains examples for multiple programming languages (Python, C#, Java, TypeScript, AL Language, Go, Rust). Additionally, the repository contains build scripts and setup files for multiple languages (setup.py, requirements.txt, build-all.ps1, etc.). This is helpful for template users to understand patterns across languages, but becomes cluttered once a specific language is chosen.

This specification defines how to **automatically clean up both documentation AND build scripts immediately after initialization**, removing examples and files for languages not selected by the user, making the repository focused and relevant.

**Key Principle**: Cleanup is a **post-initialization hygiene step** that happens automatically, requiring no user intervention, ensuring the repository starts with clean, focused documentation and only relevant build tooling from day one.

---

## Current State

### What Exists
- ✅ Initialization workflow (`initialize-copilot-instructions-plan-b.yml`)
- ✅ Configuration section in copilot-instructions.md
- ✅ Multi-language examples throughout copilot-instructions.md
- ✅ Language detection based on PRIMARY_LANGUAGE configuration

### What's Missing
- ❌ Cleanup step in initialization workflow
- ❌ Script to remove irrelevant language examples from documentation
- ❌ Script to remove language-specific build scripts and setup files
- ❌ Markers/structure in copilot-instructions.md to identify cleanup sections
- ❌ Testing for cleanup logic (both documentation and file removal)

---

## Requirements

### Functional Requirements

#### FR-0: Repository and Application Analysis (FIRST STEP)
**Critical Pre-Cleanup Step**: Before performing any cleanup, analyze the repository to understand current state.

- **Read configuration**: Extract PRIMARY_LANGUAGE from copilot-instructions.md configuration section
- **Verify initialization status**: Confirm initialization workflow has completed successfully
- **Detect existing files**: Check for presence of language-specific files (e.g., .py, .cs, .java files)
- **Validate consistency**: Ensure detected files match PRIMARY_LANGUAGE configuration
- **Application context**: Identify if this is a fresh template or existing application
  - Fresh template: Configuration exists but no application code yet
  - Existing application: Both configuration and application files present
- **Determine cleanup scope**: Based on analysis, decide what needs to be cleaned
  - If PRIMARY_LANGUAGE not found → Skip cleanup (not initialized yet)
  - If language mismatch detected → Log warning, use configured language
  - If already cleaned → Skip cleanup (idempotent operation)

**Why this matters**: Analyzing first prevents errors like cleaning an already-cleaned file, ensures correct language is targeted, and provides better error messages if something is wrong.

#### FR-1: Identify Language-Specific Sections
- Parse copilot-instructions.md to find sections with language-specific examples
- Detect patterns like "**Example for Python:**", "**Example for C#:**", etc.
- Handle both code blocks and prose examples

#### FR-2: Remove Irrelevant Language Examples
- Keep only examples for the selected PRIMARY_LANGUAGE
- Remove entire example blocks (heading + code + explanation)
- Maintain document structure and formatting
- Keep universal/generic examples (not language-specific)

#### FR-3: Remove Language-Specific Build Scripts and Files
**Critical Expansion**: Beyond documentation cleanup, remove build scripts and setup files for unselected languages.

- **Identify language-specific files**: Detect build scripts, setup files, and tooling for other languages
- **Python-specific files to remove** (if not Python):
  - `setup.py` - Python package setup file
  - `requirements.txt` - Python dependencies
  - `build-all.ps1` - PowerShell build script (often Python-focused)
  - `build-translations.ps1` - PowerShell translation script (Python-specific)
  - `src/` directory with Python modules
  - `.py` files in scripts/ (unless language-agnostic utilities)
  
- **PowerShell scripts to remove** (if AL Language selected):
  - `build-all.ps1` - PowerShell build script
  - `build-translations.ps1` - PowerShell translation script
  - Other `.ps1` files not relevant to AL development
  
- **Bash scripts to remove** (if not needed):
  - `build-all.sh` - Bash build script (often Linux/Python-focused)
  - Language-specific `.sh` scripts in scripts/
  
- **AL Language specific** (keep if AL Language):
  - AL app files (`.al`)
  - AL project structure
  - AL-specific workflows
  
- **Keep universal scripts**:
  - Git workflow scripts
  - Documentation generation scripts
  - Language-agnostic utilities (e.g., validate-workflow-permissions.sh)

**Language-specific file mapping**:
```python
language_specific_files = {
    'Python': {
        'keep': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 'src/'],
        'patterns': ['*.py']
        # No 'remove' key - Python keeps all its files
    },
    'AL Language': {
        'keep': ['*.al', 'app.json', '.github/language-variants/'],
        'patterns': ['*.al', 'app.json'],
        'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 'src/']
    },
    'C#': {
        'keep': ['*.csproj', '*.sln', '*.cs'],
        'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'src/']
    },
    # ... other languages
}
```

**Why this matters**: Removing irrelevant build scripts prevents confusion, reduces repository size, and ensures developers don't accidentally run wrong build tools for their language.

#### FR-4: Handle Edge Cases
- If section has only one language example (the selected one), keep it
- If section has multiple examples and none match, keep all (generic section)
- Preserve section headers and explanations that apply to all languages
- Don't remove language-agnostic content

#### FR-5: Integration with Initialization Workflow
- Add cleanup step to `initialize-copilot-instructions-plan-b.yml`
- **Run cleanup ONLY after configuration update completes successfully**
- Commit cleaned file to repository
- Include cleanup summary in workflow output

### Non-Functional Requirements

#### NFR-1: Performance
- Cleanup should complete in <30 seconds
- Minimal processing overhead

#### NFR-2: Usability
- No user intervention required
- Clear output showing what was cleaned
- Backup original file before cleanup

#### NFR-3: Security
- No execution of arbitrary code
- Safe parsing and text manipulation
- No external dependencies if possible
- **Workflow security**: Use environment variables for workflow inputs in shell commands to prevent injection attacks
  - ✅ `env: { VAR: ${{ inputs.value }} }` then use `${VAR}` in shell
  - ❌ Direct interpolation: `git commit -m "${{ inputs.value }}"`

#### NFR-4: Maintainability
- Well-documented cleanup script
- Easy to add new languages
- Clear error messages if cleanup fails

**Note**: Security scanning runs automatically when merging changes. Run local checks before creating PR if security-sensitive changes are made.

---

## User Flow

### Happy Path (Post-Initialization Cleanup)

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. USER RUNS INITIALIZATION WORKFLOW                            │
│                                                                  │
│    User selects:                                                │
│    - Project Name: "TaskMaster"                                 │
│    - Primary Language: "Python"                                 │
│    - Other configuration values                                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. WORKFLOW UPDATES CONFIGURATION ✅                            │
│                                                                  │
│    - Replaces {{PROJECT_NAME}} with "TaskMaster"               │
│    - Sets PRIMARY_LANGUAGE: "Python"                            │
│    - Updates all configuration values                           │
│    - Configuration is now complete                              │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. POST-INIT: ANALYZE REPOSITORY (STEP 0) 🔍                   │
│                                                                  │
│    Cleanup script performs first-time analysis:                 │
│    - ✅ Reads PRIMARY_LANGUAGE from config: "Python"            │
│    - ✅ Confirms initialization completed successfully          │
│    - ✅ Checks for existing language files (none yet - fresh)   │
│    - ✅ Validates consistency (config matches template)         │
│    - ✅ Determines scope: Full cleanup needed                   │
│    - ✅ Status: Fresh template, ready for cleanup               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 4. POST-INIT: PERFORM CLEANUP 🧹                                │
│                                                                  │
│    Based on analysis, cleanup executes:                         │
│    A) Documentation cleanup:                                    │
│       - Finds 45 language-specific examples                     │
│       - Keeps Python examples (15) ✅                           │
│       - Removes C#, Java, TypeScript, AL, Go, Rust (30) ❌     │
│       - Preserves generic/universal content ✅                  │
│       - Creates backup before modification                      │
│                                                                  │
│    B) File cleanup:                                             │
│       - Identifies AL Language build scripts ✗                  │
│       - Removes: (none for Python - keeps all) ✅               │
│       - Python keeps: setup.py, requirements.txt, build-*.ps1   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. WORKFLOW COMMITS CLEANED REPOSITORY                          │
│                                                                  │
│    Commit message includes:                                     │
│    - "Post-initialization: Cleaned copilot instructions"       │
│    - "Language: Python (kept 15, removed 30 examples)"         │
│    - "Removed 0 language-specific files"                        │
│    - "Repository analyzed: Fresh template, full cleanup"       │
│    - Backup saved to .md.cleanup-backup                         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ 6. USER VIEWS FOCUSED REPOSITORY 📖                             │
│                                                                  │
│    First time opening repository after init:                   │
│    - Opens .github/copilot-instructions.md                      │
│    - Sees ONLY Python examples (focused!)                       │
│    - Documentation is clean and relevant from day 1             │
│    - No distracting examples for other languages                │
│    - Only Python build scripts present (no AL/C# cruft)         │
│    - Onboarding for new developers is smoother                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Example: AL Language Selection

For AL Language projects, the cleanup is more aggressive:

```
POST-INIT: PERFORM CLEANUP (AL Language) 🧹

A) Documentation cleanup:
   - Keeps AL Language examples (12) ✅
   - Removes Python, C#, Java, TypeScript, Go, Rust (33) ❌

B) File cleanup:
   - Removes setup.py ✗
   - Removes requirements.txt ✗
   - Removes build-all.ps1 ✗
   - Removes build-translations.ps1 ✗
   - Removes build-all.sh ✗
   - Removes src/ directory ✗
   - Keeps AL-specific files ✅

Result: Clean AL Language repository with only relevant tooling
```

### Alternative Flows

#### AF-1: User Selects "Other" Language
- Keep all language examples as reference
- Add note: "Multiple examples provided for reference"
- User can manually clean up later

#### AF-2: Cleanup Script Fails
- Log detailed error message
- Continue workflow (don't fail initialization)
- Keep original file unchanged
- User can run cleanup manually later

#### AF-3: User Re-runs Initialization
- Detect if file already cleaned
- Skip cleanup if no examples to remove
- Update configuration only

---

## Implementation Plan

### Phase 1: Analyze and Design

#### 1.1 Analyze Current copilot-instructions.md Structure
**File**: `.github/copilot-instructions.md`

**Purpose**: Understand patterns of language-specific content

**Analysis needed**:
```bash
# Count language-specific examples
grep -c "Example for Python:" .github/copilot-instructions.md
grep -c "Example for C#:" .github/copilot-instructions.md
grep -c "Example for Java:" .github/copilot-instructions.md
# etc.
```

**Findings** (from manual review):
- ~45 language-specific example blocks
- Patterns: "**Example for [Language]:**" followed by code block
- Located in sections: Technical Stack, Modern Development, Coding Standards, etc.

#### 1.2 Design Cleanup Script
**File**: `.github/scripts/cleanup_copilot_instructions.py` (or `.sh`)

**Purpose**: Remove language-specific examples not matching selected language

**Design decisions**:
- Use Python script for better text manipulation
- Read PRIMARY_LANGUAGE from configuration section
- Pattern matching: `/\*\*Example for ([^:]+):\*\*/` 
- Keep code block and explanation until next heading or example
- Preserve spacing and document structure

### Phase 2: Create Cleanup Script

#### 2.1 Create Python Cleanup Script with Repository Analysis
**File**: `.github/scripts/cleanup_copilot_instructions.py`

**Purpose**: Analyze repository first, then parse and clean copilot-instructions.md based on selected language

**Script structure** (with STEP 0 analysis):
```python
#!/usr/bin/env python3
"""
Post-initialization cleanup for copilot-instructions.md
STEP 0: Analyzes repository state
STEP 1: Removes irrelevant language examples
STEP 2: Keeps only selected language examples

Reads PRIMARY_LANGUAGE from config and keeps only relevant examples.
"""
import re
import sys
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Any
from collections import Counter

# ============================================================================
# STEP 0: REPOSITORY AND APPLICATION ANALYSIS
# ============================================================================

def analyze_repository() -> Dict[str, Any]:
    """
    CRITICAL FIRST STEP: Analyze repository before any cleanup.
    
    Returns dict with:
        - language: Configured PRIMARY_LANGUAGE
        - initialized: Whether initialization completed
        - existing_files: List of language-specific files found
        - cleanup_needed: Whether cleanup should proceed
        - status: "fresh_template", "existing_app", or "already_cleaned"
    """
    analysis = {
        'language': None,
        'initialized': False,
        'existing_files': [],
        'cleanup_needed': False,
        'status': 'unknown',
        'warnings': []
    }
    
    print("=" * 70)
    print("STEP 0: REPOSITORY AND APPLICATION ANALYSIS")
    print("=" * 70)
    
    # Check if copilot-instructions.md exists
    config_file = Path('.github/copilot-instructions.md')
    if not config_file.exists():
        analysis['warnings'].append("copilot-instructions.md not found")
        return analysis
    
    content = config_file.read_text()
    
    # Extract PRIMARY_LANGUAGE
    match = re.search(r'PRIMARY_LANGUAGE:\s*"([^"]+)"', content)
    if match:
        analysis['language'] = match.group(1).strip()
        analysis['initialized'] = True
        
        # Normalize language names (BC AL → AL Language)
        language_mapping = {
            'BC AL': 'AL Language'
        }
        analysis['language'] = language_mapping.get(analysis['language'], analysis['language'])
        
        print(f"✅ Configuration found: PRIMARY_LANGUAGE = '{analysis['language']}'")
    else:
        print("❌ PRIMARY_LANGUAGE not configured (initialization not complete)")
        return analysis
    
    # Check if already cleaned (no other language examples present)
    all_languages = ['Python', 'C#', 'Java', 'TypeScript', 'AL Language', 'Go', 'Rust']
    language_counts = {}
    for lang in all_languages:
        count = len(re.findall(rf'\*\*Example for {re.escape(lang)}:\*\*', content))
        if count > 0:
            language_counts[lang] = count
    
    print(f"\nLanguage examples found in documentation:")
    for lang, count in sorted(language_counts.items()):
        marker = "✓" if lang == analysis['language'] else "✗"
        print(f"  {marker} {lang}: {count} examples")
    
    # Determine if cleanup needed
    other_languages = [l for l in language_counts.keys() if l != analysis['language']]
    if not other_languages:
        analysis['status'] = 'already_cleaned'
        print(f"\n✅ Already cleaned: Only {analysis['language']} examples present")
    else:
        analysis['cleanup_needed'] = True
        analysis['status'] = 'fresh_template'
        print(f"\n🧹 Cleanup needed: Found examples for {len(other_languages)} other languages")
    
    # Detect existing application files (optional context)
    language_extensions = {
        'Python': ['.py'],
        'C#': ['.cs'],
        'Java': ['.java'],
        'TypeScript': ['.ts', '.tsx'],
        'AL Language': ['.al'],
        'Go': ['.go'],
        'Rust': ['.rs']
    }
    
    if analysis['language'] in language_extensions:
        extensions = language_extensions[analysis['language']]
        for ext in extensions:
            files = list(Path('.').rglob(f'*{ext}'))
            # Exclude common directories
            files = [f for f in files if not any(p in f.parts for p in ['.git', 'node_modules', 'venv', '.venv'])]
            if files:
                analysis['existing_files'].extend([str(f) for f in files[:5]])  # Limit to 5 examples
        
        if analysis['existing_files']:
            analysis['status'] = 'existing_app'
            print(f"\n📁 Detected application files: {len(analysis['existing_files'])} {analysis['language']} files")
        else:
            print(f"\n📄 No application files yet (fresh template)")
    
    print("=" * 70)
    print()
    
    return analysis

# ============================================================================
# STEP 1 & 2: CLEANUP LOGIC
# ============================================================================

def read_config_language(content: str) -> Optional[str]:
    """Extract PRIMARY_LANGUAGE from configuration section."""
    match = re.search(r'PRIMARY_LANGUAGE:\s*"([^"]+)"', content)
    if match:
        return match.group(1).strip()
    return None

def identify_example_blocks(content: str) -> List[Dict[str, Any]]:
    """Find all language-specific example blocks."""
    pattern = r'\*\*Example for ([^:]+):\*\*'
    matches = []
    for match in re.finditer(pattern, content):
        language = match.group(1).strip()
        start_pos = match.start()
        matches.append({
            'language': language,
            'start': start_pos,
            'match': match
        })
    return matches

def calculate_block_bounds(content: str, blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Calculate start and end positions for each example block."""
    # Find where each block ends (at next heading, next example, or section end)
    # Implementation details...
    pass

def remove_irrelevant_blocks(content: str, selected_language: str) -> str:
    """Remove example blocks for languages other than selected."""
    # Implementation...
    pass

def cleanup_language_specific_files(language: str) -> List[str]:
    """
    Remove build scripts and setup files for languages not selected.
    
    Returns list of files removed.
    """
    removed_files = []
    
    # Define language-specific files to remove
    language_files = {
        'Python': {
            'keep': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 
                    'build-all.sh', 'src/'],
            'patterns': ['*.py']
        },
        'AL Language': {
            'keep': ['.github/language-variants/', '.github/manuals/'],
            'patterns': ['*.al', 'app.json'],
            'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 
                      'build-all.sh', 'src/']
        },
        'C#': {
            'keep': ['*.csproj', '*.sln', '*.cs'],
            'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 'src/']
        },
        'Java': {
            'keep': ['pom.xml', 'build.gradle', '*.java'],
            'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 'src/']
        },
        'TypeScript': {
            'keep': ['package.json', 'tsconfig.json', '*.ts', '*.tsx'],
            'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'src/']
        },
        'Go': {
            'keep': ['go.mod', 'go.sum', '*.go'],
            'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 'src/']
        },
        'Rust': {
            'keep': ['Cargo.toml', 'Cargo.lock', '*.rs'],
            'remove': ['setup.py', 'requirements.txt', 'build-all.ps1', 'build-translations.ps1', 'src/']
        }
    }
    
    if language not in language_files:
        print(f"⚠️  No file cleanup defined for {language}, skipping file removal")
        return removed_files
    
    config = language_files[language]
    files_to_remove = config.get('remove', [])
    
    for file_pattern in files_to_remove:
        file_path = Path(file_pattern)
        if file_path.exists():
            try:
                if file_path.is_dir():
                    shutil.rmtree(file_path)
                    removed_files.append(str(file_path))
                    print(f"  ✗ Removed directory: {file_path}")
                else:
                    file_path.unlink()
                    removed_files.append(str(file_path))
                    print(f"  ✗ Removed file: {file_path}")
            except Exception as e:
                print(f"  ⚠️  Could not remove {file_path}: {e}")
    
    return removed_files

def main():
    print("=" * 70)
    print("POST-INITIALIZATION CLEANUP: copilot-instructions.md")
    print("=" * 70)
    print()
    
    # STEP 0: ANALYZE REPOSITORY (CRITICAL FIRST STEP)
    analysis = analyze_repository()
    
    # Check if cleanup should proceed
    if not analysis['initialized']:
        print("⚠️  Initialization not complete, skipping cleanup")
        sys.exit(0)
    
    if not analysis['cleanup_needed']:
        print("✅ No cleanup needed - already clean!")
        sys.exit(0)
    
    language = analysis['language']
    print(f"🎯 Target language: {language}")
    print(f"📊 Repository status: {analysis['status']}")
    print()
    
    # STEP 1: READ AND PARSE FILE
    file_path = Path('.github/copilot-instructions.md')
    content = file_path.read_text()
    
    # Identify example blocks
    blocks = identify_example_blocks(content)
    print(f"📝 Found {len(blocks)} language-specific examples")
    
    # Count by language
    language_counts = Counter(b['language'] for b in blocks)
    for lang, count in sorted(language_counts.items()):
        marker = "✓ KEEP" if lang == language else "✗ REMOVE"
        print(f"  {marker}: {lang} ({count} examples)")
    print()
    
    # STEP 2: REMOVE IRRELEVANT BLOCKS
    print("🧹 Cleaning up irrelevant examples...")
    cleaned = remove_irrelevant_blocks(content, language)
    
    # Create backup
    backup_path = file_path.with_suffix('.md.cleanup-backup')
    if not backup_path.exists():  # Don't overwrite existing backup
        shutil.copy2(file_path, backup_path)
        print(f"💾 Backup saved to: {backup_path}")
    
    # Write cleaned content
    file_path.write_text(cleaned)
    
    removed_count = len(blocks) - language_counts.get(language, 0)
    kept_count = language_counts.get(language, 0)
    
    # STEP 3: CLEANUP LANGUAGE-SPECIFIC FILES
    print()
    print("🗑️  Cleaning up language-specific build scripts and files...")
    removed_files = cleanup_language_specific_files(language)
    
    if removed_files:
        print(f"✅ Removed {len(removed_files)} language-specific files")
    else:
        print("ℹ️  No language-specific files to remove")
    
    print()
    print("=" * 70)
    print("✅ POST-INITIALIZATION CLEANUP COMPLETE")
    print("=" * 70)
    print(f"Language: {language}")
    print(f"Documentation: Kept {kept_count} examples, removed {removed_count} examples")
    print(f"Files: Removed {len(removed_files)} language-specific files")
    print(f"Status: Repository focused and ready for development")
    print("=" * 70)

if __name__ == '__main__':
    try:
        main()
    except FileNotFoundError as e:
        print(f"❌ Error: File not found - {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        print("⚠️  Keeping original file unchanged")
        sys.exit(0)  # Continue workflow per error handling strategy
```

#### 2.2 Make Script Executable
**Commands**:
```bash
chmod +x .github/scripts/cleanup_copilot_instructions.py
```

### Phase 3: Integrate with Workflow

#### 3.1 Add Cleanup Step to Initialization Workflow
**File**: `.github/workflows/initialize-copilot-instructions-plan-b.yml`

**Changes**: Add new step after "Update configuration using sed"

```yaml
- name: Cleanup language-specific examples
  continue-on-error: true  # Don't fail workflow if cleanup fails
  run: |
    echo "🧹 Cleaning up irrelevant language examples..."
    
    # Install Python if needed (should be available on ubuntu-latest)
    python3 --version
    
    # Run cleanup script with graceful degradation
    python3 .github/scripts/cleanup_copilot_instructions.py || {
      echo "⚠️  Cleanup failed, but continuing workflow"
      echo "You can manually run: python3 .github/scripts/cleanup_copilot_instructions.py"
    }
    
    echo "✅ Cleanup step complete"

- name: Commit and push directly to default branch
  run: |
    echo "📦 Committing changes..."
    
    # ... existing commit logic, update commit message to mention cleanup
```

**Update commit message** (emphasizing post-initialization focus):
```yaml
# Security: Use environment variables to prevent shell injection from workflow inputs
env:
  PROJECT_NAME: ${{ github.event.inputs.project_name }}
  PRIMARY_LANGUAGE: ${{ github.event.inputs.primary_language }}

run: |
  # Safely construct commit message using environment variables
  git commit -m "🔧 Initialize Copilot Instructions: ${PROJECT_NAME}" \
    -m "" \
    -m "Post-initialization: Configuration updated and documentation cleaned" \
    -m "" \
    -m "Configuration:" \
    -m "- Project: ${PROJECT_NAME}" \
    -m "- Language: ${PRIMARY_LANGUAGE}" \
    -m "" \
    -m "Post-Init Cleanup (STEP 0: Repository analyzed):" \
    -m "- Repository status: Fresh template, ready for development" \
    -m "- Analyzed configuration: ${PRIMARY_LANGUAGE} detected" \
    -m "- Removed language examples not relevant to ${PRIMARY_LANGUAGE}" \
    -m "- Kept only ${PRIMARY_LANGUAGE} examples for focused documentation" \
    -m "- Documentation is now clean and ready for first-time developers"
```

**Security Note**: By using environment variables instead of direct shell interpolation of `${{ ... }}` in the git command, we prevent shell injection attacks. Even if workflow inputs contain quotes or metacharacters, they are safely passed as environment variable values and expanded by the shell without execution.

### Phase 4: Testing and Validation

#### 4.1 Create Test Script
**File**: `.github/scripts/test_cleanup.sh`

**Purpose**: Test cleanup with different language selections

```bash
#!/bin/bash
# Test cleanup script with various languages

LANGUAGES=("Python" "C#" "Java" "TypeScript" "BC AL" "Go" "Rust")

for lang in "${LANGUAGES[@]}"; do
    echo "Testing cleanup for: $lang"
    
    # Create test configuration
    cp .github/copilot-instructions.md.backup .github/copilot-instructions.md
    sed -i "s/PRIMARY_LANGUAGE: .*/PRIMARY_LANGUAGE: \"$lang\"/" .github/copilot-instructions.md
    
    # Run cleanup
    python3 .github/scripts/cleanup_copilot_instructions.py
    
    # Map language names for verification (BC AL → AL Language)
    test_lang="$lang"
    if [ "$lang" = "BC AL" ]; then
        test_lang="AL Language"
    fi
    
    # Verify results
    echo "  - Checking for $test_lang examples..."
    grep -c "Example for $test_lang:" .github/copilot-instructions.md || echo "  ✓ Kept $test_lang examples"
    
    echo "  - Checking for other language examples..."
    for other_lang in "${LANGUAGES[@]}"; do
        if [ "$other_lang" != "$lang" ]; then
            # Map other language names too
            other_test_lang="$other_lang"
            if [ "$other_lang" = "BC AL" ]; then
                other_test_lang="AL Language"
            fi
            
            count=$(grep -c "Example for $other_test_lang:" .github/copilot-instructions.md || echo "0")
            if [ "$count" -eq 0 ]; then
                echo "  ✓ Removed $other_test_lang examples"
            else
                echo "  ✗ WARNING: Still has $count $other_test_lang examples"
            fi
        fi
    done
    
    echo ""
done

echo "✅ Testing complete"
```

---

## Database Requirements

No database changes required.

---

## Configuration

No configuration file changes required (configuration already exists).

---

## Testing Checklist

### Unit Tests (Repository Analysis)
- [ ] Test `analyze_repository()` with valid configuration
- [ ] Test `analyze_repository()` returns correct language
- [ ] Test `analyze_repository()` detects fresh template (no app files)
- [ ] Test `analyze_repository()` detects existing application files
- [ ] Test `analyze_repository()` identifies already-cleaned state
- [ ] Test `analyze_repository()` handles missing PRIMARY_LANGUAGE
- [ ] Test language file detection for all supported languages

### Unit Tests (Cleanup Logic)
- [ ] Test `read_config_language()` with valid configuration
- [ ] Test `read_config_language()` with missing configuration
- [ ] Test `identify_example_blocks()` with various patterns
- [ ] Test `remove_irrelevant_blocks()` keeps selected language
- [ ] Test `remove_irrelevant_blocks()` removes other languages
- [ ] Test preservation of generic content (no language prefix)

### Unit Tests (File Cleanup)
- [ ] Test `cleanup_language_specific_files()` for Python (keeps setup.py, requirements.txt)
- [ ] Test `cleanup_language_specific_files()` for AL Language (removes setup.py, requirements.txt, build scripts, src/)
- [ ] Test `cleanup_language_specific_files()` for C# (removes Python files)
- [ ] Test `cleanup_language_specific_files()` for Java (removes Python files)
- [ ] Test `cleanup_language_specific_files()` handles non-existent files gracefully
- [ ] Test `cleanup_language_specific_files()` with unknown language (skips cleanup)
- [ ] Test directory removal (e.g., src/)
- [ ] Test file removal (e.g., setup.py)

### Integration Tests (Post-Initialization Focus)
- [ ] Test full workflow: init → analyze → cleanup docs + files (Python)
- [ ] Test full workflow: init → analyze → cleanup docs + files (C#)
- [ ] Test full workflow: init → analyze → cleanup docs + files (Java)
- [ ] Test full workflow: init → analyze → cleanup docs + files (TypeScript)
- [ ] Test full workflow: init → analyze → cleanup docs + files (AL Language)
- [ ] Test cleanup with "Other" selected (keep all)
- [ ] Test idempotent cleanup (run twice, second skips)
- [ ] Test cleanup with invalid PRIMARY_LANGUAGE value
- [ ] Test cleanup on already-cleaned file (should skip)
- [ ] Test analysis correctly detects repository state

### Manual Testing (First-Time Experience)
- [ ] Run initialization workflow with Python (fresh template)
- [ ] Verify STEP 0 analysis output in workflow logs
- [ ] Verify only Python examples remain in copilot-instructions.md
- [ ] **Verify Python build scripts remain (setup.py, requirements.txt)**
- [ ] **Verify no irrelevant build scripts removed for Python**
- [ ] Check backup file was created (.md.cleanup-backup)
- [ ] Verify commit message includes "Post-Init" and analysis summary
- [ ] Verify first developer sees clean, focused documentation
- [ ] Run initialization workflow with AL Language
- [ ] Verify only AL Language examples remain
- [ ] **Verify setup.py, requirements.txt, build scripts removed**
- [ ] **Verify src/ directory removed (Python-specific)**
- [ ] **Verify AL-specific files remain (.github/language-variants/, .github/manuals/)**
- [ ] Test re-running initialization (should detect already-cleaned)
- [ ] Add some .py files, re-run cleanup (should detect existing app)

### Security Testing
- [ ] Run local security check (if applicable)
- [ ] Review security findings (if any)
- [ ] Check for hardcoded secrets
- [ ] Verify safe file operations (no arbitrary execution)
- [ ] Ensure proper error handling in analysis step
- [ ] Test with malformed configuration (no crashes)

---

## Logging Requirements

### Log Events

**Note**: The implementation uses `print()` statements for simplicity and direct output visibility in GitHub Actions logs. For production environments, consider using Python's logging module.

#### INFO Level (using print())
```python
print(f"Selected language: {language}")
print(f"Found {len(blocks)} language-specific examples")
print(f"Backup saved to: {backup_path}")
print(f"✅ Cleanup complete: Removed {removed_count} examples")
```

#### WARNING Level (using print())
```python
print(f"⚠️  PRIMARY_LANGUAGE not found in config, skipping cleanup")
print(f"⚠️  Unexpected pattern in example block at line {line_num}")
```

#### ERROR Level (using print())
```python
print(f"❌ Error reading copilot-instructions.md: {e}")
print(f"❌ Error parsing configuration: {e}")
print("⚠️  Keeping original file unchanged")
```

**Alternative: Using logging module** (optional enhancement):
```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Then use:
logger.info(f"Selected language: {language}")
logger.warning(f"PRIMARY_LANGUAGE not found")
logger.error(f"Error: {e}", exc_info=True)
```

---

## Error Handling

### Error Scenarios

| Scenario | Error Message | Action |
|----------|--------------|--------|
| File not found | "Error: .github/copilot-instructions.md not found" | Exit with code 1, fail workflow |
| PRIMARY_LANGUAGE not found | "Warning: PRIMARY_LANGUAGE not found, skipping cleanup" | Exit with code 0, continue workflow |
| Parse error | "Error parsing example blocks: {exception}" | Log error, keep original file, continue workflow |
| Write error | "Error writing cleaned file: {exception}" | Restore from backup, log error, exit 1 |
| Backup creation fails | "Error creating backup: {exception}" | Log error, exit 1 (don't modify original) |

---

## Acceptance Criteria

### AC-0: Repository Analysis Performed First (CRITICAL)
- ✅ **STEP 0 always runs before cleanup**: Analysis precedes any modification
- ✅ **Configuration read correctly**: PRIMARY_LANGUAGE detected from config
- ✅ **Initialization verified**: Script confirms init completed successfully
- ✅ **Repository state detected**: Distinguishes fresh template vs existing app
- ✅ **Already-cleaned detection**: Skips cleanup if already done (idempotent)
- ✅ **Clear analysis output**: Logs show what was analyzed and decisions made
- ✅ **Smart decision-making**: Uses analysis to determine if cleanup needed

### AC-1: Cleanup Script Successfully Removes Irrelevant Examples
- ✅ Script identifies all language-specific example blocks
- ✅ Script removes examples for languages not matching PRIMARY_LANGUAGE
- ✅ Script keeps examples for selected PRIMARY_LANGUAGE
- ✅ Script preserves generic/universal content
- ✅ Document structure and formatting maintained

### AC-2: Integration with Initialization Workflow (Post-Init Focus)
- ✅ Cleanup step added to initialization workflow
- ✅ **Cleanup runs ONLY AFTER configuration update succeeds**
- ✅ Workflow commits cleaned file to repository
- ✅ Commit message emphasizes "Post-Initialization" cleanup
- ✅ Commit message includes analysis summary (repository state)
- ✅ Backup file created before cleanup

### AC-3: Language-Specific File Cleanup (NEW)
- ✅ **Build scripts removed** for unselected languages
- ✅ **Setup files removed** for unselected languages (e.g., setup.py for non-Python)
- ✅ **Source directories removed** when appropriate (e.g., src/ for AL Language)
- ✅ **Language-specific files kept** for selected language
- ✅ **Universal scripts preserved** (git, documentation, language-agnostic utilities)
- ✅ File removal logged clearly
- ✅ Repository size reduced by removing unnecessary files

### AC-4: Error Handling
- ✅ Workflow continues if cleanup fails (graceful degradation)
- ✅ Clear error messages logged
- ✅ Original file preserved if error occurs
- ✅ User can manually run cleanup if needed
- ✅ File removal failures logged but don't stop cleanup

### AC-5: Documentation Quality (First-Time Developer Experience)
- ✅ After cleanup, documentation is focused on selected language
- ✅ No examples remain for other languages
- ✅ Generic examples preserved (not language-specific)
- ✅ File is readable and well-formatted
- ✅ **New developers see clean docs from day 1** (no manual cleanup needed)
- ✅ **Repository contains only relevant build tooling** (no confusion)

---

## Dependencies

### Required Scripts
- `.github/scripts/cleanup_copilot_instructions.py` (needs creation)
- `.github/scripts/test_cleanup.sh` (optional, for testing)

### Required Files
- `.github/copilot-instructions.md` (exists)
- `.github/workflows/initialize-copilot-instructions-plan-b.yml` (exists, needs modification)

### External Dependencies
- Python 3 (available on ubuntu-latest runners)
- Standard library only (re, sys, pathlib, collections)
- No external packages required

---

## Estimated Effort

| Task | Estimated Hours |
|------|----------------|
| **Phase 1: Analyze and Design** | 2 hours |
| - Analyze copilot-instructions.md structure | 1 hour |
| - Design cleanup algorithm | 1 hour |
| **Phase 2: Create Cleanup Script** | 6 hours |
| - Implement core parsing logic | 2 hours |
| - Implement documentation cleanup logic | 1 hour |
| - **Implement file cleanup logic** | 2 hours |
| - Add error handling and logging | 1 hour |
| **Phase 3: Integrate with Workflow** | 1 hour |
| - Add workflow step | 0.5 hours |
| - Update commit message | 0.5 hours |
| **Phase 4: Testing** | 4 hours |
| - Write unit tests | 1.5 hours |
| - **Test file removal for all languages** | 1 hour |
| - Create test script | 0.5 hours |
| - Manual testing with various languages | 1 hour |
| **Documentation** | 1 hour |
| - Update README or documentation | 0.5 hours |
| - Document script usage | 0.5 hours |
| **Buffer (unexpected issues)** | 1 hour |
| **Total** | **15 hours** |

---

## Questions & Decisions

### Q1: Should we keep examples for "Other" language selection?
**Decision**: Yes. When user selects "Other" as PRIMARY_LANGUAGE, keep all examples as reference material. This allows users of less common languages to see patterns across languages.

### Q2: What if PRIMARY_LANGUAGE doesn't match any examples?
**Decision**: Keep all examples. If cleanup can't find examples for the selected language, it's better to keep all examples than remove everything.

### Q3: Should cleanup be optional (user choice)?
**Decision**: No. Cleanup should run automatically for all standard languages (Python, C#, Java, etc.). This provides best user experience without requiring additional input. Users can always view the backup if needed.

### Q4: What about AL Language examples (multiple terms)?
**Decision**: Handle AL Language name variations:
- "AL Language" (in examples)
- "BC AL" (in workflow dropdown)
- Map workflow value "BC AL" → "AL Language" for matching
- Update examples to use consistent naming

### Q5: Should we modify copilot-instructions.md to add markers?
**Decision**: No. Use pattern matching on existing structure ("**Example for [Language]:**"). Adding markers would require more changes and isn't necessary. The current pattern is clear and consistent.

### Q6: Error handling strategy - fail or continue?
**Decision**: Continue workflow even if cleanup fails. Initialization is more important than cleanup. Log error clearly so user knows cleanup didn't run and can do it manually.

---

## Success Metrics

- ✅ **STEP 0 analysis runs on every cleanup attempt**
- ✅ **Repository state correctly identified** (fresh/existing/already-cleaned)
- ✅ Initialization workflow completes successfully with cleanup step
- ✅ Cleaned copilot-instructions.md contains only selected language examples
- ✅ Generic/universal content preserved in cleaned file
- ✅ Backup file created for every cleanup
- ✅ No workflow failures due to cleanup errors
- ✅ Clear commit messages showing "Post-Initialization" and analysis results
- ✅ **First-time developers see focused documentation immediately**
- ✅ User feedback: Documentation easier to read after cleanup

**Quantitative Metrics**:
- 100% of cleanup runs perform repository analysis first (STEP 0)
- 100% of language-specific examples for other languages removed
- 100% of selected language examples retained
- 100% of generic examples retained
- Cleanup completes in < 30 seconds (including analysis)
- Zero workflow failures due to cleanup
- Analysis correctly detects state in 100% of test cases

**Post-Initialization Focus Metrics**:
- Cleanup ONLY runs after successful initialization (0% premature runs)
- Already-cleaned files skipped 100% of the time (idempotent)
- First-time repository clone shows clean docs (verified by new developer onboarding)

---

## Future Enhancements (Out of Scope)

- Interactive cleanup (user chooses what to keep/remove)
- Cleanup for other template files (not just copilot-instructions.md)
- Language variant handling (e.g., "Python" vs "Python 3.10+")
- Cleanup preview before committing
- Undo/restore capability beyond backup file
- Integration with other initialization workflows
- Automatic detection of project language from existing code

---

## Documentation Updates Required

### copilot-instructions.md (Pre-Work Checklist)
- Document that cleanup happens automatically during initialization
- Note that backup file is created (.md.cleanup-backup)
- Explain how to manually run cleanup if needed

### README.md or HOW_TO_USE.md
- Add section: "Language-Specific Documentation Cleanup"
- Explain what cleanup does
- Show example before/after
- Document manual cleanup procedure

### Workflow Documentation
- Update workflow description to mention cleanup step
- Document cleanup script location and usage
- Add troubleshooting section for cleanup failures

---

## Additional Notes

### Design Considerations

**Why repository analysis first (STEP 0)?**
- **Prevents errors**: Detects if initialization not complete yet
- **Smart decisions**: Knows when to skip cleanup (already done)
- **Better logging**: Provides context for what's happening
- **Idempotent**: Can run multiple times safely
- **Confidence**: Validates state before making changes

**Why Python script instead of bash/sed?**
- Better text parsing capabilities
- Easier to maintain and test
- Better error handling
- More readable code
- Available on all GitHub runners

**Why post-initialization timing?**
- **Clean from day 1**: New developers see focused docs immediately
- **No manual work**: Automatic cleanup means users don't forget
- **Consistent experience**: Every repository starts clean
- **Template integrity**: Original template stays multi-language for reference

**Why automatic cleanup instead of optional?**
- Better user experience (one less decision)
- Cleaner documentation by default
- Users can always view backup if needed
- Consistent with workflow's "opinionated" design

**Why backup instead of git history?**
- Immediate access without git commands
- Easier for users unfamiliar with git
- Backup is alongside the modified file
- Clear indication that cleanup occurred

### Alternative Approaches Considered

**Approach 1: Manual cleanup (user runs script)**
- ❌ Requires extra step
- ❌ User might forget
- ❌ Inconsistent experience

**Approach 2: sed-based cleanup in workflow**
- ❌ Complex pattern matching
- ❌ Hard to maintain
- ❌ Error-prone
- ❌ Limited error handling

**Approach 3: Pre-marked sections in copilot-instructions.md**
- ❌ Requires template changes
- ❌ More complex to maintain
- ❌ Not worth the added complexity

**Selected Approach**: Python script called from workflow
- ✅ Best balance of simplicity and functionality
- ✅ Easy to test and maintain
- ✅ Good error handling
- ✅ Clear output for debugging

---

## End of Specification

**Next Steps**:
1. Review and approve specification
2. Add to `docs/pending-updates/INDEX.md` with Medium priority
3. Hand back to Developer agent for implementation
4. Begin Phase 1 implementation
5. Test with real initialization runs
6. Create pull request
7. Archive spec after completion

**Questions?** Contact project team or raise in GitHub issue.

---

**Specification Created**: 2026-02-06  
**Created By**: Reviewer Agent  
**Status**: Ready for Implementation  
**Priority**: 🟡 Medium Priority (Enhancement)

