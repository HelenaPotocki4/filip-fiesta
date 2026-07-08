# Distribution Build Configuration

This directory contains configuration files for building language-specific distributions from the template repository.

## Purpose

The template repository is a multi-language template generator. This build system creates clean, language-specific distributions that users can download and customize for their projects.

## Structure

```
.distribution-build/
├── README.md              # This file
├── build-config.yml       # Main build configuration
├── python-config.yml      # Python-specific settings
├── al-config.yml          # AL Language settings
├── csharp-config.yml      # C# settings
├── typescript-config.yml  # TypeScript settings
├── go-config.yml          # Go settings
└── exclusions.txt         # Files/patterns to exclude from all distributions
```

## Configuration Files

### build-config.yml
Main configuration defining:
- Supported languages
- Default settings
- Distribution output paths
- Common exclusions

### Language-Specific Configs
Each language config (e.g., `python-config.yml`) defines:
- Files specific to that language
- Language-specific exclusions
- Customizations for copilot-instructions.md
- Agent configurations

### exclusions.txt
Global exclusion patterns for files that should never go to distributions:
- Template development artifacts
- Filled specification files
- Template-specific documentation

## Usage

### Building Distributions

```bash
# Build all language distributions
python .github/scripts/build_distribution.py

# Build specific language
python .github/scripts/build_distribution.py --language python

# Dry run (show what would be done)
python .github/scripts/build_distribution.py --dry-run

# Validate configuration
python .github/scripts/build_distribution.py --validate
```

### Validating Distributions

```bash
# Validate all existing distributions
python .github/scripts/validate_distribution.py

# Validate specific language
python .github/scripts/validate_distribution.py --language python

# Build and validate in one step
python .github/scripts/validate_distribution.py --build-first
```

### Issue/PR Based Automation (Recommended)

**Preferred method for requesting distribution builds** - language-agnostic:

#### Option 1: Create Build Issue

1. Go to Issues → New Issue
2. Select "🏗️ Build Distribution" template
3. Choose language and options
4. Submit issue
5. Workflow automatically builds and reports back
6. Issue auto-closes on success

#### Option 2: Use /build Command

In any issue or PR comment, use the `/build` command:

```
/build              # Build all languages
/build python       # Build Python distribution only
/build al           # Build AL Language distribution
/build csharp       # Build C# distribution
/build typescript   # Build TypeScript distribution
/build go           # Build Go distribution
```

**Benefits of issue/PR automation:**
- ✅ No local Python installation needed
- ✅ Language-agnostic trigger mechanism
- ✅ Automatic validation and reporting
- ✅ Artifact uploads and tracking
- ✅ Works from any device/platform

**When to use local Python scripts:**
- Template development and testing
- Python-specific distribution builds
- Local debugging
- Customization testing

## Output

Distributions are generated in:
```
distribution/
├── python-template/
├── al-template/
├── csharp-template/
├── typescript-template/
└── go-template/
```

Each distribution contains:
- Clean copy of repository structure
- Language-specific files only
- Empty `docs/specs/pending/` (with clean INDEX.md)
- Clean `SESSION_LOG.md` template
- No template development artifacts
- Placeholders ready for user replacement

## Development

When adding new features to the template:
1. Update exclusions if needed (template-specific files)
2. Test build to ensure distributions are clean
3. Verify placeholders are preserved
4. Check language-specific customizations work correctly
