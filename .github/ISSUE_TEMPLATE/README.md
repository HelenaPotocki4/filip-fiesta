# Issue Templates

This directory contains issue templates to help with common tasks in your project.

## Available Templates

### 1. 🎯 Initialize Copilot Instructions
**File**: `initialize-copilot-instructions.yml`

Use this template when you first set up your project to customize the `.github/copilot-instructions.md` file for your specific needs.

**When to use:**
- First time setting up project from template
- Major project restructuring
- Changing primary programming language
- Adding/removing major features

**What it does:**
- Collects project information (name, tech stack, architecture)
- Can trigger automated workflow to generate customized instructions
- Or provides info for manual customization by Spec Writer agent

**How to use:**
1. Click "New Issue" in GitHub
2. Select "Initialize Copilot Instructions"
3. Fill out the form with your project details
4. Submit issue
5. Either run workflow or ask Spec Writer agent to customize

---

### 2. 🐛 Bug Report
**File**: `bug-report.yml` _(if exists in your template)_

Standard bug report template for tracking issues.

---

### 3. ✨ Feature Request  
**File**: `implement-feature.yml` _(if exists in your template)_

Template for requesting new features or enhancements.

---

### 4. 📋 Create Specification
**File**: `create-specification.yml` _(if exists in your template)_

Request the Spec Writer agent to create a comprehensive feature specification.

---

### 5. 👁️ Code Review
**File**: `code-review.yml` _(if exists in your template)_

Request code review from the Reviewer agent.

---

### 6. 📖 Scan Copilot Integration Guide
**File**: `scan-copilot-integration-guide.yml`

Scan and analyze the COPILOT_INTEGRATION_GUIDE and new knowledge articles.

**When to use:**
- Monthly knowledge base quality review
- After creating new knowledge articles
- After updating integration guide
- Focused review of specific knowledge document
- General health check of knowledge base system

**What it does:**
- Reads `docs/articles/agents/COPILOT_INTEGRATION_GUIDE.md`
- Scans docs/articles/ folder
- Reviews knowledge articles for completeness
- Checks INDEX.md accuracy
- Provides analysis and recommendations

**How to use:**
1. Click "New Issue" in GitHub
2. Select "📖 Scan Copilot Integration Guide"
3. Enter scan title (required)
4. Optionally specify document to focus on
5. Submit issue
6. Copilot will analyze and provide detailed report

**Document Focus Examples:**
- `COPILOT_INTEGRATION_GUIDE` - Focus on integration guide itself
- `PATTERN_INTERFACE_COMPOSITION_MULTI_PHASE_WORKFLOWS` - Focus on specific pattern
- Leave empty for full knowledge base scan

---

## Adding Custom Templates

To add your own issue template:

1. Create a new `.yml` file in this directory
2. Follow GitHub's issue template format
3. Add documentation here

**Template Format**:
```yaml
name: Template Name
description: Brief description
title: "[TAG] Title format"
labels: ["label1", "label2"]
body:
  - type: markdown
    attributes:
      value: |
        Description text
  
  - type: input
    id: field_id
    attributes:
      label: Field Label
      description: Field description
    validations:
      required: true
```

## Resources

- [GitHub Issue Templates Documentation](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository)
- [Issue Form Schema](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)
