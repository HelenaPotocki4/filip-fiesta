# {{PROJECT_NAME}} - Application Template

[![Version](https://img.shields.io/badge/Version-2.0.0-blue.svg)](https://github.com/yourproject)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Professional application template with {{GUI_FRAMEWORK}}, {{DATABASE_FRAMEWORK}}, GitHub automation, and Copilot custom agents.

> **Multi-Language Support**: This template provides examples for Python, TypeScript/Node.js, and Go. Choose your preferred stack or adapt to others.

## ⚡ Quick Start

**Example for Python**:
```powershell
# 1. Copy template to new project
cp -r _PROJECT_TEMPLATE/ ../MyNewProject/
cd ../MyNewProject/

# 2. Find-replace {{PROJECT_NAME}} with your project name

# 3. Run setup
python setup.py

# 4. Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 5. Install dependencies
pip install -r requirements.txt

# 6. Start coding!
```

**Example for Node.js**:
```bash
# 1-2. Same as above

# 3. Initialize project
npm init

# 4-5. Install dependencies
npm install

# 6. Start coding!
```

**Example for Go**:
```bash
# 1-2. Same as above

# 3. Initialize module
go mod init myproject

# 4-5. Install dependencies
go mod download

# 6. Start coding!
```

## 🎯 What's Included

### Complete Framework
- **{{PROGRAMMING_LANGUAGE}}** with modern features
- **{{GUI_FRAMEWORK}}** professional UI framework
- **{{DATABASE_FRAMEWORK}}** for database operations
- **Centralized logging** with rotation
- **3-layer architecture** (Presentation → Business Logic → Data)
- **{{TEST_FRAMEWORK}}** testing framework

**Example tech stacks**:
- Python: Python 3.10+, PyQt6, SQLAlchemy, pytest
- AL Language (Business Central): AL Extensions v2.0+, BC Web Client, AL Tables, AL Test Tool
- Node.js: TypeScript, Electron/React, TypeORM, Jest
- Go: Go 1.20+, Fyne, GORM, testing package

### GitHub Automation 
- **Custom Copilot Agents** (Developer & Reviewer)
- **GitHub Actions** (CI/CD, quality checks)
- **Issue Templates** (features, bugs, specs)
- **Auto-implementation workflow**
- **Session log system** for AI continuity

### Documentation
- Architecture guide
- Development standards
- Feature specification system
- Session tracking
- Deployment guides

## 📁 Project Structure

```
{{PROJECT_NAME}}/
├── .github/
│   ├── agents/              # 🤖 Copilot custom agents
│   ├── workflows/           # ⚙️  GitHub Actions
│   ├── ISSUE_TEMPLATE/      # 📋 Issue templates
│   └── copilot-instructions.md
├── src/
│   ├── database/            # 🗄️  Database models/entities
│   ├── services/            # ⚙️  Business logic
│   ├── gui/ (or web/)       # 🖼️  User interface
│   └── utils/               # 🔧 Utilities
├── tests/                   # 🧪 Test suite
├── docs/            # 📚 Documentation
└── SESSION_LOG.md           # 📝 AI session tracking

**File extensions adapt to your language**:
- Python: .py
- AL Language (Business Central): .al
- TypeScript/JavaScript: .ts, .js
- Go: .go
```

## 🚀 Features

### 1. Custom Copilot Agents

Two specialized agents for faster development:

**Developer Agent** - Implementation specialist
```
@{{YOUR_PROJECT}} Developer
Implement the user authentication feature
```

**Reviewer Agent** - Code review and specs
```
@{{YOUR_PROJECT}} Reviewer
Review the authentication implementation
```

> **Customize**: Update agent names in `.github/agents/` to match your project.

### 2. Centralized Logging

Professional logging system with:
- Color-coded console output
- File rotation (10MB max)
- Daily logs (30 days retention)
- Error-only logs
- Performance monitoring

### 3. GitHub Automation

**Workflows**:
- Auto-implementation - Feature tracking
- Code quality - Linting, tests, coverage
- Session reminder - Update session logs

**Issue Templates**:
- Feature implementation
- Bug reports
- Specification creation
- Code reviews

### 4. Session Management

Track development across AI sessions with `SESSION_LOG.md`:
- Session history
- Changes made
- Pending work
- Known issues
- Project state

## 🔧 Customization Guide

### Complete Placeholder Reference
📋 **See [docs/PLACEHOLDER_REFERENCE.md](docs/PLACEHOLDER_REFERENCE.md)** for complete list and descriptions of all 35+ placeholders.

### Step 1: Project Name
Replace `{{PROJECT_NAME}}` in:
- [ ] `setup.py`
- [ ] `src/config.py`
- [ ] `.github/copilot-instructions.md`
- [ ] `.github/agents/*.md`
- [ ] `README.md`

### Step 2: Domain Context
Update `.github/copilot-instructions.md` with:
- Your project's purpose
- Domain-specific requirements
- Business rules
- User roles and permissions

### Step 3: Database Models
Define your data models in `src/database/models.*`

**Example for Python/SQLAlchemy**:
```python
from sqlalchemy import Column, Integer, String
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
```

**Example for AL Language (Business Central)**:
```al
table 50100 "User"
{
    fields
    {
        field(1; "No."; Code[20]) { }
        field(2; Name; Text[100]) { }
    }
    
    keys
    {
        key(PK; "No.") { Clustered = true; }
    }
}
```

**Example for TypeScript/TypeORM**:
```typescript
@Entity()
export class User {
  @PrimaryGeneratedColumn()
  id: number;
}
```

**Example for Go/GORM**:
```go
type User struct {
    ID uint `gorm:"primaryKey"`
}
```

### Step 4: Customize Agents
Update `.github/agents/` for your domain expertise

## 📖 Documentation

- **Quick Start**: This file
- **Architecture**: `docs/development/ARCHITECTURE.md`
- **Logging**: `docs/development/LOGGING.md`
- **Testing**: `docs/development/TESTING.md`
- **Deployment**: `docs/deployment/`

## 🧪 Testing

**Example for Python (pytest)**:
```powershell
# Run all tests
pytest tests/

# With coverage
pytest --cov=src tests/

# Specific test
pytest tests/test_services/test_example.py -v
```

**Example for AL Language (AL Test Tool)**:
```al
codeunit 50100 "My Test"
{
    Subtype = Test;
    
    [Test]
    procedure TestExample()
    begin
        // Test code
    end;
}

// Run: AL: Run All Tests
```

**Example for Node.js (Jest)**:
```bash
npm test
npm test -- --coverage
npm test -- test_services/test_example.spec.ts
```

**Example for Go**:
```bash
go test ./...
go test -cover ./...
go test ./services/...
```

## 📦 Building

**Example for Python (PyInstaller)**:
```powershell
# Build executable
pyinstaller {{project}}.spec

# Output: dist/{{PROJECT_NAME}}/
```

**Example for AL Language (Business Central)**:
```powershell
# Package extension
# In VS Code: AL: Package
# Or: alc.exe /project:. /out:.output

# Output: .output/{{PROJECT_NAME}}_1.0.0.0.app
```

**Example for Node.js (electron-builder)**:
```bash
npm run build:electron
# Output: dist/
```

**Example for Go**:
```bash
go build -o dist/{{PROJECT_NAME}} cmd/main.go
# Cross-compile for Windows
GOOS=windows go build -o dist/{{PROJECT_NAME}}.exe
```

## 💡 Development Tips

### Using Copilot Agents

1. **For Implementation**:
   ```
   @{{YOUR_PROJECT}} Developer
   Implement [feature] from docs/specs/pending/FEATURE_*.md
   ```

2. **For Specifications**:
   ```
   @{{YOUR_PROJECT}} Reviewer
   Create specification for [feature]
   ```

3. **For Reviews**:
   ```
   @{{YOUR_PROJECT}} Reviewer
   Review the implementation in [file]
   ```

> **Note**: Customize agent names to match your project in `.github/agents/`.

### Best Practices

✅ Follow 3-layer architecture  
✅ Use type hints everywhere  
✅ Write tests as you code  
✅ Log important operations  
✅ Update SESSION_LOG.md regularly  
✅ Keep specs detailed  

## 🏗️ Architecture

### 3-Layer Pattern

```
Presentation Layer (UI - Desktop/Web)
    ↓ Calls
Business Logic Layer (Services)
    ↓ Calls
Data Layer (Database ORM/Query Builder)
```

### Code Quality Standards

- **Type safety** (type hints/annotations/interfaces)
- **Comprehensive documentation**
- **{{CODING_STANDARDS}}** compliance
- **Centralized logging**
- **Input validation**
- **Error handling**
- **80%+ test coverage**

**Example standards**:
- Python: PEP 8, type hints, Google-style docstrings
- AL Language (Business Central): Microsoft AL Guidelines, XML documentation, CamelCase
- TypeScript: ESLint, strict mode, TSDoc
- Go: gofmt, godoc comments, go vet

## 🔒 Security

- Password hashing (bcrypt)
- Input validation
- SQL injection prevention (ORM only)
- Audit logging
- No sensitive data in logs

## 📊 Monitoring

Logging levels:
- **DEBUG**: Detailed diagnostic info
- **INFO**: Important operations
- **WARNING**: Unexpected but handled
- **ERROR**: Operation failed
- **CRITICAL**: System-wide failure

## 🤝 Contributing

1. Create feature spec in `docs/specs/pending/`
2. Add to `INDEX.md` with priority
3. Implement following 3-layer architecture
4. Write tests (80%+ coverage)
5. Update `SESSION_LOG.md`
6. Submit for review

## 📝 License

[Your License Here]

## 🙏 Credits

Based on production application architecture with:
- {{PROGRAMMING_LANGUAGE}} and modern development practices
- {{GUI_FRAMEWORK}} for user interfaces
- {{DATABASE_FRAMEWORK}} for data management
- GitHub Copilot Custom Agents

**Multi-language variants**: See `.github/language-variants/` directory for AL Language (Business Central), TypeScript, Go, and other examples.

---

**Ready to build something amazing? Start coding! 🚀**
