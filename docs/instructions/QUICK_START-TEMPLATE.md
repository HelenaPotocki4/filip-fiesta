# 🚀 Quick Start - Create New Project from Template

📋 **Placeholder Reference**: See [docs/PLACEHOLDER_REFERENCE.md](docs/PLACEHOLDER_REFERENCE.md) for complete list of all 35+ placeholders with descriptions and examples.

## Option 1: AI-Assisted Initialization ⭐ NEW — Fastest & Easiest

Let an AI assistant (GitHub Copilot, Claude, ChatGPT, etc.) do the work. No forms, no
manual edits — the AI reads the repository, auto-detects your project details, and populates
all configuration in one shot.

### Steps

1. **Create repository from template**

   - Click "Use this template" on GitHub

1. **Open your AI assistant** (e.g. GitHub Copilot Chat in VS Code)

1. **Paste this single command**:

   ```
   Read `docs/instructions/AI_INIT.md` and initialize this project.
   ```

1. **The AI automatically**:

   - Scans project metadata files (`package.json`, `pyproject.toml`, `app.json`, etc.)
   - Detects language, framework, database, architecture
   - Populates all `{{PLACEHOLDER}}` values in `.github/copilot-instructions.md`
   - Updates `.github/template-config.json`
   - Reports what it found and suggests next steps

1. **Review the changes** and start coding! 🎉

**📖 Full prompt details**: [`docs/instructions/AI_INIT.md`](AI_INIT.md)

______________________________________________________________________

## Option 2: Automated Workflow (GitHub Actions)

The **easiest and fastest** way to create a new project from this template!

### Steps:

1. **Create repository from template**

   - Click "Use this template" button on GitHub
   - Or fork/clone this repository

1. **Run initialization workflow**

   - Go to **Actions** tab in your new repository
   - Select **🚀 Initialize Repository** workflow
   - Click **Run workflow**

1. **Fill in project details**

   ```
   Project Name:        MyAwesomeProject
   Description:         A task management application
   Author:              John Doe
   Language:            Python (or C#, Java, TypeScript, etc.)
   Tech Stack:          PyQt6, SQLAlchemy, pytest
   Database:            SQLite (or PostgreSQL, MySQL, etc.)
   Architecture:        Layered Architecture
   GUI Framework:       PyQt6 (auto-filled based on language)
   Test Framework:      pytest (auto-filled based on language)
   Localization:        Yes/No
   ```

1. **Review the Pull Request**

   - Workflow creates a PR with all changes
   - Review what was replaced
   - Check the initialization summary

1. **Merge and start coding!**

   - Merge the PR when everything looks good
   - Your project is fully initialized
   - All placeholders replaced
   - Ready to develop! 🎉

### What Gets Automated:

- ✅ **All placeholder replacements** (~35+ placeholders)
- ✅ **Language-specific defaults** (GUI, test frameworks)
- ✅ **Copilot instructions** customized for your stack
- ✅ **Agent names** updated to your project name
- ✅ **SESSION_LOG.md** cleaned for your project
- ✅ **pending-updates** cleared of template specs
- ✅ **Backups created** of original files
- ✅ **Summary report** of all changes

### Benefits:

- 🚀 **Fast** - Complete in seconds, not hours
- ✅ **Accurate** - No missed placeholders
- 🔄 **Reviewable** - PR lets you check everything
- 🛡️ **Safe** - Creates backups automatically
- 📋 **Documented** - Detailed summary of changes

______________________________________________________________________

## Option 3: Interactive Script

Use the provided Python script for interactive initialization:

### Steps:

1. **Copy or clone the template**

   ```bash
   # Clone the template
   git clone https://github.com/fmoricchatgpt/New-Project-Template.git MyNewProject
   cd MyNewProject
   ```

1. **Run the initialization script**

   ```bash
   python .github/scripts/initialize_project.py
   ```

1. **Answer the prompts**
   The script will interactively ask for:

   - Project name
   - Description
   - Author information
   - Programming language
   - Tech stack
   - Database choice
   - And more...

1. **Review and confirm**

   - Script shows what will be replaced
   - Confirm to proceed
   - All files updated automatically

1. **Start coding!**

### Script Features:

- 🎯 **Interactive** - Guides you through all options
- 💾 **Config file support** - Save/reuse configurations
- 🔍 **Dry-run mode** - Preview changes without applying
- 📝 **Comprehensive** - Handles all placeholders

### Advanced Usage:

**Using a config file:**

```bash
# Create example config
python .github/scripts/initialize_project.py --create-config my-config.yml

# Edit my-config.yml with your values

# Run with config
python .github/scripts/initialize_project.py --config my-config.yml
```

**Dry-run (preview only):**

```bash
python .github/scripts/initialize_project.py --dry-run
```

______________________________________________________________________

## Option 4: Manual Setup

### 1. Copy Template

**Example for PowerShell**:

```powershell
# Navigate to your projects folder
cd C:\Projects

# Copy the template
xcopy /E /I "C:\Path\To\_PROJECT_TEMPLATE" "MyNewProject"
cd MyNewProject
```

**Example for Bash**:

```bash
# Navigate to your projects folder
cd ~/Projects

# Copy the template
cp -r /path/to/_PROJECT_TEMPLATE ./MyNewProject
cd MyNewProject
```

### 2. Replace Project Name

Use VS Code find-replace (Ctrl+Shift+H) to replace:

- Find: `{{PROJECT_NAME}}`
- Replace: `YourProjectName`
- Files to include: `**/*.*`

### 3. Run Setup Script

**Example for Python**:

```powershell
python setup.py
```

**Example for AL Language (Business Central)**:

```powershell
# Create app.json manually or use AL: Go!
# Configure app.json with ID, name, publisher, version
```

**Example for Node.js**:

```bash
npm init # or customize setup script
```

**Example for Go**:

```bash
go mod init myproject
```

This will create:

- ✅ Directory structure
- ✅ Initial files
- ✅ .gitignore
- ✅ Configuration templates

### 4. Create Environment

**Example for Python**:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Example for AL Language (Business Central)**:

```powershell
# Install VS Code AL extension
# Install Business Central Docker container (optional for local dev)
# Or configure launch.json to connect to BC server
```

**Example for Node.js**:

```bash
# Dependencies managed via npm/yarn
npm install
```

**Example for Go**:

```bash
# Go manages dependencies automatically
go mod tidy
```

### 5. Install Dependencies

**Example for Python**:

```powershell
pip install -r requirements.txt
```

**Example for AL Language (Business Central)**:

```powershell
# Dependencies managed in app.json
# AL extension downloads symbols automatically
# Press F5 or AL: Download Symbols
```

**Example for Node.js**:

```bash
npm install
# or
yarn install
```

**Example for Go**:

```bash
go mod download
```

### 6. Initialize Git

```powershell
git init
git add .
git commit -m "Initial commit from template"

# Create GitHub repo and push
git remote add origin https://github.com/yourusername/your-repo.git
git branch -M main
git push -u origin main
```

### 7. Customize for Your Project

#### Update Copilot Instructions

Edit `.github/copilot-instructions.md`:

- Project overview and goals
- Domain-specific requirements
- Business rules
- Database schema guidance

#### Update Agents

Edit `.github/agents/developer-agent.md`:

- Update domain expertise
- Add project-specific standards

Edit `.github/agents/reviewer-agent.md`:

- Update review criteria
- Add domain validations

#### Define Database Models

Edit `src/database/models.*`:

- Create your database models/entities
- Define relationships
- Add indexes

**Example for Python/SQLAlchemy** (`models.py`):

```python
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
```

**Example for AL Language (Business Central)** (`User.Table.al`):

```al
table 50100 "User"
{
    DataClassification = CustomerContent;
    Caption = 'User';
    
    fields
    {
        field(1; "No."; Code[20])
        {
            Caption = 'No.';
            DataClassification = CustomerContent;
        }
        field(2; Name; Text[100])
        {
            Caption = 'Name';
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

**Example for TypeScript/TypeORM** (`models.ts`):

```typescript
import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm';

@Entity()
export class User {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  name: string;
}
```

**Example for Go/GORM** (`models.go`):

```go
type User struct {
    ID   uint   `gorm:"primaryKey"`
    Name string `gorm:"size:100"`
}
```

#### Update Configuration

Edit `src/config.*`:

- Database connection
- Application settings
- Logging configuration

**Example for Python** (`config.py`):

```python
DATABASE_URL = "sqlite:///data/app.db"
LOG_LEVEL = "INFO"
```

**Example for AL Language (Business Central)** (`Setup.Table.al` or configuration codeunit):

```al
table 50101 "My App Setup"
{
    DataClassification = CustomerContent;
    Caption = 'My App Setup';
    
    fields
    {
        field(1; "Primary Key"; Code[10])
        {
            DataClassification = SystemMetadata;
        }
        field(10; "Log Level"; Option)
        {
            OptionMembers = Info,Warning,Error;
            DataClassification = SystemMetadata;
        }
    }
}
```

**Example for TypeScript** (`config.ts`):

```typescript
export const config = {
  database: "sqlite:///data/app.db",
  logLevel: "info"
};
```

**Example for Go** (`config.go`):

```go
type Config struct {
    DatabaseURL string
    LogLevel    string
}
```

### 8. Start Developing!

**Example for Python**:

```powershell
# Start with a specification
@{{YOUR_PROJECT}} Reviewer
Create specification for user authentication feature

# Implement it
@{{YOUR_PROJECT}} Developer
Implement the user authentication feature from the spec

# Test it
pytest tests/
```

**Example for AL Language (Business Central)**:

```powershell
# Start with a specification
@{{YOUR_PROJECT}} Reviewer
Create specification for user authentication feature

# Implement it (create Pages, Codeunits, Tables)
@{{YOUR_PROJECT}} Developer
Implement the user authentication feature from the spec

# Test it (AL Test Codeunits)
# In VS Code: AL: Run All Tests
```

**Example for Node.js**:

```bash
# Start with a specification
@{{YOUR_PROJECT}} Reviewer
Create specification for user authentication feature

# Implement it
@{{YOUR_PROJECT}} Developer
Implement the user authentication feature from the spec

# Test it
npm test
```

**Example for Go**:

```bash
# Start with a specification
@{{YOUR_PROJECT}} Reviewer
Create specification for user authentication feature

# Implement it
@{{YOUR_PROJECT}} Developer
Implement the user authentication feature from the spec

# Test it
go test ./...
```

______________________________________________________________________

## Automated Script Option (Coming Soon)

**Example for PowerShell**:

```powershell
.\create-project.ps1 -ProjectName "MyProject" -Language "python" -Author "Your Name"
```

**Example for Bash**:

```bash
./create-project.sh -p "MyProject" -l "typescript" -a "Your Name"
```

______________________________________________________________________

## 📋 Post-Setup Checklist

After creating your new project:

### Configuration

- [ ] Replaced {{PROJECT_NAME}} everywhere
- [ ] Replaced {{TECH_STACK}} placeholders
- [ ] Updated .github/copilot-instructions.md
- [ ] Customized .github/agents/ for your domain
- [ ] Defined database models
- [ ] Updated src/config.\* file
- [ ] Created environment config (.env or equivalent)

### GitHub

- [ ] Created GitHub repository
- [ ] Pushed code to GitHub
- [ ] Enabled GitHub Actions
- [ ] Verified Copilot agents visible

### Development

- [ ] Environment setup (venv/npm/go mod)
- [ ] Dependencies installed
- [ ] First feature spec created
- [ ] First tests written
- [ ] SESSION_LOG.md updated

### Documentation

- [ ] Updated README.md
- [ ] Added project-specific docs
- [ ] Documented setup steps
- [ ] Created architecture diagrams

______________________________________________________________________

## 🎯 What You Get

### Complete Framework

✅ {{PROGRAMMING_LANGUAGE}} with modern features\
✅ {{GUI_FRAMEWORK}} for professional UI\
✅ {{DATABASE_FRAMEWORK}} for database operations\
✅ Centralized logging\
✅ 3-layer architecture\
✅ {{TEST_FRAMEWORK}} testing framework

**Example for Python**: Python 3.10+, PyQt6, SQLAlchemy, pytest\
**Example for AL Language (Business Central)**: AL Extensions v2.0+, BC Web Client, AL Tables, AL Test Tool\
**Example for Node.js**: TypeScript, Electron, TypeORM, Jest\
**Example for Go**: Go 1.20+, Fyne, GORM, testing package

### GitHub Automation

✅ Custom Copilot agents\
✅ GitHub Actions workflows\
✅ Issue templates\
✅ Auto-implementation\
✅ Session tracking

### Documentation

✅ Architecture guide\
✅ Development standards\
✅ Testing guide\
✅ Deployment guides\
✅ Session log system

______________________________________________________________________

## 💡 Tips

### Using Copilot Agents

**For Planning:**

```
@{{YOUR_PROJECT}} Reviewer
Create specification for [feature]
```

**For Implementation:**

```
@{{YOUR_PROJECT}} Developer
Implement [feature] from docs/specs/pending/FEATURE_*.md
```

**For Review:**

```
@{{YOUR_PROJECT}} Reviewer
Review the implementation of [feature]
```

> **Note**: Replace `{{YOUR_PROJECT}}` with your actual project/agent name.

### Development Workflow

1. **Create spec** in `docs/specs/pending/`
1. **Add to INDEX.md** with priority
1. **Implement** in phases (DB → Services → GUI → Tests)
1. **Create test scenario** using `docs/test-scenarios/TEST_SCENARIO_TEMPLATE.md`
1. **User tests** the implementation
1. **Analyze logs** if issues found, fix and repeat
1. **Wait for user "OK"** confirmation
1. **Update documentation** only after confirmation
1. **Update SESSION_LOG.md** with results
1. **Archive spec** when complete

### Test-First Workflow ⚠️

**CRITICAL**: After implementation, follow this order:

1. ✅ **Create test scenario** (copy `docs/test-scenarios/TEST_SCENARIO_TEMPLATE.md`)
1. ⏸️ **User tests** - Wait for user to test
1. 🔍 **Analyze logs** - If issues, fix and repeat
1. ⏸️ **Wait for "OK"** - User must confirm
1. 📖 **Update docs** - Only after user approval

**DO NOT update documentation before user confirms!**

### Best Practices

- Follow 3-layer architecture strictly
- Use type hints everywhere
- Write tests as you code
- Log important operations
- Update SESSION_LOG.md regularly
- Keep specifications detailed
- **Create test scenarios for every change**
- **Analyze logs when issues occur**
- **Wait for user confirmation before documenting**

______________________________________________________________________

## 🆘 Troubleshooting

### Issue: Copilot agents not visible

**Solution**:

1. Ensure files pushed to GitHub default branch (main)
1. Wait a few minutes for GitHub to process
1. Check .github/agents/\*.md have YAML front matter

### Issue: GitHub Actions not running

**Solution**:

1. Go to repo Settings → Actions → Enable
1. Push to main branch to trigger workflows
1. Check workflow syntax in .github/workflows/

### Issue: Import errors

**Solution**:

1. Ensure virtual environment activated
1. Run `pip install -r requirements.txt`
1. Check PYTHONPATH includes project root

______________________________________________________________________

## 📞 Support

For template issues or improvements:

- Check `TEMPLATE_README.md`
- Review `.github/copilot-instructions.md`
- Read `docs/development/ARCHITECTURE.md`

______________________________________________________________________

**Happy Building! 🎉**
