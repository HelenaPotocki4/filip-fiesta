# {{PROJECT_NAME}} Project Template

**Version 2.27.0** - Production-Ready Multi-Language Application Template

**Multi-language template generator** with **comprehensive logging**, **localization/i18n**, **build automation**, GitHub integration, and Copilot agents.

> **Supports**: Python, C#, Java, TypeScript, BC AL (Business Central), Go, Rust, and more!  
> **Note**: This template adapts to your chosen language with appropriate defaults and patterns.

> **Versioning note**: `README.md` and `TEMPLATE_CHANGELOG.md` track the overall
> template release version. `docs/instructions/AI_INIT.md` and `docs/instructions/AI_UPDATE.md` have their own
> prompt-instruction versions and changelogs.

## ⭐ Highlights in v2.10.4

- ⏸ **Compaction STOP signal loss rule** — Before `/compact`, write paused tasks to disk; after compaction treat all next steps as unconfirmed. Enforced in `.claude/rules/`, Copilot Reliability Guardrails, shutdown skill, and initialize skill

📋 **Full changelog**: `TEMPLATE_CHANGELOG.md`
📦 **Feature list**: `.github/TEMPLATE_FEATURES.md`
🌍 **Language variants**: `.github/language-variants/README.md` (TypeScript, Go, Rust, etc.)

## 🌐 Supported Languages

This is a **multi-language template generator** that adapts to your technology choice:

| Language | Status | GUI/UI | Data Access | Testing |
|----------|--------|--------|-------------|---------|
| Python | ✅ Complete | PyQt6 | SQLAlchemy | pytest |
| C# / .NET | ✅ Complete | WPF | Entity Framework Core | xUnit |
| Java | ✅ Complete | JavaFX | Hibernate | JUnit |
| TypeScript | ✅ Complete | React | TypeORM | Jest |
| BC AL | ✅ Complete | BC Web Client | AL Tables | AL Test Codeunits |
| Go | ✅ Complete | Fyne | GORM | testing package |
| Rust | 🚧 Planned | Tauri | Diesel | Cargo test |

**Each language gets appropriate defaults** - no one-size-fits-all approach!

See `docs/LANGUAGE_SPECIFIC_PLACEHOLDERS.md` for detailed language adaptations.

## 🚀 Quick Start

**Source-of-truth routing**:
- **First-time initialization**: `docs/instructions/AI_INIT.md`
- **Ongoing template maintenance**: `docs/instructions/AI_UPDATE.md`
- **Fallback/manual path**: `docs/instructions/QUICK_START.md`

### Option 1: AI-Assisted Initialization ⭐ NEW — Fastest & Easiest

Let an AI assistant (GitHub Copilot, Claude, ChatGPT, etc.) initialize everything for you
automatically — no forms, no manual edits.

1. **Use this template** on GitHub (click "Use this template" button)
2. **Open GitHub Copilot Chat** (or any AI assistant) in your new repository
3. **Paste this single command**:
   ```
   Read `docs/instructions/AI_INIT.md` and initialize this project.
   ```
4. The AI will automatically:
   - Detect your project type, language, and technology stack
   - Populate all `{{PLACEHOLDER}}` values in `.github/copilot-instructions.md`
   - Update `.github/template-config.json`
   - Report what it found and suggest concrete next steps
5. **Review the changes** and start coding!
6. For future template sync/maintenance runs, execute:
   ```
   Read `docs/instructions/AI_UPDATE.md` and update this project.
   ```

**📖 Full prompt details**: [`docs/instructions/AI_INIT.md`](docs/instructions/AI_INIT.md)

---

### Option 2: Automated Workflow (GitHub Actions)

1. **Use this template** on GitHub (click "Use this template" button)
2. **Configure repository permissions** (Repository Admin):
   - Go to **Settings** → **Actions** → **General** → **Workflow permissions**
   - Select **"Read and write permissions"**
   - Check ✅ **"Allow GitHub Actions to create and approve pull requests"**
   - Click **Save**
3. **Run initialization action**: Go to Actions → 🚀 Initialize Repository
4. **Fill in your project details** (name, language, tech stack, etc.)
5. **Review the Pull Request** created by the workflow
6. **Merge and start coding!**

**⚠️ Note**: Step 2 is required only once per repository and needs admin access. Without this, workflows that create PRs will fail with permission errors.

**📖 Complete setup guide**: See **[.github/REPOSITORY_SETUP.md](.github/REPOSITORY_SETUP.md)** for detailed instructions

### Option 3: Manual Setup

1. **Copy this template** to your new project folder
2. **Run interactive script**: `python .github/scripts/initialize_project.py`
3. **Or replace manually** by finding `{{PROJECT_NAME}}` throughout
4. **Update configuration** in `setup.py`, `requirements.txt`, `.github/copilot-instructions.md`
5. **Customize agents** in `.github/agents/` for your domain
6. **Initialize git** and push to GitHub
7. **Start coding!**

📖 **Detailed guide**: `docs/instructions/QUICK_START.md` and `.github/HOW_TO_USE.md`

### Quick Reference Guides

**For specific tasks:**
- 🤖 **[docs/instructions/AI_INIT.md](docs/instructions/AI_INIT.md)** - AI-assisted initialization prompt ⭐ NEW
- 🔄 **[docs/instructions/AI_UPDATE.md](docs/instructions/AI_UPDATE.md)** - AI-assisted maintenance/update prompt ⭐ NEW
- 🔧 **[.github/REPOSITORY_SETUP.md](.github/REPOSITORY_SETUP.md)** - One-time repository setup (Admin guide) ⭐ NEW
- 📘 **[.github/HOW_TO_ADD_NEW_AL_APP.md](.github/HOW_TO_ADD_NEW_AL_APP.md)** - Add Business Central AL apps (5-min guide)
- 📘 **[.github/HOW_TO_USE.md](.github/HOW_TO_USE.md)** - Complete template usage guide
- 📘 **[.github/HOW_TO_PREVENT_WORKFLOW_SPAM.md](.github/HOW_TO_PREVENT_WORKFLOW_SPAM.md)** - Manage GitHub Actions notifications
- 🔌 **[docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md](docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md)** - Knowledge MCP Server setup and usage guide ⭐ NEW

**For complete documentation:**
- 📚 **[docs/development/](docs/development/)** - Full technical references
- 📚 **[docs/test-scenarios/](docs/test-scenarios/)** - Testing guides

## 📁 What's Included

### Core Framework (Language-Adapted)
- ✅ **{{PROGRAMMING_LANGUAGE}}** with modern features
- ✅ **{{GUI_FRAMEWORK}}** for professional desktop/web UI (per language)
- ✅ **{{DATABASE_FRAMEWORK}}** for database operations (per language)
- ✅ **Comprehensive logging** ⭐ NEW - Patterns adapted per language
- ✅ **Localization/i18n** ⭐ NEW - Multi-language support with tools
- ✅ **Date utilities** ⭐ NEW - Range presets, validation, formatting
- ✅ **3-layer architecture** (Presentation → Business Logic → Data)
- ✅ **Testing framework** ({{TEST_FRAMEWORK}}) with examples
- ✅ **Configuration management**

**Supported Languages & Their Defaults**:
- **Python**: Python 3.10+, PyQt6, SQLAlchemy, pytest
- **C#**: C# 12 (.NET 8), WPF, Entity Framework Core, xUnit
- **Java**: Java 17 LTS, JavaFX, Hibernate, JUnit
- **TypeScript**: TypeScript 5.0+, React, TypeORM, Jest
- **BC AL (Business Central)**: AL Extensions v2.0+, BC Web Client, AL Tables, AL Test Tool
- **Go**: Go 1.20+, Fyne, GORM, testing package
- **Rust**: Rust, Tauri, Diesel, Cargo test

### Build & Deployment ⭐ NEW
- ✅ **Master build scripts** (PowerShell and Bash/Shell)
- ✅ **Selective targeting** - Build only what you need
- ✅ **Parallel execution** - 2-3x faster builds
- ✅ **Translation compilation** - Automated i18n builds
- ✅ **Packaging integration** for standalone executables

**Example for Python**: PyInstaller  
**Example for AL Language (Business Central)**: .app file packaging  
**Example for Node.js**: electron-builder, pkg  
**Example for Go**: Native compilation

### GitHub Automation
- ✅ **Custom Copilot Agents** (Developer & Reviewer)
- ✅ **GitHub Actions workflows** (CI/CD, code quality, session reminders)
- ✅ **Issue templates** (feature, bug, spec, review)
- ✅ **Auto-implementation workflow** for feature tracking
- ✅ **Session log system** for project memory across AI sessions
- ✅ **Knowledge base system** ⭐ NEW - Curated patterns, workarounds, and solutions
- ✅ **Knowledge MCP Server** ⭐ NEW - Query the knowledge base from any Claude Code session via MCP tools

### Documentation
- ✅ **Architecture guide** with best practices
- ✅ **Development standards** ({{CODING_STANDARDS}}, logging, testing) ⭐ UPDATED
- ✅ **Logging documentation** ⭐ NEW - Quick reference + comprehensive guide
- ✅ **Localization guide** ⭐ NEW - Translation standards and tools
- ✅ **Template changelog** ⭐ NEW - Version history and migration guide
- ✅ **Feature summary** ⭐ NEW - Complete feature reference
- ✅ **Language variants** ⭐ NEW - Multi-language template support
- ✅ **Pending updates system** for feature planning
- ✅ **Session log** for AI assistant continuity
- ✅ **Deployment guides** and build scripts
- ✅ **Knowledge MCP Server manual** ⭐ NEW - Setup and tool reference

**Example for Python**: PEP 8, Google-style docstrings  
**Example for AL Language (Business Central)**: Microsoft AL Guidelines, XML documentation  
**Example for TypeScript**: ESLint, TSDoc  
**Example for Go**: gofmt, Go conventions

### Development Tools
- ✅ **PyInstaller configuration** for executable builds
- ✅ **Logging system** with console colors and file rotation
- ✅ **Error handling** patterns and custom exceptions
- ✅ **Input validation** utilities
- ✅ **Database utilities** and base models

## 🏗️ Template Structure

```
{{PROJECT_NAME}}/
├── .github/
│   ├── agents/                  # Copilot custom agents
│   │   ├── developer-agent.md   # Implementation agent
│   │   ├── reviewer-agent.md    # Review & specs agent
│   │   └── README.md
│   ├── workflows/               # GitHub Actions
│   │   ├── auto-implementation.yml
│   │   ├── code-quality.yml
│   │   └── session-reminder.yml
│   ├── ISSUE_TEMPLATE/          # Issue templates
│   ├── scripts/                 # Template utility scripts
│   ├── manuals/                 # User manuals
│   ├── src/                     # Template utility source code
│   └── copilot-instructions.md  # Main project instructions
├── docs/                        # All documentation & knowledge
│   ├── articles/                # Knowledge base articles
│   │   └── INDEX.md             # Full article catalog
│   ├── specs/
│   │   ├── pending/             # Feature specifications
│   │   │   ├── INDEX.md
│   │   │   └── _SPEC_TEMPLATE.md
│   │   └── archive/             # Completed specs
│   ├── development/             # Dev docs
│   ├── domains/                 # Domain knowledge guides
│   └── languages/               # Language-specific guides
├── src/                         # Your project source code
│   ├── database/                # Database models/entities
│   │   ├── models.*
│   │   └── database.*
│   ├── services/                # Business logic layer
│   │   └── base_service.*
│   ├── gui/                     # User interface
│   │   ├── main_window.*
│   │   ├── screens/
│   │   ├── dialogs/
│   │   └── widgets/
│   ├── utils/                   # Utilities
│   │   ├── logging_config.*     # Centralized logging
│   │   ├── validators.*
│   │   └── exceptions.*
│   ├── config.*                 # Configuration
│   └── main.*                   # Entry point
├── tests/                       # Test suite
│   ├── test_database/
│   ├── test_services/
│   └── test_utils/
├── logs/                        # Log files (auto-created)
├── data/                        # Database files
├── dependencies.*               # Dependencies manifest
├── setup.*                      # Project setup script
├── knowledge-mcp-server/        # Knowledge MCP Server (Python)
│   ├── server.py                # FastMCP server + 5 tool handlers
│   ├── indexer.py               # Doc crawler + SQLite FTS5 builder
│   ├── install.ps1              # First-time installer (Windows)
│   ├── start.ps1                # Start server (Windows) — add -ShowLog for visible output
│   ├── start.sh                 # Start server (Linux/Mac)
│   ├── .env.example             # Config template (host, port, repo root)
│   └── pyproject.toml           # Python package metadata
├── SESSION_LOG.md               # AI session tracking
└── README.md                    # Project readme

**Example for Python**: .py files, requirements.txt, .spec  
**Example for AL Language (Business Central)**: .al files, app.json, launch.json  
**Example for Node.js**: .ts/.js files, package.json  
**Example for Go**: .go files, go.mod

```

## 🔧 Configuration Steps

### 1. Project Name Setup

Replace `{{PROJECT_NAME}}` in these files:
- [ ] `setup.py` - Project metadata
- [ ] `src/config.py` - APP_NAME constant
- [ ] `.github/copilot-instructions.md` - Project context
- [ ] `.github/agents/*.md` - Agent descriptions
- [ ] `README.md` - Documentation
- [ ] `{{project}}.spec` - Rename to your project name

### 2. Customize Copilot Instructions

Edit `.github/copilot-instructions.md`:
- Update project context and goals
- Define your domain-specific requirements
- Add your business rules
- Update database schema guidance
- Customize user roles and permissions
- Add/confirm reliability guardrails:
  - No-hallucination verification rule (verify before stating)
  - CLI/script flag verification before execution
  - Quality loop for non-trivial changes (fix → test → review → repeat)
  - Specification-writing workflow (docs/specs/pending spec first for non-trivial plans)
  - Context management guidance (`/compact`/cleanup at phase boundaries, not fixed every N messages)
- Keep high-priority instructions at the top (pre-work checklist + verification guardrails before optional/reference sections)

### 3. Configure Agents

Edit `.github/agents/developer-agent.md`:
- Update domain expertise
- Add project-specific standards
- Define implementation workflow

Edit `.github/agents/reviewer-agent.md`:
- Update review criteria
- Add domain-specific validations
- Customize quality standards

### 4. Database Setup

In `src/database/models.*`:
- Define your database models/entities
- Set up relationships
- Add indexes
- Configure foreign keys

**Example for Python/SQLAlchemy**: Define classes with `Base`, relationships with `relationship()`  
**Example for AL Language (Business Central)**: Define AL Tables with `table` keyword, TableRelations  
**Example for TypeScript/TypeORM**: Use decorators like `@Entity`, `@Column`  
**Example for Go/GORM**: Use struct tags for mapping

### 5. Configuration

Edit `src/config.py`:
- Update database connection
- Set logging levels
- Configure application settings
- Add environment variables

## 📦 Dependencies

Core requirements (configure in your dependencies manifest):
- {{GUI_FRAMEWORK}} - UI framework
- {{DATABASE_FRAMEWORK}} - Database ORM/query builder
- {{PASSWORD_LIBRARY}} - Password hashing
- {{TEST_FRAMEWORK}} - Testing framework
- {{ENV_LIBRARY}} - Environment variables

**Example for Python** (`requirements.txt`):
```
PyQt6
SQLAlchemy
bcrypt
pytest
python-dotenv
```

**Example for AL Language (Business Central)** (`app.json`):
```json
{
  "id": "12345678-1234-1234-1234-123456789012",
  "name": "MyApp",
  "publisher": "YourCompany",
  "version": "1.0.0.0",
  "dependencies": [
    {
      "id": "63ca2fa4-4f03-4f2b-a480-172fef340d3f",
      "name": "System Application",
      "publisher": "Microsoft",
      "version": "19.0.0.0"
    }
  ],
  "test": "Test/*.Test.al"
}
```

**Example for Node.js** (`package.json`):
```json
{
  "dependencies": {
    "electron": "^X.X.X",
    "typeorm": "^X.X.X",
    "bcrypt": "^X.X.X"
  },
  "devDependencies": {
    "jest": "^X.X.X"
  }
}
```

## 🏃 Running the Template

**Example for Python**:
```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run application
python src/main.py
```

**Example for AL Language (Business Central)**:
```powershell
# Open VS Code with AL extension
code .

# Press F5 to download symbols and publish
# Or use command palette: AL: Publish
```

**Example for Node.js/TypeScript**:
```bash
# Install dependencies
npm install

# Run in development
npm run dev

# Build and run
npm run build
npm start
```

**Example for Go**:
```bash
# Install dependencies
go mod download

# Run application
go run cmd/main.go
```

## 🧪 Testing

**Example for Python (pytest)**:
```powershell
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_services/test_example.py -v
```

**Example for AL Language (AL Test Tool)**:
```al
// In VS Code, use Test Codeunits
codeunit 50100 "My Test Codeunit"
{
    Subtype = Test;

    [Test]
    procedure TestExample()
    begin
        // Test code
    end;
}

// Run tests: AL: Run All Tests
```

**Example for Node.js (Jest)**:
```bash
# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test
npm test -- test_services/test_example.spec.ts
```

**Example for Go (built-in)**:
```bash
# Run all tests
go test ./...

# Run with coverage
go test -cover ./...

# Run specific package
go test ./services/...
```

## 📝 Development Workflow

### With Copilot Agents

1. **Planning Phase** - Use Reviewer agent
   ```
   @{{YOUR_PROJECT}} Reviewer
   Create specification for [feature] following the template
   ```

2. **Implementation Phase** - Use Developer agent
   ```
   @{{YOUR_PROJECT}} Developer
   Implement [feature] from docs/specs/pending/FEATURE_*.md
   ```

3. **Review Phase** - Use Reviewer agent
   ```
   @{{YOUR_PROJECT}} Reviewer
   Review the implementation of [feature]
   ```

> **Note**: Customize agent names in `.github/agents/` to match your project.

### Manual Workflow

1. Create feature spec in `docs/specs/pending/`
2. Add to `INDEX.md` with priority
3. Implement in phases (Database → Services → GUI → Tests)
4. Test thoroughly
5. Update `SESSION_LOG.md`
6. Archive spec when complete

## 🔨 Building Executable

**Example for Python (PyInstaller)**:
```powershell
# Build with PyInstaller
pyinstaller {{project}}.spec

# Output in dist/{{PROJECT_NAME}}/
```

**Example for AL Language (Business Central)**:
```powershell
# Build .app file
# In VS Code: AL: Package
# Or use command line
alc.exe /project:. /out:.output

# Output: .output/{{PROJECT_NAME}}_1.0.0.0.app
```

**Example for Node.js (electron-builder)**:
```bash
# Build executable
npm run build:electron

# Output in dist/
```

**Example for Go (native)**:
```bash
# Build for current platform
go build -o dist/{{PROJECT_NAME}} cmd/main.go

# Cross-compile for Windows
GOOS=windows GOARCH=amd64 go build -o dist/{{PROJECT_NAME}}.exe cmd/main.go
```

## 📋 Best Practices Included

### Code Quality
- ✅ Type safety (type hints/annotations/interfaces)
- ✅ Comprehensive documentation
- ✅ {{CODING_STANDARDS}} compliance
- ✅ Centralized logging
- ✅ Proper error handling
- ✅ Input validation

**Example for Python**: Type hints, Google-style docstrings, PEP 8  
**Example for AL Language (Business Central)**: XML documentation, CamelCase naming, Microsoft AL Guidelines  
**Example for TypeScript**: TypeScript strict mode, TSDoc, ESLint  
**Example for Go**: gofmt, godoc comments, go vet

### Database
- ✅ ORM/query builder (no raw SQL)
- ✅ Transaction management
- ✅ Foreign key constraints
- ✅ Proper indexing
- ✅ Migration support

**Example for Python**: SQLAlchemy, Alembic migrations  
**Example for AL Language (Business Central)**: AL Tables, Table Extensions, data upgrade codeunits  
**Example for Node.js**: TypeORM, Sequelize with migrations  
**Example for Go**: GORM, golang-migrate

### Testing
- ✅ Unit tests for business logic
- ✅ Integration tests for workflows
- ✅ Mock external dependencies
- ✅ 80%+ coverage target

**Example for Python**: pytest, unittest.mock  
**Example for AL Language (Business Central)**: AL Test Codeunits, Test Pages  
**Example for Node.js**: Jest, Mocha  
**Example for Go**: testing package, testify

### Security
- ✅ Password hashing (bcrypt)
- ✅ Input validation
- ✅ SQL injection prevention
- ✅ Audit logging

## 🎨 UI Development

### {{GUI_FRAMEWORK}} Standards
- Touch-friendly controls (44×44px minimum for desktop, appropriate for web)
- Responsive layouts
- Clear error messages
- Loading indicators
- Keyboard shortcuts/accessibility

**Example for Desktop (PyQt6, Electron)**:
- Window-based architecture
- Native widgets/components
- Desktop patterns (menus, toolbars)

**Example for Web (React, Vue, Angular)**:
- Component-based architecture
- Responsive design
- Web patterns (navbar, cards)

### Architecture
```
LoginView → MainView → Screens/Pages
                    → Dialogs/Modals
                    → Components (reusable)
```

## 📊 Logging System

Centralized logging with:
- Console output (color-coded)
- File rotation (10MB max)
- Daily logs (30 days retention)
- Error-only logs
- Performance monitoring

**Example for Python**:
```python
from src.utils.logging_config import get_logger

logger = get_logger(__name__)
logger.info("Operation completed")
logger.error("Error occurred", exc_info=True)
```

**Example for AL Language (Business Central)**:
```al
// Use built-in telemetry system
Session.LogMessage('MyApp-001', 'Operation completed', Verbosity::Normal, DataClassification::SystemMetadata);
Session.LogMessage('MyApp-002', 'Error occurred', Verbosity::Error, DataClassification::SystemMetadata);
```

**Example for Node.js (Winston)**:
```typescript
import { getLogger } from './utils/logging_config';

const logger = getLogger(__filename);
logger.info('Operation completed');
logger.error('Error occurred', { error: err });
```

**Example for Go (logrus)**:
```go
import "github.com/sirupsen/logrus"

log := logrus.WithField("module", "mymodule")
log.Info("Operation completed")
log.WithError(err).Error("Error occurred")
```

## 🤖 GitHub Automation

### Workflows
- **auto-implementation.yml** - Feature tracking and automation
- **code-quality.yml** - Linting, tests, coverage
- **session-reminder.yml** - Session log reminders

### Issue Templates
- **implement-feature.yml** - Implementation tasks
- **create-specification.yml** - Spec creation
- **bug-report.yml** - Bug tracking
- **code-review.yml** - Review requests

## 📖 Documentation

All documentation templates included:
- Architecture guide
- Development standards
- Testing guide
- Deployment checklist
- API documentation (if needed)

## 🔄 Session Management

The template includes `SESSION_LOG.md` for tracking:
- Development sessions
- Changes made
- Pending work
- Known issues
- Current project state

This enables AI assistants to maintain context across sessions.

## 🎯 What to Customize

### Must Customize
- Project name and description
- Database models (domain-specific)
- Business logic services
- GUI screens and layouts
- Copilot instructions (domain context)

### Optional Customization
- Logging configuration
- Testing framework
- Build scripts
- Documentation structure

### Keep As-Is
- Logging system implementation
- Error handling patterns
- GitHub workflows structure
- Agent framework
- Session log system

## 🚀 Next Steps

1. Copy template to new project
2. Run find-replace for `{{PROJECT_NAME}}`
3. Update copilot instructions
4. Define database models
5. Build your services
6. Create GUI screens
7. Write tests
8. Deploy!

## 💡 Tips

- Follow the 3-layer architecture strictly
- Use Copilot agents for faster development
- Update SESSION_LOG.md regularly
- Write tests as you code
- Keep specifications detailed
- Log important operations
- Review code before committing

## 📞 Support

This template is based on production application architecture.

For questions or improvements, refer to:
- `.github/copilot-instructions.md` - Project standards
- `docs/development/ARCHITECTURE.md` - Architecture guide
- `.github/agents/README.md` - Agent usage
- `.github/language-variants/` - Language-specific examples

---

**Happy Coding! 🎉**
