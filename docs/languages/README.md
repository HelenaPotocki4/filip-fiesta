# Language-Specific Development Guides

This directory contains comprehensive, language-specific development guides for GitHub Copilot AI agents.

---

## Available Guides

### AL Language (Business Central)

**Primary Guide**: [AL_LANGUAGE_GUIDE.md](./AL_LANGUAGE_GUIDE.md)  
**Quick Reference**: [AL_LANGUAGE_QUICK_REF.md](./AL_LANGUAGE_QUICK_REF.md)  
**Language**: AL (Application Language)  
**Platform**: Microsoft Dynamics 365 Business Central  
**Line Count**: ~2,477 lines (full guide), ~1,497 lines (quick ref)  
**Topics Covered**:
- AL Language Overview & Syntax
- app.json Structure & Configuration
- AL Code Analyzers (CodeCop, AppSourceCop, UICop, PerTenantExtensionCop)
- Modern AL Development Patterns (BC 25-27)
- Context Codeunit Pattern (BC 27+)
- Interfaces vs Events (Modern vs Legacy)
- Error Handling (BC 27 ErrorInfo Pattern)
- Labels & Localization (Mandatory Pattern)
- AL Testing Best Practices
- AL Deployment & CI/CD
- AL Debugging
- AL Compiler Usage

**Related Documentation**:
- `docs/AL_LANGUAGE_LEARNINGS.md` - Detailed AL patterns and analyzers
- `docs/MICROSOFT_TEST_LIBRARIES_COMPLETE.md` - Complete test library reference
- `docs/TEST_FRAMEWORK_LEARNINGS.md` - Universal testing patterns

---

## Python
**File**: [PYTHON_GUIDE.md](./PYTHON_GUIDE.md)  
**Language**: Python 3.10+  
**Line Count**: ~512 lines  
**Topics Covered**:
- Python Ecosystem (Django, Flask, FastAPI, PyQt)
- PEP 8 Compliance & Type Hints (Required)
- Linters & Analyzers (pylint, flake8, mypy, black, bandit)
- Testing (pytest patterns)
- Database (SQLAlchemy ORM, Repository pattern)
- Localization (babel, gettext)
- Error Handling (Custom exceptions)
- Security (bcrypt, RBAC)
- Virtual Environments (venv, poetry)
- Deployment (Gunicorn, Uvicorn, Docker)

---

## C# / .NET
**File**: [CSHARP_GUIDE.md](./CSHARP_GUIDE.md)  
**Language**: C# 12 / .NET 8+  
**Line Count**: ~446 lines  
**Topics Covered**:
- .NET Ecosystem (ASP.NET Core, Blazor, WPF, MAUI)
- Microsoft C# Coding Conventions
- Nullable Reference Types (C# 8+)
- Code Analyzers (Roslyn, StyleCop, FxCop, SonarAnalyzer)
- Testing (xUnit, FluentAssertions, Moq)
- Database (Entity Framework Core, DbContext, Repository pattern)
- Localization (ResourceManager)
- Error Handling (Custom exceptions, Global exception handler)
- Security (ASP.NET Core Identity, JWT, RBAC attributes)
- Dependency Injection

---

## Java
**File**: [JAVA_GUIDE.md](./JAVA_GUIDE.md)  
**Language**: Java 17+  
**Line Count**: ~397 lines  
**Topics Covered**:
- Java Ecosystem (Spring Boot, Jakarta EE, Micronaut, JavaFX)
- Java Coding Conventions
- Code Analyzers (Checkstyle, PMD, SpotBugs, SonarQube)
- Testing (JUnit 5, Mockito, AssertJ)
- Database (JPA/Hibernate, Spring Data JPA, Repository pattern)
- Localization (ResourceBundle)
- Error Handling (Custom exceptions, Spring @RestControllerAdvice)
- Security (Spring Security, Method-level security)
- Build Tools (Maven, Gradle)

---

## TypeScript/JavaScript
**File**: [TYPESCRIPT_GUIDE.md](./TYPESCRIPT_GUIDE.md)  
**Language**: TypeScript 5.0+ / ES2023+  
**Line Count**: ~457 lines  
**Topics Covered**:
- TS/JS Ecosystem (React, Angular, Vue, Node.js, Express, NestJS)
- TypeScript Configuration (tsconfig.json)
- Code Analyzers (ESLint, Prettier, TypeScript Compiler, SonarJS)
- Testing (Jest, Vitest patterns)
- Database (Prisma, TypeORM, Repository pattern)
- Localization (i18next)
- Error Handling (Custom error classes, Express middleware)
- Security (JWT authentication, RBAC middleware)
- Package Management (npm, yarn, pnpm, bun)

---

---

## Guide Structure

Each language guide follows a consistent structure:

1. **Overview** - Language introduction, key resources, ecosystem
2. **Project Setup** - Configuration files, dependencies, build tools
3. **Code Quality** - Linters, analyzers, formatting tools
4. **Modern Patterns** - Current best practices vs legacy approaches
5. **Architecture** - Recommended patterns for the language
6. **Testing** - Language-specific testing frameworks and patterns
7. **Deployment** - Build, package, and deployment instructions
8. **Debugging** - Debugging tools and techniques
9. **Performance** - Optimization strategies
10. **Security** - Security best practices

---

## How to Use These Guides

### For GitHub Copilot Agents

When working on a project in a specific language:

1. **Check project configuration** in `.github/copilot-instructions.md` (YAML block at top)
2. **Identify PRIMARY_LANGUAGE** setting
3. **Reference the corresponding language guide** for language-specific patterns
4. **Apply universal patterns** from domain guides (`docs/domains/`)
5. **Cross-reference** with main copilot instructions for workflows

**Example**:
```
Project: AL Language (Business Central)
→ Read: docs/languages/AL_LANGUAGE_GUIDE.md
→ Focus: Context Codeunits, Interfaces, ErrorInfo Pattern
→ Cross-ref: docs/domains/TESTING_GUIDE.md for testing patterns
```

### Discovery Pattern

GitHub Copilot should be able to discover language guides automatically when:
- User mentions language-specific features (e.g., "ErrorInfo in BC 27")
- Code context indicates specific language (e.g., `.al` file extensions)
- Explicit references in main instructions point to language guides

---

## Navigation

**↑ Back to**: [Main Copilot Instructions](../../.github/copilot-instructions.md)  
**→ See also**: [Domain Guides](../domains/) (Testing, Security, Localization, etc.)  
**→ See also**: [Documentation](../../docs/) (Additional references and learnings)

---

**Last Updated**: February 3, 2026  
**Maintained by**: GitHub Copilot Optimization Initiative
