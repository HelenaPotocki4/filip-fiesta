# Domain-Specific Development Guides

This directory contains comprehensive domain-specific guides for GitHub Copilot AI agents, organized by development expertise area.

---

## Available Domain Guides

### Testing & Quality Assurance
**File**: [TESTING_GUIDE.md](./TESTING_GUIDE.md)  
**Domain**: Testing Patterns & Best Practices  
**Line Count**: ~452 lines (updated Feb 4, 2026)  
**Topics Covered**:
- **Testing Philosophy**: Test YOUR code, not the framework (CRITICAL RULE)
- Testing pyramid (70% Unit, 20% Integration, 10% E2E)
- Test coverage goals by layer (with specific targets)
- AAA pattern (Arrange, Act, Assert) with examples
- Critical test scenarios (Happy path, errors, edge cases, concurrency, rollback)
- Test data management (factories, builders, fixtures)
- Test isolation patterns (independent tests)
- Mocking & test doubles (when/when not to mock)
- Test naming conventions
- Common testing anti-patterns (what to avoid)
- Integration and performance testing patterns
- Test maintenance best practices
- Language-agnostic testing principles

**Key Improvements (Feb 4, 2026)**:
- Added "Test YOUR Code, Not the Framework" philosophy section
- Expanded critical test scenarios with code examples
- Added comprehensive anti-patterns section
- Enhanced test data management patterns
- Improved mocking guidance with examples
- Added performance testing considerations
- More actionable examples throughout

**Related Documentation**:
- `docs/languages/AL_LANGUAGE_GUIDE.md` - AL-specific testing

---

### Localization & Internationalization
**File**: [LOCALIZATION_GUIDE.md](./LOCALIZATION_GUIDE.md)  
**Domain**: Multi-language Support (i18n/l10n)  
**Line Count**: ~297 lines  
**Topics Covered**:
- Why localization matters
- Generic localization principles
- Translation function naming (`tr()`, `t()`, `__()`, etc.)
- Translation file structures
- Where to use translation functions
- Regional formatting (numbers, dates, currencies)
- Code review checklist for localization
- Language-specific implementation examples

**Critical Rule**: ALL user-facing strings MUST use localization/translation function.

---

### Error Handling & Exception Management
**File**: [ERROR_HANDLING_GUIDE.md](./ERROR_HANDLING_GUIDE.md)  
**Domain**: Error Handling Patterns  
**Line Count**: ~237 lines  
**Topics Covered**:
- AL Language ErrorInfo pattern (BC 27+)
- ErrorInfo properties and usage
- Localization requirements for errors
- Adding actions to errors
- Error helper patterns
- Generic error handling principles
- Custom exception hierarchies
- Language-specific error patterns

**Related Documentation**:
- `docs/development/ERROR_HANDLING_GUIDE.md` - Complete BC 27 ErrorInfo guide

---

### Database Design & Patterns
**File**: [DATABASE_GUIDE.md](./DATABASE_GUIDE.md)  
**Domain**: Database Design, Schema, ORM  
**Line Count**: ~846 lines  
**Topics Covered**:
- Database schema principles
- Normalization vs denormalization
- Entity relationships
- Database model definitions
- Deletion validation patterns
- Referential integrity
- Indexing strategies
- Soft deletes
- Transaction management
- Migration strategies

---

### Reusable Design Patterns
**File**: [REUSABLE_PATTERNS_GUIDE.md](./REUSABLE_PATTERNS_GUIDE.md)  
**Domain**: Universal Design Patterns  
**Line Count**: ~787 lines  
**Topics Covered**:
- Interface Composition Pattern (multi-phase workflow customization)
- Pattern extraction process (how to identify reusable patterns)
- When to use vs not use patterns
- Multi-language examples (Java, C#, TypeScript, Python, Go, Kotlin, Swift, Rust, AL)
- Pattern selection flowchart
- Real-world production examples

**Pattern Quality Criteria**: Universal, proven, reusable, well-documented, practical

**Extracted From**: BE-terna Retail BC 27 modernization (proven in production)

---

### Documentation Location & Management
**File**: [DOCUMENTATION_LOCATION_GUIDE.md](./DOCUMENTATION_LOCATION_GUIDE.md)  
**Domain**: Documentation Management & Best Practices  
**Line Count**: ~301 lines  
**Topics Covered**:
- **CRITICAL**: Session cache vs permanent documentation
- Documentation location decision tree
- Correct locations for all document types
- Common mistakes and fixes
- Prevention workflow checklists
- Real-world examples

**Critical Rule**: ALL analysis/technical documents MUST go in `docs/` (version-controlled), NEVER in session cache (`.copilot/session-state/.../files/`).

**Why This Matters**: Session cache is temporary and private; permanent knowledge must be accessible across sessions and version-controlled.

---

### Software Architecture
**File**: [ARCHITECTURE_GUIDE.md](./ARCHITECTURE_GUIDE.md)  
**Domain**: Architecture Patterns & Design  
**Line Count**: ~167 lines  
**Topics Covered**:
- Architecture patterns (Layered, Clean, Microservices, MVC/MVVM, Hexagonal)
- Design patterns (Repository, Service, Factory, Observer, Strategy, Command, Singleton)
- Multi-layer architecture
- Separation of concerns
- Dependency injection
- SOLID principles
- Language-specific architecture examples

---

### Security Best Practices
**File**: [SECURITY_GUIDE.md](./SECURITY_GUIDE.md)  
**Domain**: Application Security  
**Line Count**: ~534 lines  
**Topics Covered**:
- RBAC (Role-Based Access Control) enforcement
- Permission checks (MANDATORY for sensitive operations)
- Authentication patterns
- Password hashing
- Authorization checks
- Input validation
- SQL injection prevention
- Secure error handling
- Audit logging
- Language-specific security patterns

**Critical Rule**: ALL sensitive methods MUST have permission checks at the start.

### GitHub Actions Workflow Permissions
**File**: [GITHUB_ACTIONS_GUIDE.md](./GITHUB_ACTIONS_GUIDE.md)  
**Domain**: GitHub Actions CI/CD  
**Line Count**: ~272 lines  
**Topics Covered**:
- `workflows: write` permission — when required and why
- Complete permissions reference table
- Best practices and pre-commit checklist
- Example: fully-configured initialization workflow
- Workflow Agent guidance for CI/CD help

---

### Git Workflows & Operations
**File**: [GIT_WORKFLOWS_GUIDE.md](./GIT_WORKFLOWS_GUIDE.md)  
**Domain**: Git & GitHub Workflow Patterns  
**Line Count**: ~511 lines  
**Topics Covered**:
- Force-push pattern for automated workflows (`--force-with-lease`)
- Handling existing PRs in automation (update vs create)
- Common git pitfalls and solutions
- Testing git operations in workflows

---

### Modern Development Patterns
**File**: [MODERN_PATTERNS_GUIDE.md](./MODERN_PATTERNS_GUIDE.md)  
**Domain**: Cross-Language Development Patterns  
**Line Count**: ~655 lines  
**Topics Covered**:
- Type safety & extensibility (interfaces/protocols vs runtime dispatching)
- Code quality analyzers (language-specific tools and configurations)
- Text management & localization (universal localization principles)
- Enums for constants (required — no magic strings)

---

### Logging Patterns
**File**: [LOGGING_GUIDE.md](./LOGGING_GUIDE.md)  
**Domain**: Logging & Observability  
**Line Count**: ~52 lines  
**Topics Covered**:
- Generic logging principles (structured logging, PII avoidance, correlation IDs)
- Log levels guide (DEBUG → CRITICAL with usage context)
- Performance and security logging
- Related resources

---

Each domain guide follows a consistent structure:

1. **Overview** - Domain introduction, purpose, key topics
2. **Principles** - Universal principles that apply across languages
3. **Patterns** - Common patterns and anti-patterns
4. **Examples** - Language-specific implementation examples
5. **Checklists** - Validation checklists for code review
6. **Cross-References** - Links to related guides and documentation

---

## How to Use These Guides

### For GitHub Copilot Agents

When working on a specific domain:

1. **Identify the domain** of your current task (testing, security, localization, etc.)
2. **Reference the corresponding domain guide** for best practices
3. **Cross-reference** with language guide for language-specific patterns
4. **Apply universal principles** from domain guide
5. **Validate** using checklists provided in guide

**Example Workflow**:
```
Task: Implement user authentication
→ Read: docs/domains/SECURITY_GUIDE.md (RBAC, password hashing)
→ Read: docs/languages/PYTHON_GUIDE.md (bcrypt usage in Python)
→ Apply: Permission checks + secure password storage
→ Test: Security validation checklist
```

### Discovery Pattern

GitHub Copilot should discover domain guides automatically when:
- User mentions domain-specific concerns (e.g., "add localization", "write tests")
- Code context indicates domain work (e.g., test files, authentication logic)
- Explicit references in main instructions point to domain guides

---

## Relationship with Language Guides

**Domain Guides** (this directory) provide **universal patterns** that apply across all programming languages.

**Language Guides** (`docs/languages/`) provide **language-specific implementations** of those patterns.

**Example**:
- **Domain Guide** (LOCALIZATION_GUIDE.md): "Always use translation function for user-facing text"
- **Language Guide** (PYTHON_GUIDE.md): "Use `babel` with `tr()` function in Python"
- **Language Guide** (AL_LANGUAGE_GUIDE.md): "Use Labels with Comment parameter in AL (MANDATORY)"

**Complementary, Not Duplicate**:
- Domain guides: **What** to do and **why**
- Language guides: **How** to do it in specific language

---

## Navigation

**↑ Back to**: [Main Copilot Instructions](../../.github/copilot-instructions.md)  
**→ See also**: [Language Guides](../languages/) (AL, Python, C#, Java, TypeScript)  
**→ See also**: [Documentation](../../docs/) (Additional references and learnings)

---

## Coming Soon

**Future Domain Guides** (potential Phase 4+ additions):
- **CODE_QUALITY_GUIDE.md** - Linters, analyzers, code review
- **PERFORMANCE_GUIDE.md** - Optimization strategies

---

**Last Updated**: 2026-05-16  
**Maintained by**: GitHub Copilot Optimization Initiative
