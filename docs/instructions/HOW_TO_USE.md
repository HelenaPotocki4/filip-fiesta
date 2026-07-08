# 🎯 Template Usage Instructions

**Version 2.1.0** - Updated January 23, 2026

## What is This Template?

A **multi-language project template generator** with **enterprise-grade features** that adapts to your chosen technology stack:

- Professional project structure
- {{GUI_FRAMEWORK}} for professional UI (language-specific)
- {{DATABASE_FRAMEWORK}} for database operations (language-specific)
- **Comprehensive logging patterns** (adapted per language) ⭐ NEW
- **Localization/i18n support** (multi-language, translation tools) ⭐ NEW
- **Build automation scripts** (PowerShell/Bash master builds) ⭐ NEW
- **Date range utilities** (presets, validation, formatting) ⭐ NEW
- GitHub Copilot custom agents
- Automated workflows
- Testing framework (language-specific)
- Complete documentation

## Supported Languages

This template supports **multiple programming languages**, each with appropriate defaults:

| Language       | GUI/UI                   | Data Access           | Testing           | Build Tool   |
| -------------- | ------------------------ | --------------------- | ----------------- | ------------ |
| **Python**     | PyQt6                    | SQLAlchemy            | pytest            | pip          |
| **C# / .NET**  | WPF                      | Entity Framework Core | xUnit             | dotnet       |
| **Java**       | JavaFX                   | Hibernate             | JUnit             | Maven        |
| **TypeScript** | React                    | TypeORM/Prisma        | Jest              | npm          |
| **BC AL**      | BC Web Client (Built-in) | AL Tables             | AL Test Codeunits | AL Compiler  |
| **Go**         | Fyne                     | GORM                  | testing package   | go build     |
| **Rust**       | Tauri                    | Diesel                | Cargo test        | cargo        |
| **Other**      | Customizable             | Customizable          | Customizable      | Customizable |

**See `docs/LANGUAGE_SPECIFIC_PLACEHOLDERS.md` for detailed language adaptations**

📋 **See TEMPLATE_CHANGELOG.md for full v2.0.0 feature list**

## Who Should Use This?

✅ Building desktop, web, or business applications\
✅ Want professional structure from day one\
✅ Using GitHub Copilot for development\
✅ Need automated quality checks\
✅ Want reusable architecture pattern\
✅ Working in Python, C#, Java, TypeScript, BC AL, Go, Rust, or other languages

**This is NOT a Python-only template** - it's a multi-language template generator that adapts to your technology choice.

## What's Pre-Configured?

### Development Environment (Language-Adapted)

- {{PROGRAMMING_LANGUAGE}} modern structure
- {{GUI_FRAMEWORK}} for user interface (adapted per language)
- {{DATABASE_FRAMEWORK}} database ORM/query builder (adapted per language)
- {{TEST_FRAMEWORK}} testing framework (adapted per language)
- **Comprehensive logging patterns** ⭐ NEW
  - Multi-level logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
  - Adapted for each language's logging framework
  - Console and file output patterns
  - Performance monitoring utilities
  - Exception handling decorators/patterns
- **Localization/i18n support** ⭐ NEW
  - Multi-language translation system (adapted per framework)
  - JSON-based translation files
  - Translation validation and extraction tools
  - Regional settings (date, number, currency formats)
- **Date range utilities** ⭐ NEW
  - Quick date presets (TODAY, LAST_7_DAYS, etc.)
  - Date range validation
  - Formatting helpers

**Example for Python**: Python 3.10+, PyQt6, SQLAlchemy, pytest\
**Example for AL Language (Business Central)**: AL Extensions v2.0+, BC Web Client, AL Tables, AL Test Tool\
**Example for Node.js**: TypeScript, Electron/React, TypeORM, Jest\
**Example for Go**: Go 1.20+, Fyne, GORM, testing package

### Build & Deployment ⭐ NEW

- Master build scripts (`build-all.ps1`, `build-all.sh`)
- Translation compilation
- Selective targeting and parallel execution
- Packaging integration for standalone executables

**Example for Python**: PyInstaller, cx_Freeze\
**Example for AL Language (Business Central)**: .app file packaging (AL: Package command)\
**Example for Node.js**: electron-builder, pkg\
**Example for Go**: Native go build with cross-compilation

### GitHub Integration

- **4 Custom Copilot Agents** (Developer, Reviewer, Spec Writer, Localization) ⭐ UPDATED
- **8 GitHub Actions Workflows** (CI/CD, quality, security, automation) ⭐ UPDATED
- **Initialization System** (automated project setup from template) ⭐ NEW
- Issue templates (features, bugs, specs, reviews, initialization)
- Auto-implementation workflow
- Session log for AI continuity

### Documentation

- Architecture guidelines
- Development standards (including PowerShell) ⭐ NEW
- Testing strategies
- Deployment guides
- **Complete documentation structure** (specs, archive, test scenarios, cleanup reports) ⭐ NEW
- Feature specification system with INDEX.md tracking
- **Logging documentation** (quick reference + comprehensive guide) ⭐ NEW

## Files Overview

### Core Files

- `README.md` - Template overview
- `QUICK_START.md` - Step-by-step setup guide
- `setup.py` - Automated project initialization
- `requirements.txt` - Python dependencies
- `SESSION_LOG.md` - AI session tracking

### Configuration

- `.github/copilot-instructions.md` - Main project instructions (CUSTOMIZE THIS!)
- `.github/agents/` - Copilot agent definitions
- `.github/workflows/` - GitHub Actions
- `.github/ISSUE_TEMPLATE/` - Issue forms

### Source Structure

```
src/
├── database/       # Database models/entities
├── services/       # Business logic layer
├── gui/            # User interface (desktop/web)
├── utils/          # Utilities ⭐ EXPANDED
│   ├── logging_config.*        # Centralized logging (NEW)
│   ├── localization.*          # i18n/translation (NEW)
│   ├── translation_tools.*     # Translation management (NEW)
│   ├── date_range_helper.*     # Date utilities (NEW)
│   └── validators.*            # Input validation
└── translations/   # Language files (JSON) ⭐ NEW
    ├── en.json     # English
    └── *.json      # Other languages

**Example file extensions**:
- Python: .py
- AL Language (Business Central): .al
- TypeScript/JavaScript: .ts, .js
- Go: .go
```

### Build Scripts ⭐ NEW

```
build-all.ps1           # Master build script (PowerShell)
build-all.sh            # Master build script (Bash)
build-translations.*    # Compile translations

**Adapt to your language**:
- Python: .ps1/.sh scripts calling Python
- AL Language (Business Central): app.json defines build configuration
- Node.js: npm scripts in package.json
- Go: Makefile or Go build scripts
```

### Documentation ⭐ EXPANDED

```
docs/
├── pending-updates/        # Feature specifications (NEW structure)
│   ├── INDEX.md            # Spec tracking (High/Medium/Low priority)
│   ├── _SPEC_TEMPLATE.md   # Specification template
│   └── README.md           # Workflow documentation
├── archive/                # Completed implementations
│   └── *_IMPLEMENTED_*.md  # Archived specs with dates
├── test-scenarios/         # Test documentation (NEW)
│   ├── INDEX.md            # Test scenario tracking
│   ├── README.md           # Testing workflow
│   └── TEST_SCENARIO_*.md  # Individual test scenarios
├── cleanup-reports/        # Organization documentation (NEW)
│   └── COMPLETION_*.md     # Project organization reports
├── development/            # Dev guides
│   └── LOGGING.md          # Logging guide (NEW)
├── deployment/             # Deploy guides
└── LOGGING_QUICK_REFERENCE.md  # Logging quick ref (NEW)
```

## Customization Steps

### ⚡ Quick Start with Plan B (Recommended) ⭐ NEW

**The fastest, most reliable way to initialize your repository:**

1. Go to **Actions** tab → **"🔧 Initialize Copilot Instructions (Plan B - Minimal)"**
1. Click **"Run workflow"**
1. Fill in the form (project name, language, tech stack, architecture)
1. Click **"Run workflow"** button
1. Wait 30-60 seconds - Done! ✅

**What Plan B does:**

- ✅ Updates configuration in `.github/copilot-instructions.md`
- ✅ Commits directly to default branch (no PR permission issues)
- ✅ Avoids PR-creation permission issues (still subject to branch protection and `GITHUB_TOKEN` write access)
- ✅ Takes less than 1 minute

**See**: `docs/test-scenarios/USER_MANUAL_PLAN_B_INITIALIZATION.md` for complete guide

**Why Plan B?**

- **Simple**: Configure one file instead of dozens
- **Fewer Issues**: Avoids pull request permission errors
- **Fast**: Minimal changes, quick execution
- **Flexible**: Edit configuration anytime

______________________________________________________________________

### Traditional Approach (Full Template Customization)

If you prefer to customize ALL template files (not just configuration):

### 1. Essential (Must Do)

📋 **Complete Placeholder List**: See [docs/PLACEHOLDER_REFERENCE.md](docs/PLACEHOLDER_REFERENCE.md) for all 35+ placeholders with descriptions and examples.

Replace `{{PROJECT_NAME}}` with your project name in:

- [ ] `setup.*` (or equivalent setup script)
- [ ] Dependencies manifest file
- [ ] `SESSION_LOG.md`
- [ ] `src/config.*` (when you create it)
- [ ] All `.github/` files

**Example for Python**: setup.py, requirements.txt, config.py\
**Example for AL Language (Business Central)**: app.json, launch.json\
**Example for Node.js**: package.json, tsconfig.json\
**Example for Go**: go.mod, config.go

### 2. Important (Should Do)

**Update `.github/copilot-instructions.md`:**

- Project overview and goals
- Domain-specific requirements
- Business rules
- Database schema guidance
- User roles and permissions
- Security requirements

**Customize `.github/agents/`:**

- Update Developer agent for your domain
- Update Reviewer agent for your standards
- Add project-specific workflows

**Define Database Models:**

- Create models in `src/database/models.*`
- Define relationships
- Add indexes
- Set up migrations

**Example for Python/SQLAlchemy**:

```python
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
```

**Example for AL Language (Business Central)**:

```al
table 50100 "My User"
{
    DataClassification = CustomerContent;
    
    fields
    {
        field(1; "No."; Code[20])
        {
            DataClassification = CustomerContent;
        }
        field(2; Name; Text[100])
        {
            DataClassification = CustomerContent;
        }
    }
    
    keys
    {
        key(PK; "No.")
        {
            Clustered = true;
        }
    }
}
```

**Example for TypeScript/TypeORM**:

```typescript
@Entity()
export class User {
  @PrimaryGeneratedColumn()
  id: number;
  
  @Column()
  name: string;
}
```

**Example for Go/GORM**:

```go
type User struct {
    ID   uint   `gorm:"primaryKey"`
    Name string `gorm:"size:100"`
}
```

### 3. Optional (Nice to Have)

- Add project logo
- Customize color scheme
- Add additional workflows
- Create custom issue templates
- Add project-specific utilities

## How to Use

### Method 1: Copy and Customize

1. Copy entire `_PROJECT_TEMPLATE` folder
1. Rename to your project name
1. Run find-replace for `{{PROJECT_NAME}}`
1. Run `python setup.py`
1. Customize copilot instructions
1. Start coding!

### Method 2: Use as Reference

1. Create new project
1. Copy relevant files from template
1. Adapt to your needs
1. Keep template for future projects

## What Makes This Template Special?

### 1. Copilot-Native Development ⭐ EXPANDED

**4 Custom Agents** that understand your project:

- **Developer Agent** - Expert implementation (coding, testing, debugging)
- **Reviewer Agent** - Code review and quality assurance
- **Spec Writer Agent** (NEW) - Creates detailed feature specifications (950 lines)
- **Localization Agent** (NEW) - Multi-language translation management (500+ lines)

All agents are pre-configured with project context and best practices.

### 2. AI Session Continuity

`SESSION_LOG.md` provides memory across sessions:

- Tracks what was done
- Documents pending work
- Notes known issues
- Maintains project state

### 3. Automated Quality Checks ⭐ EXPANDED

**8 GitHub Actions Workflows** for:

**Existing (5 workflows):**

- Code quality (PEP 8, linting)
- Test coverage (80%+ target)
- CI/CD pipeline
- Session log reminders
- Auto-implementation from specs

**NEW (3 workflows):**

- **auto-spec-creation.yml** - Automated specification generation from issues
- **security-on-merge.yml** - Comprehensive security scanning (Bandit, Safety, dependency checks)
- **initialize-copilot-instructions.yml** - Automated project initialization with placeholder replacement

### 4. Feature Management ⭐ ENHANCED

Systematic approach to features with **complete documentation structure**:

**Specification Management:**

- Specification templates (`docs/specs/pending/_SPEC_TEMPLATE.md`)
- Priority tracking with INDEX.md (High/Medium/Low priorities)
- Automated spec creation workflow (via GitHub issue → workflow)
- Implementation phases
- Archive system when complete (`docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix)
- Synchronization utility `.github/scripts/sync_index.sh`

**Test Documentation:**

- Test scenario templates
- Test tracking INDEX.md
- Workflow documentation (README.md)

**Organization:**

- Cleanup reports tracking (`docs/cleanup-reports/`)
- Historical documentation archive

### 5. Professional Architecture

3-layer pattern:

```
Presentation Layer (UI)
   ↓
Business Logic Layer (Services)
   ↓
Data Layer (Database/ORM)
```

Works for all architectures - desktop GUI, web API, or both.

### 6. Logging System ⭐ NEW

Production-ready logging out of the box:

- **Multiple log files**:
  - `logs/app.log` - All messages (rotating at 10MB)
  - `logs/errors.log` - Errors only
  - `logs/app_daily.log` - Daily logs (30 days retention)
- **Color-coded console** for easy debugging
- **Performance monitoring** with performance logger
- **Exception decorators** for automatic error logging
- **Configurable levels** (DEBUG, INFO, WARNING, ERROR, CRITICAL)

**Quick Start (example for Python)**:

```python
from src.utils.logging_config import get_logger

logger = get_logger(__name__)
logger.info("Application started")
logger.error("Something went wrong", exc_info=True)
```

**Quick Start (example for AL Language (Business Central))**:

```al
// Use Session object for telemetry
Session.LogMessage('MyApp-001', 'Application started', Verbosity::Normal, DataClassification::SystemMetadata);
Session.LogMessage('MyApp-002', StrSubstNo('Error: %1', GetLastErrorText()), Verbosity::Error, DataClassification::SystemMetadata);
```

**Quick Start (example for TypeScript)**:

```typescript
import { getLogger } from './utils/logging_config';

const logger = getLogger(__filename);
logger.info('Application started');
logger.error('Something went wrong', error);
```

**Quick Start (example for Go)**:

```go
import log "github.com/sirupsen/logrus"

log.WithField("module", "main").Info("Application started")
log.WithError(err).Error("Something went wrong")
```

📖 **Full guide**: `docs/LOGGING_QUICK_REFERENCE.md`

### 7. Localization/i18n ⭐ NEW

Multi-language support ready to use:

- **Translation files**: JSON-based in `src/translations/`
- **Auto-detection**: Uses system language with fallback to English
- **Translation function**: `tr('key.path')` or equivalent for all user-facing strings
- **Regional formats**: Date, number, currency formatting
- **Management tools**: Validate, extract, update, and export translations

**Quick Start (example for Python)**:

```python
from src.utils.localization import tr

# In your UI code
button_text = tr('common.save')
label_text = tr('user.welcome', name=username)
```

**Quick Start (example for AL Language (Business Central))**:

```al
// Use XLIFF files for localization
// In Pages/Codeunits:
Caption = 'Save';  // Defined in .xlf file
Label = StrSubstNo(WelcomeLbl, Username);  // WelcomeLbl defined with CaptionClass

// XLIFF file (translations/MyApp.g.xlf):
// <trans-unit id="SaveBtn">
//   <source>Save</source>
//   <target>Spremi</target>
// </trans-unit>
```

**Quick Start (example for TypeScript)**:

```typescript
import { tr } from './utils/localization';

// In your UI code
const buttonText = tr('common.save');
const labelText = tr('user.welcome', { name: username });
```

**Translation Tools (example for Python)**:

```bash
# Validate all strings use tr()
python src/utils/translation_tools.py validate

# Extract translation keys from code
python src/utils/translation_tools.py extract

# Update translation files with new keys
python src/utils/translation_tools.py update
```

📖 **Guidelines**: See copilot-instructions.md section on Localization

### 8. Build Automation ⭐ NEW

One command to build everything:

**Helper Scripts:**

- `.github/scripts/sync_index.sh` - INDEX.md synchronization (detects stale entries, auto-archives)

**Example for PowerShell**:

```powershell
# Windows
.\build-all.ps1                    # Build all targets
.\build-all.ps1 -Target AppName    # Build specific target
.\build-all.ps1 -Parallel          # Parallel builds (faster)
```

**Example for AL Language (Business Central)**:

```powershell
# In VS Code with AL extension
# Use Command Palette: AL: Package
# Or configure tasks.json for custom build
```

**Example for Bash**:

```bash
# Linux/Mac
./build-all.sh                     # Build all targets
./build-all.sh -t AppName          # Build specific target
./build-all.sh -p                  # Parallel builds
```

**Example for Node.js (npm scripts)**:

```bash
npm run build                      # Build all
npm run build:app                  # Build specific
```

**Features:**

- Selective targeting (build only what you need)
- Parallel execution (2-3x faster)
- Force rebuild option
- Skip options (translations, packaging)
- Colored output with progress
- Build statistics and logs

📖 **Full guide**: Coming soon in docs/deployment/

### 9. Initialization System ⭐ NEW

**Automated Project Setup** from template:

**Features:**

- GitHub issue template for initialization (`.github/ISSUE_TEMPLATE/initialize-copilot-instructions.yml`)
- Automated workflow replaces 35+ placeholders with project-specific values
- Creates customized PR with project-ready `copilot-instructions.md`
- Guided setup with CUSTOMIZATION_CHECKLIST.md (7 phases)
- Multiple setup speeds: 5-minute, 15-minute, full customization

**Placeholders Replaced:**

- `{{PROJECT_NAME}}` - Your project name
- `{{PROGRAMMING_LANGUAGE}}` - Python, TypeScript, Go, etc.
- `{{GUI_FRAMEWORK}}` - PyQt6, Electron, Fyne, etc.
- `{{DATABASE_FRAMEWORK}}` - SQLAlchemy, TypeORM, GORM, etc.
- `{{TEST_FRAMEWORK}}` - pytest, Jest, Go testing, etc.
- `{{PACKAGE_MANAGER}}` - pip, npm, go mod, etc.
- And 30+ more project-specific customizations

**Setup Options:**

1. **Quick Start (5 min)** - Basic placeholders only
1. **Standard Setup (15 min)** - Common customizations
1. **Full Customization (30-60 min)** - Complete project-specific setup

**Quick Start:**

1. Create GitHub issue: "Initialize Copilot Instructions"
1. Select initialization template
1. Fill in project details
1. Workflow creates PR with customized files
1. Review and merge PR
1. Start developing!

📖 **Guides:**

- `.github/QUICK_START.md` - Multi-speed setup options
- `.github/CUSTOMIZATION_CHECKLIST.md` - 7-phase detailed guide

## Common Use Cases

### Use Case 1: Desktop Business Application

- Customize database models for your domain
- Build UI for your workflows
- Add business rules to services
- Perfect for: CRM, inventory, accounting, etc.

**Example Tech Stacks**:

- Python: PyQt6 + SQLAlchemy + SQLite
- AL Language (Business Central): BC Web Client + AL Tables + BC Database
- Node.js: Electron + TypeORM + SQLite
- Go: Fyne + GORM + SQLite

### Use Case 2: Web Application

- Define data models
- Create REST API endpoints
- Build frontend with modern framework
- Perfect for: Admin panels, dashboards, SaaS

**Example Tech Stacks**:

- Python: FastAPI + SQLAlchemy + React
- AL Language (Business Central): BC Web Services + AL Tables + Web Client
- Node.js: Express + TypeORM + Vue
- Go: Gin + GORM + Angular

### Use Case 3: Data Management Tool

- Simple setup for internal apps
- User management pre-configured
- Logging and audit built-in
- Perfect for: Data tools, utilities, etc.

**Works with**: Any tech stack above

## Tips for Success

### Do's ✅

- Read QUICK_START.md thoroughly
- Customize copilot instructions first
- Define database models early
- Use Copilot agents consistently
- Update SESSION_LOG.md regularly
- Write tests as you code
- Follow 3-layer architecture
- **Create test scenarios before documentation**
- **Analyze logs after user testing**
- **Wait for user "OK" before updating docs**

### Don'ts ❌

- Don't skip customization
- Don't ignore the architecture
- Don't write raw SQL (use ORM)
- Don't skip tests
- Don't forget session logs
- Don't put business logic in GUI
- Don't skip error handling
- **Don't update documentation before user confirms tests pass**
- **Don't skip test scenario creation**
- **Don't ignore log analysis when issues occur**

## Support

### Template Issues

- Check QUICK_START.md
- Review TEMPLATE_README.md
- Check .github/copilot-instructions.md

### Development Help

- Use Copilot agents
- Check docs/development/
- Review examples in template

### GitHub Automation

- Check .github/workflows/
- Review issue templates
- Read agent definitions

## Version History

- **v2.1** - Documentation & Automation Release (January 23, 2026)

  - 4 Copilot agents (added Spec Writer, Localization)
  - 8 GitHub workflows (added auto-spec, security, initialization)
  - Complete documentation structure (specs, archive, test scenarios)
  - Initialization system (automated setup from template)
  - Helper scripts (sync_index.sh)
  - Comprehensive copilot-instructions.md (1961 lines)

- **v2.0** - Enhanced template release (January 4, 2026)

  - Comprehensive logging system
  - Localization/i18n support
  - Build automation
  - Date range utilities
  - PowerShell standards
  - Multi-language support

- **v1.0** - Initial template release (December 23, 2025)

  - {{TECH_STACK}} framework
  - 2 Custom Copilot agents (Developer, Reviewer)
  - 5 GitHub workflows
  - Complete documentation

## Future Enhancements

Planned additions:

- Multi-language template variants (C#, Java, TypeScript, Go, Rust)
- Database migration templates (Alembic, Flyway)
- Advanced GUI widgets library
- Docker containerization support
- Cloud deployment templates (AWS, Azure, GCP)
- API template option with OpenAPI/Swagger
- Microservices architecture option

______________________________________________________________________

**Questions?** Check the docs or ask your Copilot agents!

**Ready to start?** Go to QUICK_START.md

**Need details?** Read TEMPLATE_README.md
