# 🌍 Multi-Language Template Variants

## Overview

This directory contains template variations for different programming languages and frameworks. Each variant follows the same architectural principles and best practices, adapted for the target language/ecosystem.

## Why Multi-Language Templates?

### Learning & Development
- **Learn new languages** using familiar patterns
- **Compare implementations** across languages
- **Understand trade-offs** between different tech stacks
- **Rapid prototyping** in multiple languages

### Project Flexibility
- **Choose the right tool** for your requirements
- **Migrate between languages** with minimal friction
- **Team expertise** - use what your team knows best
- **Platform requirements** - match language to target platform

### Architecture Consistency
All variants maintain:
- 3-layer architecture (GUI → Services → Database)
- Comprehensive logging
- Localization support
- Build automation
- Testing framework
- GitHub Copilot agent integration
- Session log system

## Available Variants

### ✅ Python (Reference Implementation)
**Location:** `../` (parent directory — root-level files like `setup.py`, `requirements.txt`)
**Status:** Reference implementation (the template was originally extracted from a Python project)

> **Note:** The Python variant is not yet isolated into its own `language-variants/python/` folder. Root-level Python files (`setup.py`, `requirements.txt`) serve as the reference but are clearly marked as Python-specific. Non-Python projects can safely ignore or delete them.

**Tech Stack:**
- GUI: PyQt6
- Database: SQLAlchemy ORM
- Testing: pytest
- Build: PyInstaller

**Best For:**
- Desktop applications
- Data analysis tools
- Scientific computing
- Rapid development
- Cross-platform apps

**Documentation:** See parent `HOW_TO_USE.md`

---

### 🚧 C# / .NET (Coming Soon)
**Status:** Planned for v2.1.0

**Tech Stack:**
- GUI: WPF / WinForms / Avalonia
- Database: Entity Framework Core
- Testing: xUnit / NUnit
- Build: MSBuild / dotnet CLI

**Best For:**
- Enterprise Windows applications
- Microsoft ecosystem integration
- Performance-critical apps
- Azure cloud integration

**Target Features:**
- Same 3-layer architecture
- Async/await patterns
- LINQ for data queries
- Visual Studio integration
- NuGet package management

---

### 🚧 Java / Spring Boot (Coming Soon)
**Status:** Planned for v2.1.0

**Tech Stack:**
- GUI: JavaFX / Swing
- Database: Spring Data JPA
- Testing: JUnit 5
- Build: Maven / Gradle

**Best For:**
- Enterprise applications
- Cross-platform desktop apps
- Android applications
- Large-scale systems

**Target Features:**
- Spring Boot framework
- Dependency injection
- Spring Data repositories
- JPA entity management
- Maven/Gradle build automation

---

### 🚧 TypeScript / Electron (Coming Soon)
**Status:** Planned for v2.2.0

**Tech Stack:**
- GUI: Electron + React/Vue
- Database: TypeORM / Sequelize
- Testing: Jest
- Build: Webpack / Vite

**Best For:**
- Modern desktop apps
- Cross-platform consistency
- Web technology leverage
- Real-time applications

**Target Features:**
- Modern JavaScript/TypeScript
- Reactive UI frameworks
- Node.js backend
- npm package ecosystem
- Hot reload development

---

### 🚧 Go (Coming Soon)
**Status:** Planned for v2.2.0

**Tech Stack:**
- GUI: Fyne / Wails
- Database: GORM / sqlx
- Testing: go test
- Build: go build

**Best For:**
- High-performance applications
- System utilities
- Cloud-native apps
- Minimal dependencies

**Target Features:**
- Compiled binaries
- Goroutines for concurrency
- Simple deployment
- Fast execution
- Low resource usage

---

### 🚧 AL Language / Business Central (Coming Soon)
**Status:** Planned for v2.2.0

**Tech Stack:**
- GUI: Business Central Web Client
- Database: AL Tables (SQL Server backend)
- Testing: AL Test Framework
- Build: AL Compiler
- Extensions: Extensions v2.0

**Best For:**
- Business Central customizations
- ERP extensions
- Microsoft Dynamics ecosystem
- Cloud/SaaS business applications
- Multi-tenant applications

**Target Features:**
- Cloud-first architecture
- Built-in multi-tenancy
- AppSource distribution
- GDPR compliance (DataClassification)
- Automatic translation support (XLIFF)
- Interface-based extensibility (modern approach)
- Code analyzers (CodeCop, AppSourceCop, UICop)

---

### 🚧 Rust (Coming Soon)
**Status:** Planned for v3.0.0

**Tech Stack:**
- GUI: Tauri / Iced
- Database: Diesel / SeaORM
- Testing: Cargo test
- Build: Cargo

**Best For:**
- High-performance apps
- Memory-critical systems
- System programming
- Security-focused apps

**Target Features:**
- Memory safety
- Zero-cost abstractions
- Cargo ecosystem
- WebAssembly support
- Excellent performance

---

## Architecture Mapping

All templates follow the same conceptual architecture:

### Python Template
```
GUI (PyQt6)
   ↓
Services (Business Logic)
   ↓
Database (SQLAlchemy)
```

### C# Template
```
View (WPF/XAML)
   ↓
ViewModel/Services (Business Logic)
   ↓
Repository (Entity Framework)
```

### Java Template
```
View (JavaFX)
   ↓
Service Layer (@Service)
   ↓
Repository (Spring Data JPA)
```

### TypeScript Template
```
UI (React/Vue Components)
   ↓
Services (Business Logic)
   ↓
Repository (TypeORM)
```

### AL Language Template
```
Pages (BC Web Client UI)
   ↓
Codeunits (Business Logic)
   ↓
Tables (Database Layer)
```

## Consistent Features Across All Variants

### Core Functionality
- ✅ User authentication and authorization
- ✅ Database CRUD operations
- ✅ Form validation
- ✅ Error handling
- ✅ Logging system
- ✅ Configuration management

### Development Tools
- ✅ Testing framework
- ✅ Code linting/formatting
- ✅ Build automation
- ✅ Deployment scripts
- ✅ GitHub Copilot agents
- ✅ Session log system

### Documentation
- ✅ Architecture guide
- ✅ Quick start guide
- ✅ Development standards
- ✅ Testing guide
- ✅ Deployment guide

## How to Choose a Variant

### Consider These Factors:

**1. Team Expertise**
- Choose language your team knows best
- Consider learning curve for new team members
- Availability of senior developers

**2. Platform Requirements**
- Windows-only? → C# might be best
- Cross-platform? → Python, Java, Electron
- Mobile integration? → Java (Android), C# (Xamarin)
- Web integration? → TypeScript/Electron
- Business Central / ERP? → AL Language
- Cloud SaaS? → AL Language, TypeScript

**3. Performance Needs**
- CPU-intensive? → C#, Go, Rust
- Memory-critical? → Rust, Go
- Rapid development? → Python
- UI responsiveness? → All modern frameworks handle this well

**4. Ecosystem & Libraries**
- Need specific libraries? → Check availability
- Third-party integrations? → Check SDK support
- Database drivers? → All variants support major databases

**5. Deployment & Distribution**
- Single executable? → Go, Rust, Python (PyInstaller)
- Framework required? → .NET (self-contained or framework-dependent)
- App store distribution? → Electron (cross-platform)
- AppSource / SaaS? → AL Language
- Multi-tenant cloud? → AL Language

### Decision Matrix

| Criteria | Python | C# | Java | TypeScript | Go | Rust | AL |
|----------|--------|-----|------|------------|-----|------|-----|
| Learning Curve | Easy | Medium | Medium | Medium | Hard | Very Hard | Medium |
| Performance | Good | Excellent | Good | Good | Excellent | Excellent | Good |
| Cross-Platform | Excellent | Good | Excellent | Excellent | Excellent | Excellent | Cloud |
| Ecosystem | Rich | Rich | Rich | Rich | Growing | Growing | BC-Specific |
| GUI Options | Many | Excellent | Many | Modern | Limited | Limited | BC Web Client |
| Build Speed | Fast | Medium | Slow | Fast | Very Fast | Medium | Fast |
| Executable Size | Large | Medium | Large | Large | Small | Small | App Package |
| Multi-Tenancy | Custom | Custom | Custom | Custom | Custom | Custom | Built-in |
| ERP Integration | Via API | Via API | Via API | Via API | Via API | Via API | Native |

## Using a Language Variant

### Step 1: Choose Your Variant
```bash
# Example: Using the C# variant (when available)
cd language-variants/csharp
```

### Step 2: Follow Variant-Specific Setup
Each variant has its own:
- `README.md` - Overview and features
- `QUICK_START.md` - Setup instructions
- `HOW_TO_USE.md` - Usage guide
- `setup` script - Automated initialization

### Step 3: Customize for Your Project
Just like the Python template:
1. Replace placeholder names
2. Update configuration
3. Define your database models
4. Build your GUI screens
5. Implement business logic

### Step 4: Use Copilot Agents
GitHub Copilot agents are configured for each language:
- Developer agent understands language-specific patterns
- Reviewer agent knows language best practices
- Same workflow, different syntax

## Contributing Language Variants

Want to contribute a new language variant?

### Requirements:
1. **Same architecture** - 3-layer pattern
2. **Core features** - Logging, i18n, testing, build automation
3. **GitHub integration** - Copilot agents, Actions
4. **Documentation** - Complete setup and usage guides
5. **Example app** - Working demo application

### Process:
1. Create language-specific directory
2. Implement core architecture
3. Add Copilot agent configurations
4. Write documentation
5. Create example application
6. Submit pull request

### Template:
```
language-variants/
└── your-language/
    ├── README.md           # Overview
    ├── QUICK_START.md      # Setup guide
    ├── HOW_TO_USE.md       # Usage guide
    ├── setup.*             # Setup script
    ├── src/                # Source code
    ├── tests/              # Test suite
    ├── docs/       # Documentation
    ├── .github/            # Copilot agents & Actions
    └── example/            # Demo application
```

## Learning Path

### Beginner → Intermediate
1. Start with **Python** (easiest)
2. Learn architecture concepts
3. Build a complete project
4. Try **TypeScript** (similar concepts, different syntax)

### Intermediate → Advanced
1. Master Python or TypeScript
2. Learn **C#** (statically typed, compiled)
3. Compare design patterns
4. Try **Go** (different paradigm)

### Advanced → Expert
1. Master multiple languages
2. Learn **Rust** (systems programming)
3. Compare performance characteristics
4. Understand trade-offs deeply

## Roadmap

### Phase 1 (Q1 2026) - v2.1.0
- [ ] C# / .NET template
- [ ] Java / Spring Boot template
- [ ] Comparison guide

### Phase 2 (Q2 2026) - v2.2.0
- [ ] TypeScript / Electron template
- [ ] Go template
- [ ] AL Language / Business Central template
- [ ] Migration guides

### Phase 3 (Q3 2026) - v3.0.0
- [ ] Rust template
- [ ] Swift / SwiftUI template
- [ ] Kotlin / Compose template

## Resources

### Learning Resources
- **Python**: [Real Python](https://realpython.com)
- **C#**: [Microsoft Learn](https://learn.microsoft.com/dotnet)
- **Java**: [Oracle Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **TypeScript**: [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- **Go**: [Tour of Go](https://go.dev/tour/)
- **Rust**: [The Rust Book](https://doc.rust-lang.org/book/)
- **AL Language**: [Microsoft BC Docs](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/)
- **AL Guidelines**: [AL Guidelines](https://alguidelines.dev/)

### AL Language Specific Resources
- **AppSource Cop**: [AppSource Analyzer](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/analyzers/appsourcecop)
- **Community Analyzers**: [Stefan Maron's Tools](https://github.com/StefanMaron/)
- **AL Language Extension**: [VS Code Extension](https://marketplace.visualstudio.com/items?itemName=ms-dynamics-smb.al)

### Architecture Patterns
- Clean Architecture (Robert C. Martin)
- Domain-Driven Design (Eric Evans)
- Enterprise Integration Patterns (Gregor Hohpe)

### Best Practices
- SOLID Principles
- Design Patterns (Gang of Four)
- Test-Driven Development
- Continuous Integration/Deployment

---

## Questions?

- **New to programming?** Start with Python variant
- **Want performance?** Try C# or Go
- **Need cross-platform?** All variants work, Electron most consistent
- **Building for Windows?** C# is excellent choice
- **Developing for Business Central?** Use AL Language variant
- **Need multi-tenant SaaS?** AL Language has built-in support
- **Learning new language?** Use familiar architecture as guide

---

**Last Updated**: May 16, 2026  
**Version**: 2.1.0  
**Status**: Python reference implementation at root level; language-specific scaffolds planned

**Feedback**: Create an issue with "[TEMPLATE]" prefix to suggest new languages or improvements.
