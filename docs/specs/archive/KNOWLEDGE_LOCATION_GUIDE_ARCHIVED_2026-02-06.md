# Knowledge & Documentation Location Guide

**Quick Reference**: Where should I put this content?

---

## 🚀 Quick Decision Tree

```
Have content to add?
    │
    ├─ Universal principle (applies to ALL projects)?
    │   └─ YES → .github/domains/ (Testing, Security, Database, etc.)
    │
    ├─ Language-specific (Python, AL, C#, etc.)?
    │   └─ YES → .github/languages/ (How to implement in that language)
    │
    └─ Project-specific?
        │
        ├─ Discovered during development work?
        │   └─ YES → docs/new-knowledge/ (Patterns, solutions, workarounds)
        │
        └─ Intentional project context for Copilot?
            └─ YES → docs/copilot-learning/ (APIs, business rules, domain)
```

---

## 📚 The 4 Knowledge Locations

### 1. `docs/new-knowledge/` - Organic Discoveries

**Purpose**: Patterns, workarounds, solutions discovered **during development**

**What Goes Here**:
- ✅ "We found this AL compilation issue and solved it"
- ✅ "This interface pattern works great for our workflow"
- ✅ "Workaround for GitHub Actions heredoc timeout"
- ✅ "Performance optimization we discovered"

**What Doesn't**:
- ❌ Universal testing principles (that's .github/domains/)
- ❌ How to use pytest (that's .github/languages/PYTHON_GUIDE.md)
- ❌ Our project uses Stripe API (that's docs/copilot-learning/)

**Management**: Copilot integration command: `@workspace Integrate knowledge files from docs/new-knowledge/`

---

### 2. `docs/copilot-learning/` - Project Context

**Purpose**: Help GitHub Copilot understand **THIS project's** specific context

**What Goes Here**:
- ✅ "Our project uses Stripe API for payments (here's how)"
- ✅ "Our domain: retail inventory with these business rules"
- ✅ "Our architecture: 3-layer with these specific choices"
- ✅ "External systems we integrate with"

**What Doesn't**:
- ❌ Universal database design patterns (that's .github/domains/)
- ❌ Discoveries made during work (that's docs/new-knowledge/)
- ❌ Python syntax guide (that's .github/languages/)

**Organization**:
```
docs/copilot-learning/
├── technology/     # Framework usage, API references
├── domain/         # Business rules, terminology
├── architecture/   # System architecture
├── examples/       # Complex feature examples
└── references/     # External documentation links
```

---

### 3. `.github/domains/` - Universal Domain Guides

**Purpose**: Authoritative guides on **universal development domains** (applies to ALL projects)

**What Goes Here**:
- ✅ Testing philosophy and patterns (language-agnostic)
- ✅ Security best practices (RBAC, authentication)
- ✅ Database design principles (normalization, foreign keys)
- ✅ Localization patterns (why and what, not how)
- ✅ Error handling principles

**What Doesn't**:
- ❌ Python-specific pytest patterns (that's .github/languages/PYTHON_GUIDE.md)
- ❌ Project-specific discoveries (that's docs/new-knowledge/)
- ❌ This project's API usage (that's docs/copilot-learning/)

**Available Guides**:
- TESTING_GUIDE.md (~452 lines) - Universal testing principles
- SECURITY_GUIDE.md (~159 lines) - RBAC, authentication, authorization
- DATABASE_GUIDE.md (~303 lines) - Schema design, relationships
- LOCALIZATION_GUIDE.md (~297 lines) - i18n/l10n patterns
- ERROR_HANDLING_GUIDE.md (~237 lines) - Error patterns
- ARCHITECTURE_GUIDE.md (~167 lines) - Architecture patterns
- REUSABLE_PATTERNS_GUIDE.md (~787 lines) - Design patterns

---

### 4. `.github/languages/` - Language-Specific Implementations

**Purpose**: **HOW** to implement patterns in specific programming languages

**What Goes Here**:
- ✅ Python: How to use pytest, bcrypt, babel, SQLAlchemy
- ✅ AL Language: How to use Labels, ErrorInfo, Test Framework
- ✅ C#: How to use Entity Framework, xUnit, WPF patterns
- ✅ Java: How to use Spring Boot, Hibernate, JUnit

**What Doesn't**:
- ❌ Universal testing principles (that's .github/domains/TESTING_GUIDE.md)
- ❌ What is RBAC (that's .github/domains/SECURITY_GUIDE.md)
- ❌ Project-specific patterns (that's docs/new-knowledge/)

**Relationship with Domains**:
- Domain guide (WHAT/WHY): "Always use translation function for user text"
- Language guide (HOW): Python → "Use babel with tr()", AL → "Use Labels with Comment"

---

## 🎯 Examples: Where Does It Go?

### Example 1: AL Package Cache Structure Issue

**Scenario**: During development, discovered multi-app .alpackages structure in Business Central

**Question**: Where does this go?

**Answer**: `docs/new-knowledge/` (AL_PACKAGE_CACHE_STRUCTURE.md)

**Reasoning**:
- ✅ Discovered during work (organic)
- ✅ Solves specific problem (AL1022 errors)
- ✅ AL-specific but not in official AL guide yet
- ❌ Not universal (only applies to AL/BC projects)
- ❌ Not project context (it's a discovery, not our project setup)

---

### Example 2: Our Project Uses Stripe API

**Scenario**: Project integrates with Stripe for payment processing

**Question**: Where to document Stripe API usage?

**Answer**: `docs/copilot-learning/technology/stripe-integration.md`

**Reasoning**:
- ✅ Project-specific (OUR integration with Stripe)
- ✅ Helps Copilot understand project context
- ✅ Intentional documentation (not discovered, setup from start)
- ❌ Not a discovery (not "we found this pattern during work")
- ❌ Not universal (specific to this project's payment system)

---

### Example 3: Testing Philosophy - Test YOUR Code

**Scenario**: Universal principle: Don't test the framework, test YOUR code

**Question**: Where does this universal testing principle go?

**Answer**: `.github/domains/TESTING_GUIDE.md`

**Reasoning**:
- ✅ Universal (applies to ALL projects, ALL languages)
- ✅ Authoritative principle
- ✅ Comprehensive guide
- ❌ Not project-specific
- ❌ Not language-specific (applies to Python, AL, C#, etc.)

---

### Example 4: How to Use pytest in Python

**Scenario**: pytest patterns, fixtures, conftest.py, AAA pattern implementation

**Question**: Where to document pytest usage?

**Answer**: `.github/languages/PYTHON_GUIDE.md`

**Reasoning**:
- ✅ Language-specific (Python testing)
- ✅ Implementation of universal testing principles
- ✅ Syntax and framework-specific
- ❌ Not universal (Python-only)
- ❌ Not project-specific (applies to any Python project)

---

## 🔄 Promotion Workflow

### When to Promote Content

**From `docs/new-knowledge/` to `.github/domains/`:**

**Criteria**:
1. ✅ Pattern is **universal** (applies to multiple languages/projects)
2. ✅ Well-tested (used in real project, proven effective)
3. ✅ Comprehensive (detailed explanation, examples, trade-offs)
4. ✅ Not language-specific (if it is, goes to .github/languages/)

**Process**:
1. Review `docs/new-knowledge/` quarterly
2. Identify candidates for promotion
3. Refactor into comprehensive domain guide
4. Move to `.github/domains/`
5. Update cross-references

**Example**: Interface Composition Pattern (hypothetical promotion workflow)
- Would start as: `docs/new-knowledge/PATTERN_*.md` (project discovery)
- After validation: Promoted to `.github/domains/REUSABLE_PATTERNS_GUIDE.md` (universal pattern with multi-language examples)
- **Note**: This illustrates the promotion path. The Interface Composition Pattern already exists in the universal guide.

---

## 📊 Comparison Matrix

| Location | Universal? | Language-Specific? | Project-Specific? | Organic? | When Created |
|----------|-----------|-------------------|------------------|---------|--------------|
| `docs/new-knowledge/` | ❌ | Sometimes | ✅ | ✅ | During work |
| `docs/copilot-learning/` | ❌ | ❌ | ✅ | ❌ | Project setup |
| `.github/domains/` | ✅ | ❌ | ❌ | ❌ | Template |
| `.github/languages/` | ❌ | ✅ | ❌ | ❌ | Template |

---

## 🎓 Mental Model

Think of it as a **library classification system**:

- **`.github/domains/`** = Reference section (universal encyclopedias)
- **`.github/languages/`** = Language-specific textbooks (Python, AL, C#)
- **`docs/new-knowledge/`** = Lab notebooks (discoveries during experiments)
- **`docs/copilot-learning/`** = Project handbook (about THIS project)

---

## ✅ Checklist: Before Adding Content

Before creating a new documentation file, ask:

- [ ] Is this universal (applies to ALL projects)? → `.github/domains/`
- [ ] Is this language-specific (Python/AL/C# HOW-TO)? → `.github/languages/`
- [ ] Did I discover this during development work? → `docs/new-knowledge/`
- [ ] Is this context about THIS project? → `docs/copilot-learning/`

**Still unsure?** See full analysis: `docs/cleanup-reports/KNOWLEDGE_STRUCTURE_ANALYSIS_2026-02-06.md`

---

## 🔗 Related Documentation

- **Full Analysis**: [KNOWLEDGE_STRUCTURE_ANALYSIS_2026-02-06.md](cleanup-reports/KNOWLEDGE_STRUCTURE_ANALYSIS_2026-02-06.md)
- **Domain Guides**: [.github/domains/README.md](../.github/domains/README.md)
- **Language Guides**: [.github/languages/README.md](../.github/languages/README.md)
- **New Knowledge**: [docs/new-knowledge/README.md](new-knowledge/README.md)
- **Copilot Learning**: [docs/copilot-learning/README.md](copilot-learning/README.md)

---

**Last Updated**: 2026-02-06  
**Version**: 1.0  
**Status**: Active Reference Guide
