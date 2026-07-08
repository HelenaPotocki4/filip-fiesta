# 📋 Project Template Placeholder Reference

**Version**: 2.1.0\
**Last Updated**: January 23, 2026\
**Purpose**: Complete reference for all placeholders in the project template

______________________________________________________________________

## 📖 Overview

This document lists and describes **all placeholders** used throughout the project template. Placeholders are marked with double curly braces `{{PLACEHOLDER_NAME}}` and must be replaced with project-specific values when initializing a new project.

**Total Placeholders**: 35+\
**Automated Replacement**: Available via GitHub workflow (see [Automated Setup](#automated-setup))

______________________________________________________________________

## 🎯 Core Project Placeholders

These placeholders define the fundamental characteristics of your project.

### `{{PROJECT_NAME}}`

**Purpose**: Your project's name\
**Example**: `TaskMaster`, `InventoryPro`, `OrderManager`\
**Used In**:

- `setup.py` - Project metadata
- `requirements.txt` - Package name comment
- `.github/copilot-instructions.md` - Throughout documentation
- `.github/agents/*.md` - Agent context
- `SESSION_LOG.md` - Session tracking
- `README.md` - Project title and references
- Configuration files

**Replacement Pattern**:

```bash
# Find all occurrences
grep -r "{{PROJECT_NAME}}" .

# Replace (example)
sed -i 's/{{PROJECT_NAME}}/TaskMaster/g' **/*.md
```

______________________________________________________________________

### `{{PROJECT_DESCRIPTION}}`

**Purpose**: Brief description of what your project does\
**Example**: `"A task management system for teams"`, `"Inventory tracking for retail stores"`\
**Used In**:

- `setup.py` - Package description metadata

**Replacement Example**:

```python
PROJECT_DESCRIPTION = "A task management system for teams"
```

______________________________________________________________________

### `{{AUTHOR}}`

**Purpose**: Project author name or organization\
**Example**: `"John Doe"`, `"Acme Corp"`, `"Your Company Name"`\
**Used In**:

- `setup.py` - Author metadata

**Replacement Example**:

```python
AUTHOR = "John Doe"
```

______________________________________________________________________

## 🔧 Technical Stack Placeholders

Define your technology choices.

### `{{LANGUAGE}}` / `{{PROGRAMMING_LANGUAGE}}`

**Purpose**: Primary programming language\
**Example**: `Python 3.10+`, `C# 12`, `TypeScript 5.0`, `BC AL`, `Go 1.20+`, `Java 17`\
**Used In**:

- `.github/copilot-instructions.md` - Language-specific instructions
- `.github/agents/*.md` - Agent expertise configuration
- Documentation files

**Replacement Example**:

```markdown
**Language**: Python 3.10+
```

**Language-Specific Examples**:

- Python: `Python 3.10+`
- C#: `C# 12 (.NET 8)`
- TypeScript: `TypeScript 5.0`
- BC AL (Business Central): `AL Extensions v2.0+`
- Go: `Go 1.20+`
- Java: `Java 17 LTS`

______________________________________________________________________

### `{{TECH_STACK}}`

**Purpose**: Complete technology stack description\
**Example**: `Python/PyQt6/SQLAlchemy`, `C#/ASP.NET Core/EF Core`, `TypeScript/React/TypeORM`\
**Used In**:

- `.github/copilot-instructions.md` - Stack overview
- Documentation files
- README.md

**Replacement Example**:

```markdown
**Tech Stack**: Python/PyQt6/SQLAlchemy/PostgreSQL
```

______________________________________________________________________

### `{{GUI_FRAMEWORK}}`

**Purpose**: GUI framework used (or "N/A" for backend-only)\
**Example**: `PyQt6`, `WPF`, `Electron`, `BC Web Client`, `Fyne`, `N/A (Backend API)`\
**Used In**:

- `.github/copilot-instructions.md` - GUI development guidelines
- `.github/agents/*.md` - Agent expertise
- Documentation files

**Framework Examples by Language**:

- Python: `PyQt6`, `Tkinter`, `wxPython`
- C#: `WPF`, `WinForms`, `MAUI`
- TypeScript: `Electron`, `React`, `Vue`, `Angular`
- BC AL: `BC Web Client`
- Go: `Fyne`, `Qt bindings`
- N/A: Backend-only projects

______________________________________________________________________

### `{{DATABASE}}` / `{{DATABASE_FRAMEWORK}}`

**Purpose**: Database system and ORM/query builder\
**Example**:

- Database: `PostgreSQL`, `SQL Server`, `SQLite`, `MySQL`, `MongoDB`
- Framework: `SQLAlchemy`, `Entity Framework Core`, `TypeORM`, `BC Tables`, `GORM`

**Used In**:

- `.github/copilot-instructions.md` - Database design guidelines
- Documentation files

**Replacement Examples**:

```markdown
**Database**: PostgreSQL 14+
**ORM**: SQLAlchemy 2.0+
```

**Common Combinations**:

- Python: `SQLite` + `SQLAlchemy`
- C#: `SQL Server` + `Entity Framework Core`
- TypeScript: `PostgreSQL` + `TypeORM`
- BC AL: `BC Database` + `AL Tables`
- Go: `PostgreSQL` + `GORM`

______________________________________________________________________

### `{{DATA_ACCESS}}` / `{{ORM_FRAMEWORK}}`

**Purpose**: ORM or data access technology\
**Example**: `SQLAlchemy`, `Entity Framework Core`, `Hibernate`, `AL Tables`, `GORM`\
**Used In**:

- `.github/copilot-instructions.md` - Data access patterns
- `.github/agents/*.md` - Database expertise

______________________________________________________________________

### `{{ARCHITECTURE_PATTERN}}`

**Purpose**: Architecture pattern used\
**Example**: `3-Layer`, `Clean Architecture`, `MVC`, `MVVM`, `Microservices`, `Hexagonal`\
**Used In**:

- `.github/copilot-instructions.md` - Architecture guidelines
- `.github/agents/*.md` - Architectural expertise
- Documentation files

**Pattern Examples**:

- `3-Layer` - Presentation → Business Logic → Data (recommended for desktop apps)
- `Clean Architecture` - Domain-centric with dependency inversion
- `MVC` - Model-View-Controller (web apps)
- `MVVM` - Model-View-ViewModel (WPF, MAUI)
- `Microservices` - Distributed services architecture

______________________________________________________________________

### `{{FRAMEWORK}}`

**Purpose**: Main application framework\
**Example**: `Django`, `Flask`, `FastAPI`, `ASP.NET Core`, `Spring Boot`, `Express.js`\
**Used In**:

- `.github/copilot-instructions.md` - Framework-specific patterns

______________________________________________________________________

### `{{TEST_FRAMEWORK}}`

**Purpose**: Testing framework used\
**Example**: `pytest`, `xUnit`, `NUnit`, `Jest`, `AL Test Tool`, `Go testing package`\
**Used In**:

- `.github/copilot-instructions.md` - Testing guidelines
- `.github/agents/*.md` - Testing expertise
- Documentation files

**Framework Examples by Language**:

- Python: `pytest`, `unittest`
- C#: `xUnit`, `NUnit`, `MSTest`
- TypeScript: `Jest`, `Mocha`, `Vitest`
- BC AL: `AL Test Tool`
- Go: `testing` package, `testify`
- Java: `JUnit`, `TestNG`

______________________________________________________________________

### `{{AUTH_METHOD}}`

**Purpose**: Authentication method\
**Example**: `JWT`, `OAuth2`, `Azure AD`, `bcrypt`, `Session-based`\
**Used In**:

- `.github/copilot-instructions.md` - Security guidelines

______________________________________________________________________

### `{{DEPLOYMENT}}`

**Purpose**: Deployment method\
**Example**: `Docker`, `PyInstaller`, `Azure`, `AWS ECS`, `.app packaging`\
**Used In**:

- `.github/copilot-instructions.md` - Deployment procedures

______________________________________________________________________

## 🎯 Project Context Placeholders

Define your project's domain and goals.

### `{{TARGET_AUDIENCE}}`

**Purpose**: Who will use your application\
**Example**: `"small business owners"`, `"enterprise teams"`, `"retail cashiers"`\
**Used In**:

- `.github/copilot-instructions.md` - User persona definitions

______________________________________________________________________

### `{{DEPLOYMENT_MODEL}}`

**Purpose**: How the application is deployed\
**Example**: `"SaaS cloud"`, `"on-premises"`, `"hybrid"`, `"offline-first"`\
**Used In**:

- `.github/copilot-instructions.md` - Deployment context

______________________________________________________________________

### `{{PRIMARY_GOALS}}` / `{{PROJECT_PRIMARY_GOAL}}`

**Purpose**: Main objectives of the project\
**Example**: `"reliability, scalability, ease of use"`, `"fast checkout process"`\
**Used In**:

- `.github/copilot-instructions.md` - Project goals section

______________________________________________________________________

### `{{DEPLOYMENT_ENVIRONMENT}}`

**Purpose**: Where the app runs\
**Example**: `"Windows 10/11 desktop"`, `"Linux servers"`, `"Cloud containers"`\
**Used In**:

- `.github/copilot-instructions.md` - Environment specifications

______________________________________________________________________

### `{{USER_PERSONAS}}`

**Purpose**: Detailed user role descriptions\
**Example**: `"Store Manager: Manages inventory and staff"`, `"Cashier: Processes sales"`\
**Used In**:

- `.github/copilot-instructions.md` - User role definitions

______________________________________________________________________

## 🏗️ Feature Area Placeholders

Define major feature areas of your application.

### `{{FEATURE_AREA_1}}` through `{{FEATURE_AREA_4}}`

**Purpose**: Major feature area names\
**Example**: `"Sales Transactions"`, `"Inventory Management"`, `"User Administration"`, `"Reporting"`\
**Used In**:

- `.github/copilot-instructions.md` - Feature descriptions

______________________________________________________________________

### `{{FEATURE_DESCRIPTION_1}}` through `{{FEATURE_DESCRIPTION_4}}`

**Purpose**: Detailed descriptions of each feature area\
**Example**: `"Enable cashiers to process sales, accept payments, and print receipts"`\
**Used In**:

- `.github/copilot-instructions.md` - Feature details

______________________________________________________________________

## 🗂️ Structure Placeholders

Define project organization.

### `{{PROJECT_ROOT}}`

**Purpose**: Root directory name\
**Example**: `taskmaster`, `inventory_pro`, `order_manager`\
**Used In**:

- `.github/copilot-instructions.md` - File path examples

______________________________________________________________________

### `{{ENTITY_NAME}}`

**Purpose**: Generic entity name for examples\
**Example**: `Task`, `Product`, `Order`, `Customer`\
**Used In**:

- `.github/copilot-instructions.md` - Code examples

______________________________________________________________________

### `{{DEPENDENCY_FILE}}`

**Purpose**: Dependency manifest filename\
**Example**: `requirements.txt`, `package.json`, `go.mod`, `app.json`, `pom.xml`\
**Used In**:

- `.github/copilot-instructions.md` - Dependency management

**Examples by Language**:

- Python: `requirements.txt`, `pyproject.toml`
- TypeScript/Node.js: `package.json`
- Go: `go.mod`
- BC AL: `app.json`
- Java: `pom.xml`, `build.gradle`
- C#: `*.csproj`

______________________________________________________________________

### `{{LAYER_1}}`, `{{LAYER_2}}`, etc.

**Purpose**: Architecture layer names\
**Example**:

- Layer 1: `Presentation` / `UI` / `Web`
- Layer 2: `Business Logic` / `Services` / `Domain`
- Layer 3: `Data Access` / `Database` / `Persistence`

**Used In**:

- `.github/copilot-instructions.md` - Architecture documentation

______________________________________________________________________

## 📅 Metadata Placeholders

### `{{DATE}}`

**Purpose**: Current date for documentation\
**Example**: `January 23, 2026`\
**Used In**:

- `.github/copilot-instructions.md` - Documentation dates

______________________________________________________________________

### `{{PLACEHOLDERS}}`

**Purpose**: Meta-placeholder for listing all placeholders\
**Example**: Used in documentation to indicate where placeholder list appears\
**Used In**:

- `.github/copilot-instructions.md` - Meta-documentation

______________________________________________________________________

## 🔌 Package/Library Placeholders

### `{{PASSWORD_LIBRARY}}`

**Purpose**: Password hashing library\
**Example**: `bcrypt`, `argon2-cffi`, `BCrypt.Net`\
**Used In**:

- Documentation files

______________________________________________________________________

### `{{ENV_LIBRARY}}`

**Purpose**: Environment variable library\
**Example**: `python-dotenv`, `DotNetEnv`, `dotenv (npm)`\
**Used In**:

- Documentation files

______________________________________________________________________

### `{{PACKAGE_MANAGER}}`

**Purpose**: Package manager used\
**Example**: `pip`, `npm`, `yarn`, `go mod`, `nuget`, `maven`\
**Used In**:

- `.github/workflows/` - CI/CD scripts

**Examples by Language**:

- Python: `pip`, `poetry`, `pipenv`
- TypeScript/Node.js: `npm`, `yarn`, `pnpm`
- Go: `go mod`
- C#: `nuget`, `dotnet`
- Java: `maven`, `gradle`

______________________________________________________________________

## 📝 Agent-Specific Placeholders

### `{{YOUR_PROJECT}}`

**Purpose**: Project name for agent mentions\
**Example**: `TaskMaster`, `InventoryPro`\
**Used In**:

- Documentation examples showing agent usage
- README files

**Usage Example**:

```markdown
Use: @TaskMaster Developer to implement features
Use: @TaskMaster Reviewer to review code
```

______________________________________________________________________

### `{{project}}`

**Purpose**: Lowercase project name\
**Example**: `taskmaster`, `inventory_pro`\
**Used In**:

- Build scripts
- Configuration files
- File naming conventions

______________________________________________________________________

## 🔄 TODO Comments

In addition to `{{PLACEHOLDER}}` style markers, the template includes `<!-- TODO:` comments that indicate sections requiring customization.

### Locations of TODO Comments

**`.github/copilot-instructions.md`** - Main instruction file:

- `<!-- TODO: Customize the above description for your project's domain and technical stack -->`
- Multiple TODO markers throughout indicating customization points

**How to Find TODO Comments**:

```bash
# Search all files
grep -r "<!-- TODO:" .

# Search specific file
grep -n "<!-- TODO:" .github/copilot-instructions.md

# Count TODOs
grep -r "<!-- TODO:" . | wc -l
```

______________________________________________________________________

## 🚀 Automated Setup

### Using GitHub Workflow (Recommended)

The template includes an automated initialization workflow that replaces placeholders for you.

**Steps**:

1. Create issue: "Initialize Copilot Instructions"
1. Select template: "Initialize Copilot Instructions"
1. Fill in form with project details:
   - Project Name
   - Primary Language
   - Tech Stack
   - Database
   - Architecture Pattern
   - Localization needs
1. Workflow runs automatically
1. Review generated PR
1. Merge PR to complete setup

**Workflow File**: `.github/workflows/initialize-copilot-instructions.yml`

**Placeholders Replaced Automatically**: 35+

______________________________________________________________________

### Manual Replacement

If you prefer manual setup or need custom values:

#### Option 1: Find and Replace in Editor

1. Open project in IDE (VS Code, PyCharm, etc.)
1. Use global find/replace (Ctrl+Shift+H or Cmd+Shift+H)
1. Search: `{{PLACEHOLDER_NAME}}`
1. Replace with your value
1. Replace All

#### Option 2: Command Line (Unix/Linux/Mac)

```bash
# Single placeholder
sed -i 's/{{PROJECT_NAME}}/TaskMaster/g' **/*.md

# Multiple files
find . -type f -name "*.md" -exec sed -i 's/{{PROJECT_NAME}}/TaskMaster/g' {} +

# PowerShell (Windows)
Get-ChildItem -Recurse -Filter *.md | ForEach-Object {
    (Get-Content $_.FullName) -replace '{{PROJECT_NAME}}', 'TaskMaster' | 
    Set-Content $_.FullName
}
```

#### Option 3: Use setup.py Script

```bash
# Edit setup.py with your values
python setup.py
```

______________________________________________________________________

## ✅ Validation Checklist

After replacing placeholders, verify completion:

### Automated Check

```bash
# Find remaining placeholders (should return 0 or only intentional ones)
grep -r "{{" . --include="*.md" --include="*.py" --include="*.yml"

# Find remaining TODOs
grep -r "<!-- TODO:" . --include="*.md"

# Count remaining
grep -ro "{{" . --include="*.md" | wc -l
```

### Manual Verification

- [ ] No `{{PLACEHOLDER}}` text remains (except in this reference doc)
- [ ] No `<!-- TODO:` comments remain (or marked as intentional)
- [ ] All agent names updated in `.github/agents/`
- [ ] Project name correct in all files
- [ ] Language-specific examples match your stack
- [ ] Database examples match your database
- [ ] Test framework examples match your framework
- [ ] File paths match your structure
- [ ] Session log template uses your project name
- [ ] Build scripts reference correct project name
- [ ] Configuration files updated

______________________________________________________________________

## 📍 Key Files Requiring Placeholder Replacement

### Critical (Must Replace)

1. **`setup.py`** - Project metadata (3 placeholders)
1. **`.github/copilot-instructions.md`** - Main instructions (30+ placeholders)
1. **`.github/agents/*.md`** - Agent definitions (5-7 placeholders each)
1. **`SESSION_LOG.md`** - Session tracking (1 placeholder)
1. **`requirements.txt`** - Package comment (1 placeholder)

### Important (Should Replace)

6. **`README.md`** - Project overview (10+ placeholders)
1. **`TEMPLATE_README.md`** - Template docs (8+ placeholders)
1. **`.github/workflows/*.yml`** - CI/CD workflows (variable placeholders)
1. **`.github/ISSUE_TEMPLATE/*.yml`** - Issue templates (project name)

### Optional (Nice to Replace)

10. **Documentation files** in `docs/` - Examples and references
01. **Language-variant files** - If using multi-language template

______________________________________________________________________

## 🔍 Quick Search Commands

### Find All Placeholders

```bash
# All placeholder-style markers
grep -r "{{.*}}" . --include="*.md" --include="*.py" --include="*.yml"

# All TODO comments
grep -r "TODO:" . --include="*.md"

# Specific placeholder
grep -r "{{PROJECT_NAME}}" .
```

### Count Placeholders

```bash
# Total count
grep -ro "{{" . | wc -l

# Per file
grep -r "{{" . | cut -d: -f1 | sort | uniq -c
```

### Validate No Remaining Placeholders

```bash
# Should return empty or only this reference doc
grep -r "{{" . --include="*.md" | grep -v "PLACEHOLDER_REFERENCE.md"
```

______________________________________________________________________

## 📚 Related Documentation

- **[QUICK_START.md](../.github/QUICK_START.md)** - Fast setup guide
- **[HOW_TO_USE.md](../.github/HOW_TO_USE.md)** - Template usage guide
- **[.github/CUSTOMIZATION_CHECKLIST.md](../.github/CUSTOMIZATION_CHECKLIST.md)** - 7-phase customization guide
- **[.github/QUICK_START.md](../.github/QUICK_START.md)** - Multi-speed initialization options
- **[TEMPLATE_FEATURES.md](../.github/TEMPLATE_FEATURES.md)** - Complete feature list

______________________________________________________________________

## 🤝 Support

### Need Help?

- Check **QUICK_START.md** for setup help
- Review **CUSTOMIZATION_CHECKLIST.md** for detailed guide
- Use automated workflow for easiest setup
- Check examples in template files

### Found Missing Placeholder?

Create issue with `[TEMPLATE]` prefix to report undocumented placeholders.

______________________________________________________________________

**Version**: 2.1.0\
**Template**: project template\
**Last Updated**: January 23, 2026\
**Total Documented Placeholders**: 35+\
**Documentation Quality**: Comprehensive ✅
