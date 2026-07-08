# 📦 Template Features Summary

**Version 2.7.0** - May 2026

Quick reference for all features included in the project template.

---

## 🌟 NEW in v2.6.0 — Knowledge MCP Server

### Knowledge MCP Server ⭐
- ✅ **Local MCP server** — Python/FastMCP, streamable HTTP transport, port 9130
- ✅ **150+ documents indexed** — knowledge articles, domain guides, language guides, instruction files
- ✅ **SQLite FTS5 full-text search** — porter-stemming tokenizer, external-content table for fast doc_type filtering
- ✅ **5 queryable tools** — `search_knowledge`, `get_teachable_moment`, `get_pattern`, `get_instruction`, `list_instructions`
- ✅ **Auto-index on startup** — always rebuilt from `.md` files; no stale data
- ✅ **Config via .env** — `KNOWLEDGE_HOST`, `KNOWLEDGE_PORT`, `KNOWLEDGE_REPO_ROOT`
- ✅ **Installer script** (`install.ps1`) — checks Python 3.10+, creates venv, verifies, prints setup instructions
- ✅ **Cross-platform startup** — `start.ps1` (Windows) and `start.sh` (Linux/Mac)
- ✅ **Beginner manual** — `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md`

---

## 🌟 NEW in v2.4.0 — Knowledge Base Integration

### Knowledge Base System ⭐
- ✅ **50 Knowledge Articles** - Curated patterns, best practices, and AL-specific learnings
- ✅ **Organised Sub-folders** - `agents/` (multi-agent), `al/` (AL Language), `tools/` (tool guides)
- ✅ **Central INDEX.md** - Browse by category (Patterns, Best Practices, Solutions, Other)
- ✅ **One-Command Integration** - `@workspace Integrate knowledge files from docs/articles/`
- ✅ **Knowledge Template** - `_KNOWLEDGE_TEMPLATE.md` for new articles

### Copilot Instructions Optimizations ⭐
- ✅ **Table of Contents** - 28 navigation links in 6 logical groups
- ✅ **Quick Reference Boxes** - 3 visual summary boxes for key workflows
- ✅ **Pattern References** - 34 of 35 knowledge patterns linked from instructions (97% coverage)

---

## 🌟 NEW in v2.3.0 — Agent Architecture

### Agent Architecture Enhancement ⭐
- ✅ **Workflow Agent** (`workflow-agent.md`) - GitHub Actions and CI/CD expert
- ✅ **7 Total Agents** - Developer, Reviewer, Spec Writer, Localization, Manual Writer, Workflow, Researcher
- ✅ **Agent Focus Rules** - Prevent over-delegation, enforce git discipline
- ✅ **Agent Chain Tracking** - Loop detection for multi-agent coordination
- ✅ **Parallel Task Delegation** - 3x–5x speedup pattern documented

### Domain & Language Guides ⭐
- ✅ **`docs/domains/`** - 10 domain guides (architecture, database, documentation location, error handling, git workflows, localization, modern patterns, reusable patterns, security, testing)
- ✅ **`docs/languages/`** - 6 language guides (AL Language comprehensive 2,841 lines, AL Quick Ref 1,499 lines, C#, Java, Python, TypeScript)

---

## 🌟 NEW in v2.2.0 — Automation & Tooling

### New Workflows ⭐
- ✅ **Session Compression** (`compress-sessions.yml`) - Monthly automated archive
- ✅ **Daily Manual Check** (`daily-manual-check.yml`) - Checks manuals for updates at 2 AM UTC
- ✅ **Plan B Initialization** (`initialize-copilot-instructions-plan-b.yml`) - One-step form-based init

### New Scripts ⭐
- ✅ **Session Log Compression** (`compress_session_log.py`) - Archive old sessions
- ✅ **DOCX Conversion** (`convert-manual-to-docx.py`) - Markdown → DOCX with template support

### AI Auto-Initialization ⭐
- ✅ **`AI_INIT.md`** - Single-command AI-driven initialization
  - Detects project type automatically from existing files
  - Fills all 35+ placeholders without manual edits
  - Cleans up template artifacts
  - Run: `Read docs/instructions/AI_INIT.md and initialize this project.`

---

## 🌟 NEW in v2.0.0 — Core Features

### Application Structure
- ✅ **3-Layer Architecture** - GUI → Services → Database
- ✅ **Separation of Concerns** - Clean, maintainable code organization
- ✅ **Modular Design** - Easy to extend and customize
- ✅ **Type Hints** - Full Python type annotation support
- ✅ **Error Handling** - Comprehensive exception management

### GUI Framework
- ✅ **PyQt6** - Modern, cross-platform GUI framework
- ✅ **Widgets Library** - Reusable UI components
- ✅ **Responsive Design** - Adapts to different screen sizes
- ✅ **Touch-Friendly** - Minimum 44×44px buttons
- ✅ **Keyboard Shortcuts** - Full keyboard navigation support

### Database
- ✅ **SQLAlchemy ORM** - Database abstraction layer
- ✅ **Multiple DB Support** - SQLite, PostgreSQL, MySQL
- ✅ **Migration Ready** - Structured for Alembic migrations
- ✅ **Transaction Management** - Atomic operations
- ✅ **Relationship Mapping** - Foreign keys, one-to-many, many-to-many

---

## 🌟 NEW in v2.0.0

### Logging System ⭐
- ✅ **Multi-Level Logging** - DEBUG, INFO, WARNING, ERROR, CRITICAL
- ✅ **Color-Coded Console** - Easy visual debugging
- ✅ **Multiple Log Files**
  - Main log (all messages, rotating at 10MB)
  - Errors only (rotating at 10MB)
  - Daily log (30 days retention)
- ✅ **Performance Monitoring** - `PerformanceLogger` utility
- ✅ **Exception Decorators** - `@log_exception` automatic error tracking
- ✅ **Entry/Exit Logging** - `@log_entry_exit` function tracing
- ✅ **Context Manager** - Temporary log level changes
- ✅ **SQLAlchemy Quiet** - Reduces ORM verbosity

**Files:**
- `src/utils/logging_config.py` - Logging system
- `docs/LOGGING_QUICK_REFERENCE.md` - Quick reference
- `docs/development/LOGGING.md` - Full documentation

### Localization/i18n ⭐
- ✅ **Multi-Language Support** - JSON-based translations
- ✅ **Auto-Detection** - Uses system language with fallback
- ✅ **Translation Function** - Simple `tr('key')` usage
- ✅ **Nested Keys** - Organized translation structure
- ✅ **Variable Substitution** - `tr('message', name=value)`
- ✅ **Regional Settings**
  - Date/time formatting
  - Number formatting (decimal, thousands separators)
  - Currency formatting
- ✅ **Translation Tools**
  - Validate all strings use `tr()`
  - Extract translation keys from code
  - Update translation files automatically
  - Generate XLIFF for professional translators

**Files:**
- `src/utils/localization.py` - Translation manager
- `src/utils/translation_tools.py` - Management tools
- `src/translations/en.json` - English translations
- `src/translations/hr.json` - Croatian example

### Date Range Utilities ⭐
- ✅ **Quick Presets** - TODAY, YESTERDAY, LAST_7_DAYS, THIS_WEEK, etc.
- ✅ **Date Validation** - From ≤ To, no future dates, max range
- ✅ **Formatting Helpers** - Consistent date display
- ✅ **Range Calculation** - Start/end dates for presets
- ✅ **Export Filename Generator** - Date-based file naming

**Files:**
- `src/utils/date_range_helper.py` - Date utilities

### Build Automation ⭐
- ✅ **Master Build Scripts**
  - `build-all.ps1` (PowerShell)
  - `build-all.sh` (Bash)
- ✅ **Selective Targeting** - Build only what you need
- ✅ **Parallel Execution** - 2-3x faster builds
- ✅ **Translation Compilation** - `build-translations.ps1`
- ✅ **Force Rebuild** - Clean build option
- ✅ **Skip Options** - Skip translations or ZIP
- ✅ **Colored Output** - Progress indicators
- ✅ **Build Statistics** - Time, success/failure counts
- ✅ **Detailed Logging** - Saved to log files

**Files:**
- `build-all.ps1` - Windows master build
- `build-all.sh` - Linux/Mac master build
- `build-translations.ps1` - Translation compiler

---

## 🛠️ Development Tools

### Testing
- ✅ **pytest Framework** - Unit and integration tests
- ✅ **pytest-cov** - Code coverage reporting
- ✅ **pytest-qt** - PyQt GUI testing
- ✅ **Test Structure** - Organized test directory
- ✅ **Mocking Support** - Test isolation

### Code Quality
- ✅ **black** - Auto code formatting
- ✅ **flake8** - Linting and style checking
- ✅ **mypy** - Static type checking
- ✅ **PEP 8 Compliance** - Python style guide
- ✅ **Type Hints** - Full type annotation

### Security
- ✅ **bcrypt** - Password hashing
- ✅ **Input Validation** - Sanitization utilities
- ✅ **SQL Injection Prevention** - ORM usage
- ✅ **Audit Logging** - Track critical operations
- ✅ **Session Management** - Timeout handling

---

## 🤖 GitHub Integration ⭐ EXPANDED

### Copilot Agents (6 Total)
- ✅ **Developer Agent** - Implementation expert ({{LANGUAGE}} specialist)
  - Understands project architecture
  - Follows coding standards
  - Implements features from specs
  - Writes tests automatically
  - Updates documentation
  - Database operations and GUI development
- ✅ **Reviewer Agent** - Code review and QA specialist
  - Reviews code for quality and security
  - Validates architecture decisions
  - Guides testing strategies
  - Validates specification completeness
  - Ensures best practices adherence
- ✅ **Spec Writer Agent** - Feature specification expert
  - Creates detailed feature specifications
  - Documents database schema changes
  - Defines API contracts and interfaces
  - Outlines implementation phases
  - Creates test scenarios
  - Ensures specification completeness
- ✅ **Localization Agent** - Multi-language expert
  - Manages translation files (JSON-based)
  - Ensures proper use of `tr()` function
  - Maintains translation completeness
  - Handles regional formatting (dates, numbers, currency)
  - Validates translation consistency
- ✅ **Manual Writer Agent** - User documentation expert
  - Creates beginner-friendly step-by-step manuals
  - Writes for non-technical users (no assumed knowledge)
  - DOCX conversion support
  - Covers only application features (not repository operations)
- ✅ **Workflow Agent** (NEW in v2.2.0) - GitHub Actions and CI/CD expert
  - Creates and debugs GitHub Actions workflows
  - Fixes workflow permission issues
  - Handles git operations in automated contexts
  - Optimizes CI/CD pipelines

### GitHub Actions (14 Total) ⭐ EXPANDED
- ✅ **auto-implementation.yml** - Triggers development from approved specs
- ✅ **auto-spec-creation.yml** - Automated specification generation from issues
- ✅ **add-al-app.yml** - Adds new AL Language apps to multi-app projects
- ✅ **build-distributions.yml** - Builds language-specific distribution packages
- ✅ **build-on-demand.yml** - Manual build trigger
- ✅ **code-quality.yml** - Linting, formatting, type checking
- ✅ **compress-sessions.yml** - Monthly automated session log compression
- ✅ **create-from-template.yml** - Creates new project from template
- ✅ **daily-manual-check.yml** - Daily check for outdated user manuals
- ✅ **initialize-copilot-instructions.yml** - Automated project initialization (PR-based)
- ✅ **initialize-copilot-instructions-plan-b.yml** - Minimal direct-commit initialization
- ✅ **initialize-repository.yml** - Full repository initialization
- ✅ **security-on-merge.yml** - Comprehensive security scanning on merge to main
- ✅ **session-reminder.yml** - Ensures session log updates

### Issue Templates (9 Total) ⭐ EXPANDED
- ✅ **Feature Request** (`implement-feature.yml`) - User story format with acceptance criteria
- ✅ **Bug Report** (`bug-report.yml`) - Detailed reproduction steps
- ✅ **Specification Request** (`create-specification.yml`) - Triggers auto-spec workflow
- ✅ **Code Review** (`code-review.yml`) - Review request format
- ✅ **Initialize Repository** (`initialize-project.yml`) - Full project setup
- ✅ **Auto-Generate Manual** (`auto-generate-manual.yml`) - User manual creation
- ✅ **Build Distribution** (`build-distribution.yml`) - Distribution package build
- ✅ **DOCX Conversion** (`docx-conversion-request.yml`) - Markdown to DOCX
- ✅ **Scan Copilot Integration** (`scan-copilot-integration-guide.yml`) - Knowledge integration

---

## 📚 Documentation System ⭐ GREATLY EXPANDED

### Core Documentation
- ✅ **README.md** - Project overview
- ✅ **QUICK_START.md** - Step-by-step setup (template root)
- ✅ **HOW_TO_USE.md** - Template usage guide
- ✅ **TEMPLATE_CHANGELOG.md** - Version history
- ✅ **SESSION_LOG.md** - AI session tracking

### Template Setup Documentation (NEW)
- ✅ **.github/QUICK_START.md** - Multi-speed initialization (5/15/60 min options)
- ✅ **.github/CUSTOMIZATION_CHECKLIST.md** - 7-phase setup guide (detailed)
- ✅ **.github/copilot-instructions.md** - Comprehensive template (1961 lines)
  - Project context and architecture
  - Development standards and patterns
  - Database design guidelines
  - Localization requirements
  - Testing strategies
  - Security best practices
  - Deployment procedures

### Technical Documentation
- ✅ **Architecture Guide** - System design patterns
- ✅ **Development Standards** - Coding rules (Python, PowerShell, etc.)
- ✅ **Testing Guide** - Testing strategies and frameworks
- ✅ **Deployment Guide** - Build and deploy procedures
- ✅ **Logging Guide** - Logging best practices ⭐ NEW

### Feature Management (Complete Structure)
**Specification Management:**
- ✅ **docs/specs/pending/** (NEW)
  - `INDEX.md` - Specification tracking (High/Medium/Low priority)
  - `_SPEC_TEMPLATE.md` - Feature specification template
  - `README.md` - Specification workflow documentation
  - Individual spec files (`FEATURE_*.md`)
  - Status tracking (Planned/In Progress/Completed)
  - Auto-sync with `.github/scripts/sync_index.sh`

**Archive System:**
- ✅ **docs/specs/archive/** (NEW)
  - Completed implementations (`*_IMPLEMENTED_YYYY-MM-DD.md`)
  - Historical documentation
  - Implementation notes and deviations
  - Lessons learned

**Test Documentation:**
- ✅ **docs/test-scenarios/** (NEW)
  - `INDEX.md` - Test scenario tracking
  - `README.md` - Testing workflow and guidelines
  - Test scenario templates
  - Individual test scenarios (`TEST_SCENARIO_*.md`)
  - Test execution tracking

**Organization Documentation:**
- ✅ **docs/cleanup-reports/** (NEW)
  - Project organization reports
  - Completion summaries (`COMPLETION_*.md`)
  - Refactoring documentation
  - Technical debt tracking

### Helper Scripts (NEW)
- ✅ **.github/scripts/sync_index.sh** - INDEX.md synchronization utility
  - Detects stale entries (spec file missing but listed in INDEX)
  - Auto-archives specifications with dates
  - Updates INDEX.md automatically
  - Creates backup before changes
  - Validates all references

---

## 🌍 Multi-Language Support

### Current
- ✅ **Python Template** - Fully implemented (v2.0.0)

### Planned
- 🚧 **C# / .NET** - v2.1.0 (Q1 2026)
- 🚧 **Java / Spring Boot** - v2.1.0 (Q1 2026)
- 🚧 **TypeScript / Electron** - v2.2.0 (Q2 2026)
- 🚧 **Go** - v2.2.0 (Q2 2026)
- 🚧 **Rust** - v3.0.0 (Q3 2026)

**See:** `.github/language-variants/README.md` for details

---

## 📦 Dependencies

### Core Libraries
```
PyQt6>=6.6.0              # GUI framework
SQLAlchemy>=2.0.0         # Database ORM
python-dotenv>=1.0.0      # Environment config
bcrypt>=4.1.0             # Password hashing
python-dateutil>=2.8.2    # Date manipulation
requests>=2.31.0          # HTTP requests
```

### Development Tools
```
pytest>=7.4.0             # Testing
pytest-cov>=4.1.0         # Coverage
pytest-qt>=4.2.0          # Qt testing
black>=23.0.0             # Formatting
flake8>=6.0.0             # Linting
mypy>=1.0.0               # Type checking
```

### Deployment
```
pyinstaller>=6.0.0        # Standalone executables
```

---

## 🚀 Quick Start Commands

### Setup
```bash
# Clone template
git clone your-repo-url

# Install dependencies
pip install -r requirements.txt

# Initialize project
python setup.py
```

### Development
```bash
# Run application
python src/main.py

# Run tests
pytest tests/ -v

# Check coverage
pytest --cov=src tests/

# Format code
black src/

# Lint code
flake8 src/

# Type check
mypy src/
```

### Build
```powershell
# Windows - Build all
.\build-all.ps1

# Windows - Build specific target
.\build-all.ps1 -Target Demo

# Windows - Parallel build
.\build-all.ps1 -Parallel

# Linux/Mac - Build all
./build-all.sh

# Compile translations
.\build-translations.ps1
```

### Logging
```python
# Basic logging
from src.utils.logging_config import get_logger

logger = get_logger(__name__)
logger.info("Application started")
logger.error("Error occurred", exc_info=True)

# Performance monitoring
from src.utils.logging_config import PerformanceLogger

with PerformanceLogger(logger, "Database query"):
    result = slow_operation()

# Exception decorator
from src.utils.logging_config import log_exception

@log_exception(logger)
def risky_function():
    return do_something()
```

### Localization
```python
# Translation
from src.utils.localization import tr

button = QPushButton(tr('common.save'))
message = tr('user.welcome', name=username)

# Tools
python src/utils/translation_tools.py validate
python src/utils/translation_tools.py extract
python src/utils/translation_tools.py update
```

---

## 📊 Statistics ⭐ UPDATED

### Code Organization
- **Source Files**: 20+ {{LANGUAGE}} modules
- **Utilities**: 5 core utility modules
- **Test Coverage Target**: 80%+
- **Documentation Pages**: 80+ (`docs/` sub-folders)
- **Copilot Agents**: 7 (Developer, Reviewer, Spec Writer, Localization, Manual Writer, Workflow, Researcher)
- **GitHub Actions**: 14 workflows
- **Issue Templates**: 9 types
- **Knowledge Base Articles**: 50 curated articles

### Knowledge Base Structure (NEW in v2.3+)
- **`docs/articles/agents/`**: 14 multi-agent pattern articles
- **`docs/articles/al/`**: 12 AL Language specific articles
- **`docs/articles/tools/`**: 6 tool guides (Serena, Ollama, Copilot Chat)
- **`docs/articles/`** (root): 19 universal pattern articles

### Documentation Structure (NEW)
- **Specification System**: `docs/pending-updates/` — INDEX.md + template + README
- **Archive System**: `docs/archive/` — completed implementations with dates
- **Test Scenarios**: `docs/test-scenarios/` — 20+ test scenario documents
- **Cleanup Reports**: `docs/cleanup-reports/` — organisation documentation
- **Domain Guides**: `domains/` — 10 comprehensive domain guides
- **Language Guides**: `languages/` — 6 language-specific guides (AL is 2,841 lines)

### Build System
- **Build Scripts**: 3 (PowerShell + Bash)
- **Build Targets**: Configurable
- **Parallel Support**: Yes
- **Cross-Platform**: Windows, Linux, Mac

### Internationalization
- **Languages Included**: 2 (English, Croatian examples)
- **Translation Keys**: 100+ base keys (expandable)
- **Regional Settings**: Date, number, currency formatting
- **Management Tools**: 4 commands (validate, extract, update, export)
- **Localization Agent**: Dedicated agent for translation management
- **Translation Dictionary**: Auto-reuse existing translations

---

## 🎓 Learning Resources

### Template Documentation
- `README.md` - Template overview
- `QUICK_START.md` - Setup guide (root level)
- `HOW_TO_USE.md` - Usage guide
- `TEMPLATE_CHANGELOG.md` - What's new

### Setup Guides (NEW)
- `.github/QUICK_START.md` - Multi-speed initialization
- `.github/CUSTOMIZATION_CHECKLIST.md` - 7-phase setup
- `.github/copilot-instructions.md` - Comprehensive template (1961 lines)

### Development Guides
- `docs/development/` - Technical guides
- `docs/LOGGING_QUICK_REFERENCE.md` - Logging help
- `docs/specs/pending/README.md` - Specification workflow
- `docs/test-scenarios/README.md` - Testing workflow

### Examples
- Demo application structure
- Test examples in `tests/`
- Translation examples in `src/translations/`
- Build script examples

---

## 💡 Tips & Best Practices

### Do's ✅
- Use `get_logger(__name__)` for logging
- Use `tr('key')` for all user-facing strings
- Follow 3-layer architecture
- Write tests for new features
- Update SESSION_LOG.md after changes
- Use type hints everywhere
- Validate all inputs
- Handle errors gracefully

### Don'ts ❌
- Don't use raw SQL (use ORM)
- Don't hardcode strings (use tr())
- Don't use `import logging` (use get_logger)
- Don't skip tests
- Don't put business logic in GUI
- Don't commit log files
- Don't skip documentation updates

---

## 🔄 Migration from v1.0.0

See `TEMPLATE_CHANGELOG.md` section "How to Update Your Project" for step-by-step migration guide.

**Key Additions:**
1. Copy new utility modules
2. Add translation support
3. Add build scripts
4. Update dependencies
5. Add documentation

**Breaking Changes:** None (fully backward compatible)

---

## 📞 Support

### Template Issues
- Check `QUICK_START.md` for setup help
- Review `HOW_TO_USE.md` for usage
- Read `TEMPLATE_CHANGELOG.md` for changes
- Check documentation in `docs/`

### Development Help
- Use GitHub Copilot agents
- Check code examples in template
- Review test files for patterns
- Read architecture documentation

### Report Issues
Create issue with `[TEMPLATE]` prefix to report bugs or request features for the template itself.

---

## 🆕 Key Highlights in v2.1.0

### Copilot Agents (2 → 4)
- Added **Spec Writer Agent** (950 lines) - Automated feature specifications
- Added **Localization Agent** (500+ lines) - Multi-language translation management

### GitHub Workflows (5 → 8)
- Added **auto-spec-creation.yml** - Generate specs from issues automatically
- Added **security-on-merge.yml** - Comprehensive security scanning (Bandit, Safety)
- Added **initialize-copilot-instructions.yml** - Automated project initialization

### Documentation Structure (NEW)
- **docs/specs/pending/** - Specification tracking with INDEX.md
- **docs/specs/archive/** - Completed implementations archive
- **docs/test-scenarios/** - Test documentation framework
- **docs/cleanup-reports/** - Project organization docs
- **.github/scripts/sync_index.sh** - INDEX.md synchronization utility

### Initialization System (NEW)
- Issue template for automated setup
- Replaces 35+ placeholders automatically
- Creates customized PR with project-specific files
- Multi-speed setup options (5/15/60 minutes)
- Comprehensive guides (QUICK_START.md, CUSTOMIZATION_CHECKLIST.md)

---

**Version**: 2.5.2  
**Last Updated**: May 20, 2026  
**License**: Same as parent project

**Ready to start?** → `QUICK_START.md`  
**Need details?** → `HOW_TO_USE.md`  
**What's new?** → `TEMPLATE_CHANGELOG.md`
