# Manual Templates and Samples

This folder contains templates and samples for creating professional DOCX user manuals from Markdown files.

---

## 📚 Manual Organization Strategies

### Strategy 1: Modular Manuals (Per Feature/Module) ⭐ Recommended

**Approach**: Create separate manuals for each feature or module

**Structure**:
```
docs/test-scenarios/
├── USER_MANUAL_LOGIN.md
├── USER_MANUAL_CUSTOMER_MANAGEMENT.md
├── USER_MANUAL_REPORTS.md
├── USER_MANUAL_SETTINGS.md
└── USER_MANUAL_ADMIN_PANEL.md
```

**Benefits**:
- ✅ Easy to maintain and update
- ✅ Focused, concise documentation
- ✅ Users find specific features quickly
- ✅ Better for online documentation
- ✅ Independent versioning per module
- ✅ Parallel documentation work

**Best for**:
- Large applications with many features
- Agile development (features added iteratively)
- Online help systems
- Microservices architecture
- Team-based documentation

---

### Strategy 2: Comprehensive Manual (Full Application)

**Approach**: Single manual covering entire application

**Structure**:
```
docs/test-scenarios/
└── USER_MANUAL_COMPLETE.md
```

**Benefits**:
- ✅ Everything in one place
- ✅ Better for offline use
- ✅ Easier to print
- ✅ Complete reference guide
- ✅ Better for training materials
- ✅ Consistent flow and narrative

**Best for**:
- Small to medium applications
- Print distribution
- Training courses
- Offline documentation
- User handbooks
- Certification programs

---

### Strategy 3: Hybrid Approach (Both) 🎯 Best Practice

**Approach**: Maintain modular manuals, generate comprehensive version

**Workflow**:
1. **Create modular manuals** (source of truth)
   - `USER_MANUAL_LOGIN.md`
   - `USER_MANUAL_REPORTS.md`
   - `USER_MANUAL_SETTINGS.md`

2. **Merge for comprehensive manual** (generated)
   ```bash
   cat USER_MANUAL_*.md > USER_MANUAL_COMPLETE.md
   ```

3. **Convert both to DOCX**
   - Modular DOCX: For online help
   - Comprehensive DOCX: For offline/print

**Benefits**:
- ✅ Best of both worlds
- ✅ Modular for maintenance
- ✅ Comprehensive for distribution
- ✅ Flexibility for different audiences

**Example Structure**:
```
docs/manuals/
├── modular/              # Individual feature manuals
│   ├── LOGIN.docx
│   ├── REPORTS.docx
│   └── SETTINGS.docx
└── comprehensive/        # Complete application manual
    └── APPLICATION_MANUAL.docx
```

---

## 📁 Folder Structure

### `/samples/`
Sample user manuals showing good examples of:
- Step-by-step instructions
- Visual guides
- Complete walkthroughs
- FAQ sections
- Common problems and solutions

**Purpose**: Reference examples for writing new manuals

### `/docx-templates/`
DOCX template files for professional manual generation:
- Company branding
- Formatting styles
- Header/footer layouts
- Logo placement
- Font and color schemes

**Purpose**: Templates used when converting MD manuals to DOCX format

---

## 🔄 Workflow: MD to DOCX Conversion

### Primary Format: Markdown (MD)
All user manuals are **created and maintained in Markdown** format:
- Location: `docs/test-scenarios/USER_MANUAL_*.md`
- Version controlled in Git
- Easy to edit and review
- Template: `docs/test-scenarios/USER_MANUAL_TEMPLATE.md`

### Secondary Format: DOCX (On Request)
Professional DOCX manuals are **generated on demand** when requested:
- Trigger: GitHub issue or GitHub Action
- Uses templates from `docs/manual-templates/docx-templates/`
- Supports multi-language translation
- Professional formatting for customer distribution

---

## 📋 How to Request DOCX Manual

### Method 1: Via GitHub Issue
Create an issue with:
```markdown
Title: [DOCX] Convert User Manual: [Feature Name]

Description:
- Manual file: docs/test-scenarios/USER_MANUAL_[FEATURE_NAME].md
- Language: English (or specify target languages)
- Template: [default or specific template name]
- Output location: [where to save the DOCX]
```

### Method 2: Via GitHub Action (Future)
Trigger workflow manually:
1. Go to Actions tab
2. Select "Generate DOCX Manual" workflow
3. Provide inputs:
   - Manual file path
   - Target language(s)
   - Template to use

### Method 3: Daily Automated Check ⭐ NEW
**Automatic daily task** that analyzes recent changes:

**How it works**:
- Runs every day at 2 AM UTC
- Analyzes commits from last 24 hours
- Identifies features needing documentation
- Creates GitHub issue with details
- AI agent handles manual creation/update

**To enable/configure**:
1. Workflow: `.github/workflows/daily-manual-check.yml`
2. Default: Runs daily at 2 AM UTC
3. Manual trigger: Actions → "Daily Manual Update Check"
4. Adjust schedule in workflow file (cron expression)

**Customization**:
```yaml
# Edit .github/workflows/daily-manual-check.yml
on:
  schedule:
    - cron: '0 2 * * *'  # Change time (currently 2 AM UTC)
    - cron: '0 14 * * *' # Add second run (2 PM UTC)
```

**Benefits**:
- ✅ Never miss documentation updates
- ✅ Automatic detection of changes
- ✅ No manual trigger needed
- ✅ Consistent documentation cadence
- ✅ Reduces documentation debt

**Manual trigger options**:
- **Days to look back**: 1, 2, 3, 7, or 14 days
- **Force comprehensive**: Regenerate full manual

**What happens**:
1. Workflow analyzes recent commits
2. If changes detected → Creates issue
3. Issue contains analysis + AI instructions
4. AI agent creates/updates manuals
5. PR created with manual updates
6. Team reviews and merges

---

## 🌍 Multi-Language Support

### Workflow for Translated Manuals

1. **Create/Update MD Manual** (English or base language)
   - Location: `docs/test-scenarios/USER_MANUAL_[FEATURE].md`

2. **Request Translation**
   - Use Localization agent or manual translation
   - Create translated MD files: `USER_MANUAL_[FEATURE]_[LANG].md`
   - Example: `USER_MANUAL_CUSTOMER_REGISTRATION_DE.md` (German)

3. **Generate DOCX from Translated MD**
   - Request DOCX conversion for each language
   - Output: Professional DOCX in target language

### Supported Languages
(To be configured based on project needs)
- English (EN) - default
- German (DE)
- French (FR)
- Spanish (ES)
- Italian (IT)
- Portuguese (PT)
- Dutch (NL)
- [Add more as needed]

---

## 📝 DOCX Template Requirements

When providing a DOCX template, include:

### Required Elements
- [ ] Company logo and branding
- [ ] Header/footer with page numbers
- [ ] Title page layout
- [ ] Heading styles (H1, H2, H3, H4)
- [ ] Body text style
- [ ] Code/example block style
- [ ] Table of contents style
- [ ] Table formatting
- [ ] Screenshot placeholder style

### Optional Elements
- [ ] Watermark (if needed)
- [ ] Document properties (author, company)
- [ ] Custom color scheme
- [ ] Special callout boxes (tips, warnings, notes)

---

## 🛠️ Conversion Script

### Location
`.github/scripts/convert-manual-to-docx.py` (or `.sh`)

### Usage
```bash
# Convert single manual to DOCX
python .github/scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_FEATURE_NAME.md \
  --output docs/manuals/USER_MANUAL_FEATURE_NAME.docx \
  --template docs/manual-templates/docx-templates/default-template.docx \
  --language en

# Convert with translation
python .github/scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_FEATURE_NAME.md \
  --output docs/manuals/USER_MANUAL_FEATURE_NAME_DE.docx \
  --template docs/manual-templates/docx-templates/default-template.docx \
  --language de \
  --translate
```

### Dependencies
- `pandoc` - Document converter
- `python-docx` - DOCX manipulation (Python)
- Translation API (if auto-translate enabled)

---

## 📤 Output Location

Generated DOCX files are typically saved to:
- **For distribution**: `docs/manuals/` folder (not tracked in Git)
- **For archival**: `docs/specs/archive/manuals/` (optionally tracked)

Add to `.gitignore`:
```
/docs/manuals/*.docx
```

Keep templates and samples in Git:
```
!/docs/manual-templates/docx-templates/*.docx
!/docs/manual-templates/samples/*.md
```

---

## 🎯 Sample DOCX Template Structure

A good DOCX template should have:

```
[Company Logo]

═══════════════════════════════════════
  USER MANUAL
  [Feature Name]
  Version 1.0
═══════════════════════════════════════

TABLE OF CONTENTS
  1. What This Feature Does........... 1
  2. Before You Start................. 2
  3. Step-by-Step Instructions........ 3
  4. Complete Example................. 8
  5. FAQ............................. 10
  6. Common Problems................. 12

[Content with proper formatting]

───────────────────────────────────────
Page X | [Company Name] | [Date]
```

---

## 📋 Checklist: Adding a New DOCX Template

- [ ] Create DOCX file with styled sections
- [ ] Add company branding (logo, colors)
- [ ] Define all heading styles (H1-H4)
- [ ] Set up header/footer
- [ ] Add table of contents placeholder
- [ ] Style code blocks and examples
- [ ] Test with sample manual
- [ ] Save to `docs/manual-templates/docx-templates/`
- [ ] Document in this README

---

## 🔍 Quality Checklist for DOCX Manuals

Before distributing DOCX manual to customers:

### Content
- [ ] All MD content converted correctly
- [ ] No formatting issues
- [ ] Images/screenshots included
- [ ] Table of contents updated
- [ ] Page numbers correct

### Branding
- [ ] Company logo visible
- [ ] Correct colors used
- [ ] Professional appearance
- [ ] Header/footer consistent

### Language
- [ ] Translation accurate (if applicable)
- [ ] No placeholder text remaining
- [ ] Grammar and spelling checked
- [ ] Technical terms consistent

---

## 🚀 Future Enhancements

Potential improvements to the DOCX conversion workflow:

- [ ] Automated GitHub Action for conversion
- [ ] Batch conversion (all manuals at once)
- [ ] Automatic translation integration
- [ ] PDF generation from DOCX
- [ ] Version tracking in DOCX properties
- [ ] Screenshot auto-insertion
- [ ] Style validation before conversion

---

## 📞 Support

For questions about:
- **MD manual creation**: See `docs/test-scenarios/README.md`
- **DOCX template creation**: See this README
- **Translation**: Use Localization agent or contact translation team
- **Technical issues**: Create GitHub issue with `[DOCX]` tag

---

**Remember**: Markdown is the source of truth. DOCX is generated on demand for professional distribution! 📄
