# DOCX Templates

This folder contains DOCX template files used for converting Markdown user manuals to professional Word documents.

## Purpose

DOCX templates provide:
- ✅ Professional formatting and styling
- ✅ Company branding (logo, colors)
- ✅ Consistent document structure
- ✅ Header/footer layouts
- ✅ Pre-defined styles for headings, text, code blocks

## Template Structure

Each DOCX template should include:

### 1. **Title Page**
   - Company logo
   - Document title placeholder
   - Version number
   - Date

### 2. **Table of Contents**
   - Auto-generated from headings
   - Page numbers
   - Proper formatting

### 3. **Styled Sections**
   - Heading 1, 2, 3, 4 styles defined
   - Body text style
   - Code/example block style
   - Table style
   - List styles (bulleted, numbered)

### 4. **Header/Footer**
   - Page numbers
   - Document title or company name
   - Date or version

### 5. **Callout Styles** (Optional)
   - Tips (💡)
   - Warnings (⚠️)
   - Notes (📝)
   - Examples (🎯)

## Adding a Template

To add a new DOCX template:

1. **Create the template in Microsoft Word or LibreOffice**:
   - Set up title page
   - Define all styles
   - Add header/footer
   - Insert company logo
   - Configure table of contents

2. **Save as DOCX**:
   - Filename: `[template-name]-template.docx`
   - Example: `default-template.docx`, `customer-facing-template.docx`

3. **Place in this folder**:
   - `docs/manual-templates/docx-templates/[template-name]-template.docx`

4. **Document the template**:
   - Update this README with template description
   - Note any special features or usage instructions

## Using Templates

Templates are referenced in the conversion script:

```bash
python .github/scripts/convert-manual-to-docx.py \
  --input docs/test-scenarios/USER_MANUAL_FEATURE.md \
  --template docs/manual-templates/docx-templates/default-template.docx \
  --output docs/manuals/USER_MANUAL_FEATURE.docx
```

## Current Templates

### `default-template.docx` (To be added)
**Description**: Standard professional template for customer manuals
**Features**:
- Clean, modern design
- Company logo on title page
- Standard heading styles
- Simple header/footer

### `internal-template.docx` (To be added - Optional)
**Description**: Template for internal documentation
**Features**:
- More technical appearance
- Internal branding
- Simplified formatting

## Template Requirements

When providing a template, ensure:
- [ ] All placeholder text is marked clearly
- [ ] Styles are properly named
- [ ] Logo is high resolution
- [ ] Colors match company branding
- [ ] Fonts are commonly available or embedded
- [ ] Template tested with sample content

## Multi-Language Considerations

If creating templates for multiple languages:
- Use language-neutral layouts
- Ensure text expansion room (some languages are longer)
- Test with actual translated content
- Consider right-to-left languages if needed

## Getting a Template

**Option 1**: Provide your existing template
- Place your DOCX file in this folder
- Document it in this README

**Option 2**: Request template creation
- Create a GitHub issue describing requirements
- Include branding guidelines (logo, colors, fonts)
- Provide sample output preference

**Option 3**: Use default template (when available)
- Basic professional template will be provided
- Customizable for most use cases

---

**Next Steps**: 
1. Add your first DOCX template to this folder
2. Update this README with template details
3. Test conversion with a sample manual

📄
