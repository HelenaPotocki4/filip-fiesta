# Customization Checklist for copilot-instructions.md

Use this checklist when customizing the copilot-instructions.md template for your project.

📋 **Complete Placeholder Reference**: See [docs/PLACEHOLDER_REFERENCE.md](docs/PLACEHOLDER_REFERENCE.md) for detailed descriptions of all 35+ placeholders.

## Phase 1: Global Replacements

Replace these placeholders throughout the entire file:

- [ ] `{{PROJECT_NAME}}` → Your project name (e.g., "TaskMaster", "InventoryPro")
- [ ] `{{TECH_STACK}}` → Your tech stack (e.g., "Python/Django/PostgreSQL", "C#/ASP.NET Core")
- [ ] `{{LANGUAGE}}` → Primary language (e.g., "Python 3.10+", "C# 12", "TypeScript 5.0")
- [ ] `{{GUI_FRAMEWORK}}` → GUI framework (e.g., "PyQt6", "WPF", "React", "N/A if backend-only")
- [ ] `{{DATABASE}}` → Database system (e.g., "PostgreSQL", "SQL Server", "MongoDB")
- [ ] `{{ARCHITECTURE_PATTERN}}` → Architecture (e.g., "Clean Architecture", "Layered", "Microservices")
- [ ] `{{FRAMEWORK}}` → Framework (e.g., "Django", "Spring Boot", "ASP.NET Core")
- [ ] `{{DATA_ACCESS}}` → ORM/data access (e.g., "SQLAlchemy", "Entity Framework", "Hibernate")
- [ ] `{{AUTH_METHOD}}` → Authentication (e.g., "JWT", "OAuth2", "Azure AD")
- [ ] `{{DEPLOYMENT}}` → Deployment method (e.g., "Docker", "PyInstaller", "AWS ECS")
- [ ] `{{TARGET_AUDIENCE}}` → User personas (e.g., "small business owners", "enterprise teams")
- [ ] `{{DEPLOYMENT_MODEL}}` → Deployment model (e.g., "SaaS cloud", "on-premises", "hybrid")
- [ ] `{{PRIMARY_GOALS}}` → Project goals (e.g., "reliability, scalability, ease of use")
- [ ] `{{DATE}}` → Current date (e.g., "January 15, 2026")

## Phase 2: Feature-Specific Customization

### Core Features

- [ ] `{{FEATURE_AREA_1}}` → First major feature area
- [ ] `{{FEATURE_DESCRIPTION_1}}` → Description of first feature
- [ ] `{{FEATURE_AREA_2}}` → Second major feature area
- [ ] `{{FEATURE_DESCRIPTION_2}}` → Description of second feature
- [ ] `{{FEATURE_AREA_3}}` → Third major feature area
- [ ] `{{FEATURE_DESCRIPTION_3}}` → Description of third feature
- [ ] `{{FEATURE_AREA_4}}` → Fourth major feature area
- [ ] `{{FEATURE_DESCRIPTION_4}}` → Description of fourth feature

### Technical Specifics

- [ ] `{{PROJECT_PRIMARY_GOAL}}` → Primary goal statement
- [ ] `{{USER_PERSONAS}}` → Detailed user personas
- [ ] `{{DEPLOYMENT_ENVIRONMENT}}` → Deployment environment details
- [ ] `{{ENTITY_NAME}}` → Generic entity names for database examples
- [ ] `{{LAYER_1}}`, `{{LAYER_2}}`, etc. → Architecture layer names
- [ ] `{{DEPENDENCY_FILE}}` → Dependency file name (requirements.txt, package.json, etc.)
- [ ] `{{PROJECT_ROOT}}` → Project root directory name

## Phase 3: Review TODO Comments

Search for `<!-- TODO:` and customize each section:

### Critical Sections

- [ ] Project Context section
- [ ] Technical Stack section
- [ ] Database Schema section
- [ ] Coding Standards section
- [ ] Localization section (if applicable)
- [ ] Error Handling section
- [ ] Logging section
- [ ] Testing section
- [ ] Security section
- [ ] Migration section
- [ ] Configuration section
- [ ] Deployment section
- [ ] Final Notes section

## Phase 4: Remove Irrelevant Content

Remove sections your project doesn't need:

### Optional Sections to Consider Removing

- [ ] GUI Framework sections (if backend-only)
- [ ] API sections (if not building an API)
- [ ] Localization/i18n sections (if single-language)
- [ ] Database Migration sections (if using managed database)
- [ ] Specific language examples you don't use
- [ ] AL Language examples (unless using Business Central)
- [ ] Multi-location/multi-tenant features

## Phase 5: Add Project-Specific Content

Add your own sections for:

- [ ] Team-specific conventions
- [ ] Project-specific architecture decisions
- [ ] Custom tools and scripts
- [ ] Domain-specific business rules
- [ ] Integration requirements
- [ ] Third-party services
- [ ] Performance requirements
- [ ] Compliance requirements (GDPR, HIPAA, SOC2, etc.)

## Phase 6: Validation

Final checks before committing:

- [ ] No remaining `{{PLACEHOLDER}}` text
- [ ] No remaining `<!-- TODO:` comments (or mark as intentional)
- [ ] All language-specific examples relevant to your stack
- [ ] Version management section matches your setup
- [ ] Logging patterns match your logging library
- [ ] Testing patterns match your testing framework
- [ ] Database examples match your database system
- [ ] File paths and structure match your project
- [ ] Links to docs/ subdirectories are correct
- [ ] SESSION_LOG.md template matches your format

## Phase 7: Test with Copilot

- [ ] Commit the customized instructions
- [ ] Test a few Copilot suggestions
- [ ] Verify Copilot follows your project's patterns
- [ ] Refine instructions based on results
- [ ] Update template version number and date

## Quick Search Commands

Use these to find and replace placeholders:

```bash
# Find all placeholders
grep -n "{{" copilot-instructions.md

# Find all TODO comments
grep -n "TODO:" copilot-instructions.md

# Count remaining placeholders
grep -o "{{" copilot-instructions.md | wc -l

# Replace placeholder (example for PROJECT_NAME)
sed -i 's/{{PROJECT_NAME}}/YourProjectName/g' copilot-instructions.md
```

## Customization Time Estimate

- **Quick customization** (basic placeholders): 15-30 minutes
- **Medium customization** (+ removing irrelevant sections): 1-2 hours
- **Full customization** (+ adding project-specific content): 3-4 hours

## Maintenance

- [ ] Review and update quarterly
- [ ] Update when architecture changes
- [ ] Update when adding new technologies
- [ ] Update when coding standards change
- [ ] Update based on team feedback

______________________________________________________________________

**After completing customization, delete this checklist file or move it to `docs/development/` for reference.**
