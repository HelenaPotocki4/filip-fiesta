# Quick Start: Using the Copilot Instructions Template

📋 **Complete Placeholder Reference**: See [docs/PLACEHOLDER_REFERENCE.md](docs/PLACEHOLDER_REFERENCE.md) for detailed descriptions of all 35+ placeholders.

> **Routing note**: Use `docs/instructions/AI_INIT.md` for first-time initialization and `docs/instructions/AI_UPDATE.md` for ongoing template maintenance. Use this Quick Start as the fallback/manual path when AI execution is unavailable or when you explicitly want manual control.

## ⚡ Fastest Way: AI Auto-Initialization (30 Seconds) 🤖 RECOMMENDED

The easiest way — just ask Copilot to do everything for you:

1. Open **GitHub Copilot Chat** in VS Code (or on GitHub)
1. Type exactly:
   ```
   Read `docs/instructions/AI_INIT.md` and initialize this project.
   ```
1. Copilot will analyze your repo, detect your tech stack, fill all placeholders,
   and clean up template artifacts automatically

**See**: `docs/instructions/AI_INIT.md` for what this does step-by-step

For later template maintenance, run:

```
Read `docs/instructions/AI_UPDATE.md` and update this project.
```

______________________________________________________________________

## Alternative: Plan B Workflow (1 Minute)

Use the GitHub Actions workflow for a guided form-based initialization:

1. Go to **Actions** tab → **"🔧 Initialize Copilot Instructions (Plan B - Minimal)"**
1. Click **"Run workflow"**
1. Fill in:
   - Project Name
   - Primary Language
   - Tech Stack
   - Database
   - Architecture
1. Click **"Run workflow"** button
1. Wait 30-60 seconds - Done! ✅

**What this does:**

- Updates CONFIGURATION section in `.github/copilot-instructions.md`
- Commits directly to the repository's default branch (no PR permission issues)
- Sets language-specific defaults automatically
- Works for Python, C#, Java, TypeScript, BC AL, Go, Rust

**See**: `docs/test-scenarios/USER_MANUAL_PLAN_B_INITIALIZATION.md` for complete guide

______________________________________________________________________

## Alternative: Manual Replacement

If you prefer to manually customize everything:

## What You Have

A **comprehensive, generic copilot-instructions.md template** (~1,940 lines) that can be customized for any software project.

**Key Stats:**

- **~1,940 lines** of production-tested guidelines
- **35 placeholders** to customize
- **Multi-language examples** (Python, C#, Java, TypeScript, AL Language)
- **15+ major sections** covering all aspects of development
- **50 knowledge base articles** covering patterns, best practices, and AL-specific learnings
- **7 Copilot agents** (Developer, Reviewer, Spec Writer, Localization, Manual Writer, Workflow, Researcher)

## 5-Minute Quick Start

### Step 1: Copy the Template

```bash
# From your project root
cp _PROJECT_TEMPLATE/.github/copilot-instructions.md .github/copilot-instructions.md
```

### Step 2: Update CONFIGURATION Section

Edit `.github/copilot-instructions.md` and update the YAML configuration block at the top:

```yaml
PROJECT_NAME: "TaskMaster"
TECH_STACK: "Python/Django/PostgreSQL"
PRIMARY_LANGUAGE: "Python 3.10+"
DATABASE: "PostgreSQL"
ARCHITECTURE_PATTERN: "Layered Architecture"
# ... etc
```

### Step 3: Test It

Commit and test with GitHub Copilot - you're ready to go!

______________________________________________________________________

## 30-Minute Setup (Full Manual Replacement)

### Phase 1: Global Search & Replace (10 min)

Use your editor's search/replace feature:

1. `{{PROJECT_NAME}}` → Your project name
1. `{{LANGUAGE}}` → Your primary language
1. `{{DATABASE}}` → Your database
1. `{{TECH_STACK}}` → Your full stack
1. `{{GUI_FRAMEWORK}}` → Your GUI framework (or "N/A")
1. `{{ARCHITECTURE_PATTERN}}` → Your architecture
1. `{{DEPLOYMENT}}` → Your deployment method
1. `{{DATE}}` → Today's date

**Verify:** Check that placeholder count is now 27 or less:

```bash
grep -o "{{" .github/copilot-instructions.md | wc -l
```

### Phase 2: Quick Customization (10 min)

Edit these key sections:

1. **Project Context** (line ~350)

   - Update feature areas
   - Update target users
   - Update primary goals

1. **Technical Stack** (line ~500)

   - Remove irrelevant language examples
   - Keep only languages you use

1. **Database Schema** (line ~800)

   - Update entity examples if needed
   - Keep generic patterns

### Phase 3: Clean Up (10 min)

1. Search for `<!-- TODO:` (19 occurrences)
1. Review each TODO section
1. Either customize or remove TODO comment

**Verify:** Check that TODO count is 0:

```bash
grep -c "TODO:" .github/copilot-instructions.md
```

______________________________________________________________________

## Full Customization (2-4 hours)

For production-ready, team-specific instructions:

### Use the Detailed Checklist

Follow **CUSTOMIZATION_CHECKLIST.md** for complete guidance:

1. ✅ **Phase 1**: Global replacements (all 35 placeholders)
1. ✅ **Phase 2**: Feature-specific customization
1. ✅ **Phase 3**: Review all TODO comments
1. ✅ **Phase 4**: Remove irrelevant sections
1. ✅ **Phase 5**: Add project-specific content
1. ✅ **Phase 6**: Final validation
1. ✅ **Phase 7**: Test with Copilot

### Add Your Own Sections

Consider adding:

- **Team Conventions**: Code review checklist, PR templates
- **Domain Logic**: Business rules specific to your industry
- **Integrations**: Third-party services, APIs
- **Compliance**: GDPR, HIPAA, SOC2 requirements
- **Performance**: SLAs, benchmarks, optimization guidelines

______________________________________________________________________

## What Each Section Does

### 🔴 Pre-Work Checklist

**Always read before starting work** - Session log, specs, pending work

### 🚫 GitHub Mention Handling

**Security** - Prevent accidental @ mentions in docs

### 📋 Project Context

**Overview** - What you're building and why

### 🛠️ Technical Stack

**Technologies** - Languages, frameworks, tools

### 🏗️ System Architecture

**Design** - Architecture patterns, design patterns

### 💾 Database Schema

**Data** - Entity design, relationships, validation

### 📝 Coding Standards

**Style** - Language-specific best practices

### ✅ Mandatory Code Quality Checks

**Critical** - Import validation, RBAC, datetime, forward references

### 🌍 Localization (i18n)

**Multi-language** - Translation patterns, regional formatting

### ⚠️ Error Handling

**Exceptions** - Error hierarchy, patterns by layer

### 📊 Logging

**Observability** - Structured logging, performance tracking

### 🧪 Testing

**Quality** - Unit, integration, E2E patterns

### 🔒 Security

**OWASP** - Password hashing, input validation, SQL injection prevention

### 🗄️ Database Migrations

**Schema evolution** - Idempotent migrations, versioning

### ⚙️ Configuration

**Settings** - Environment-specific configs, secrets management

### 🚀 Deployment

**Release** - Pre/post-deployment checklists, rollback plan

### 📖 Session Hygiene

**Documentation** - SESSION_LOG.md, end-of-session requirements

______________________________________________________________________

## Tips for Success

### 1. Start Minimal

Don't try to customize everything at once. Replace core placeholders and start using it.

### 2. Evolve Over Time

Add project-specific content as your project grows and patterns emerge.

### 3. Keep It Relevant

Remove sections you don't need. A shorter, focused document is better than a long, generic one.

### 4. Test Early

Commit early and test with Copilot to see what works and what needs adjustment.

### 5. Team Collaboration

Have your team review and contribute to the instructions. They know the project best.

### 6. Regular Updates

Review and update quarterly as your project evolves.

______________________________________________________________________

## Common Mistakes to Avoid

❌ **Don't leave placeholders** - Replace all `{{PLACEHOLDERS}}` or remove unused sections\
❌ **Don't include irrelevant examples** - Remove language examples you don't use\
❌ **Don't skip TODO comments** - Review and resolve all `<!-- TODO:` markers\
❌ **Don't over-customize** - Start simple, add complexity as needed\
❌ **Don't forget to test** - Commit and test with Copilot to verify it works

______________________________________________________________________

## Need Help?

### Quick Reference Files

- **CUSTOMIZATION_CHECKLIST.md** - Detailed step-by-step checklist
- **PLACEHOLDER_MAPPING.md** - Complete mapping of placeholders to schema/workflow
- **README.md** - Overview and features
- **copilot-instructions.md** - The actual template (this is what you customize)

### Search Commands

```bash
# Find remaining placeholders
grep -n "{{" .github/copilot-instructions.md

# Find TODO comments
grep -n "TODO:" .github/copilot-instructions.md

# Count total lines
wc -l .github/copilot-instructions.md

# Validate template configuration
python .github/scripts/validate-template-config.py
```

______________________________________________________________________

## Troubleshooting

### Problem: Placeholder Not Replaced After Workflow

**Symptoms:**

- `{{PLACEHOLDER}}` still visible in copilot-instructions.md after running workflow
- Configuration section incomplete

**Solutions:**

1. **Check spelling**: Placeholder names are case-sensitive

   ```bash
   # Verify placeholder exists in config
   grep "PLACEHOLDER" .github/template-config.json
   ```

1. **Run validation script**:

   ```bash
   python .github/scripts/validate-template-config.py
   ```

   This will show which placeholders are missing or unused.

1. **Check workflow logs**: Go to Actions tab → Latest workflow run → Check for sed errors

1. **Manually verify YAML keys**: Ensure `.github/copilot-instructions.md` YAML block has the key:

   ```yaml
   PLACEHOLDER_NAME: "{{PLACEHOLDER_NAME}}"
   ```

### Problem: Workflow Fails with "sed: command not found" or similar

**Cause**: Running on Windows without proper shell

**Solution**: Workflow is designed for Linux (ubuntu-latest). Don't change the `runs-on` value.

### Problem: Special Characters Not Handled

**Symptoms:**

- Project name with `/`, `&`, or `\` causes sed errors
- Configuration values corrupted

**Solution**: The workflow includes `escape_sed()` function that handles this. If it still fails:

1. Check workflow logs for the exact error
1. Avoid these characters in project names: `/`, `&`, `\`
1. Or manually edit the file after workflow completes

### Problem: Validation Script Shows Errors

**Error**: "Placeholder {{NAME}} used in template but not defined in config"

**Solution**:

1. Add placeholder to `.github/template-config.json`:

   ```json
   "appropriate_section": {
     "property_name": "{{NAME}}"
   }
   ```

1. Update `.github/template-config.schema.json` with property definition

1. Re-run validation: `python .github/scripts/validate-template-config.py`

**Error**: "Placeholder {{NAME}} defined in config but not used in template"

**Solution**: This is a warning, not an error. Either:

- Add placeholder to template where it should be used, OR
- Remove unused placeholder from config (if truly not needed)

### Problem: `python -m pytest` Fails with "No module named pytest"

**Cause**: Fresh environments may not have test dependencies installed yet.

**Solution (Python projects):**

```bash
# Install project dependencies first (if requirements file exists)
if [ -f requirements.txt ]; then
  python -m pip install -r requirements.txt
fi

# Ensure pytest is available
python -m pip install pytest

# Run tests
python -m pytest -q
```

**Note**: If your project uses `pyproject.toml`, `setup.py`, or Poetry instead of `requirements.txt`, install dependencies with that tool first. CI workflows install pytest during setup, but local/manual runs need this prerequisite.

### Problem: Language-Specific Defaults Wrong

**Symptoms:**

- Selected Python but got Java frameworks
- GUI_FRAMEWORK shows wrong value

**Cause**: Language detection in workflow failed

**Solution**:

1. Check workflow input: `primary_language` must match exactly (case-sensitive)
1. Supported values: `Python`, `C#`, `Java`, `TypeScript`, `BC AL`, `Go`, `Rust`, `Other`
1. For `Other`, defaults will be generic - manually update after workflow runs

### Problem: YAML Config Block Malformed

**Symptoms:**

- Copilot doesn't recognize configuration
- Values not being used

**Solution**:

1. Verify YAML syntax: Use online YAML validator
1. Check indentation: Must use 2 spaces (not tabs)
1. Ensure quotes around values: `PROJECT_NAME: "MyProject"` (with quotes)

### How to Verify Everything Works

After running Plan B workflow:

1. **Check file was modified**:

   ```bash
   git log -1 --name-status
   # Should show: M .github/copilot-instructions.md
   ```

1. **Verify placeholders replaced**:

   ```bash
   grep "{{" .github/copilot-instructions.md | head -5
   # Should show only unused placeholders (if any)
   ```

1. **Run validation**:

   ```bash
   python .github/scripts/validate-template-config.py
   # Should pass with 0 errors (warnings OK)
   ```

1. **Test with Copilot**:

   - Open any file in your repo
   - Ask Copilot about project configuration
   - Verify it uses your project name and tech stack

______________________________________________________________________

## What's Next?

1. ✅ Copy template to your project
1. ✅ Replace core placeholders (5 min)
1. ✅ Commit and test with Copilot
1. ✅ Gradually customize over time
1. ✅ Share with your team
1. ✅ Keep it updated

**You're ready to go!** 🚀

______________________________________________________________________

**Questions?** Check README.md or CUSTOMIZATION_CHECKLIST.md for detailed guidance.
