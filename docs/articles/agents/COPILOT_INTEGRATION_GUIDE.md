# Copilot Knowledge Integration Guide

**Doc Type**: Knowledge

> **Historical note**: This `@workspace` command workflow was the original integration method (Feb 2026). As of template v2.15.1, the preferred approach is the `article-writer` agent (`/article-writer` in Claude Code) which enforces `doc_type`, `**Tags**:`, duplicate checks, and directory routing automatically. Use this guide for reference or for Copilot Chat environments without agent access.

This guide explains how to use the simplified Copilot command to integrate knowledge files.

______________________________________________________________________

## Quick Command

```yaml
@workspace Integrate knowledge files from docs/articles/

Instructions:
1. Scan docs/articles/ for new files (not in INDEX.md)
2. Analyze each file and determine category
3. Fill in template structure (_KNOWLEDGE_TEMPLATE.md)
4. Update INDEX.md with new entries
5. Clean up any temporary/draft files
6. Show summary of integrated knowledge
```

______________________________________________________________________

## How It Works

### 1. Copilot Scans for New Files

Copilot checks `docs/articles/` for markdown files that:

- Are NOT already listed in INDEX.md
- Are NOT the special files (\_KNOWLEDGE_TEMPLATE.md, INDEX.md, README.md, COPILOT_INTEGRATION_GUIDE.md)
- Contain actual content (not empty)

### 2. Analyzes Content

For each new file, Copilot:

- Reads the content
- Identifies the knowledge category (Pattern, Workaround, Solution, Best Practice, Bug Fix, Other)
- Extracts key information (problem, solution, examples, use cases)
- Determines appropriate title and tags

### 3. Creates Structured Article

Copilot converts your notes into proper format following `_KNOWLEDGE_TEMPLATE.md`:

- Adds metadata (category, date, status, tags)
- Creates Overview section
- Fills Problem Statement
- Documents Solution with steps
- Includes Examples (code samples)
- Defines Use Cases (when to use, when NOT to use)
- Lists Prerequisites
- Adds Related Knowledge references
- Creates Version History

### 4. Updates INDEX.md

Copilot updates the index:

- Increments category count in statistics
- Adds new entry to appropriate category table
- Uses proper filename (CATEGORY_KEYWORDS.md)
- Updates "Last Updated" timestamp

### 5. Cleans Up

Copilot removes or archives:

- Original draft files (if integrated successfully)
- Temporary notes files
- Files with unclear/incomplete content

### 6. Shows Summary

Copilot provides report:

- Number of files integrated
- List of new articles created
- Categories assigned
- Files that couldn't be processed (with reasons)

______________________________________________________________________

## Example Workflow

### Step 1: Create Quick Notes

Create file: `docs/articles/my-workflow-pattern.md`

````markdown
# Multi-Phase Workflow Pattern

Problem: Need extensible workflow with custom validation, processing, finalization

Solution: Use interface composition - one class implements IValidator, IProcessor, IFinalizer

Code:
```python
class WorkflowStrategy(IValidator, IProcessor, IFinalizer):
    def validate(self, data): pass
    def process(self, data): pass
    def finalize(self, data): pass
````

Benefits:

- Single configuration point
- Each phase independently testable
- Easy to mock for testing
- Partner can customize any phase

Works great for partner customization scenarios!

### Step 2: Run Integration Command

In Copilot Chat:

```text

@workspace Integrate knowledge files from docs/articles/

```

### Step 3: Copilot Output

```sql

✅ Integrated 1 knowledge article:

1. PATTERN_INTERFACE_COMPOSITION_MULTI_PHASE_WORKFLOWS.md
   Category: Pattern
   Title: Interface Composition for Multi-Phase Workflows
   Tags: design-pattern, interfaces, workflow, extensibility
   Added to INDEX.md under Patterns section
   Original file: my-workflow-pattern.md (removed)

Updated INDEX.md:

- Patterns count: 1 → 2
- Total count: 3 → 4
- Last Updated: 2026-02-05

Ready to review and commit!

```

### Step 4: Review & Commit

```bash
git add docs/articles/
git commit -m "knowledge: Add Interface Composition pattern"
git push
```

______________________________________________________________________

## Tips for Better Results

### What Copilot Needs

**Good** (Copilot can work with):

- Clear problem statement
- Described solution
- At least one code example
- Some context about when to use

**Better** (Copilot will produce excellent article):

- Problem statement with impact
- Step-by-step solution
- Multiple code examples (before/after)
- Use cases (when to use, when NOT)
- Prerequisites mentioned
- Related links or references

### File Naming

**You don't need to follow naming convention initially**. Create files with any descriptive name:

- ✅ `my-pattern-notes.md`
- ✅ `workaround-for-compiler-issue.md`
- ✅ `solution-database-migration.md`
- ✅ `temp-knowledge-draft.md`

Copilot will rename to proper format (CATEGORY_KEYWORDS.md) during integration.

### Content Structure

**Minimal viable content**:

```markdown
# [Title]

Problem: [What problem does this solve?]

Solution: [How to solve it]

Example:
[Code or concrete example]
```

**Ideal content**:

```markdown
# [Title]

## Problem
- What is the issue?
- When does it occur?
- What is the impact?

## Solution
- Approach overview
- Step-by-step instructions
- Key points to remember

## Examples
[Before/After code samples]
[Multiple scenarios if applicable]

## When to Use
- ✅ Apply when...
- ❌ Don't use when...

## Prerequisites
- Required knowledge
- Required tools/libraries
- Environment requirements

## References
- Documentation links
- Related issues/PRs
- External resources
```

### Categories

Copilot determines category based on content. You can hint by using keywords:

**Pattern** - "design pattern", "reusable", "architecture", "structure"
**Workaround** - "workaround", "limitation", "bypass", "hack"
**Solution** - "solution", "approach", "how to solve", "technique"
**Best Practice** - "best practice", "recommended", "should", "always/never"
**Bug Fix** - "bug", "fix", "error", "crash", "issue resolution"
**Other** - Anything else

______________________________________________________________________

## Troubleshooting

### "No new knowledge files found"

**Cause**: All `.md` files in `docs/articles/` are already in INDEX.md or are special files

**Solution**:

- Check if your file exists in the directory
- Verify filename ends with `.md`
- Check if file is already listed in INDEX.md

### "Could not determine category"

**Cause**: File content is too vague or lacks problem/solution structure

**Solution**:

- Add clear problem statement
- Describe the solution
- Include at least one example
- Use category hint keywords

### "File content too minimal"

**Cause**: File has very little content (\<50 words)

**Solution**:

- Expand problem statement
- Add more details to solution
- Include code examples
- Explain when to use

### "Duplicate knowledge detected"

**Cause**: Similar article already exists in knowledge base

**Solution**:

- Check INDEX.md for existing article
- Either update existing article OR
- Differentiate your knowledge clearly

______________________________________________________________________

## Advanced Usage

### Batch Integration

Create multiple files, then run integration once:

```text
docs/articles/
├── pattern-notes-1.md
├── pattern-notes-2.md
├── workaround-draft.md
└── solution-temp.md
```

Run: `@workspace Integrate knowledge files from docs/articles/`

Copilot processes all files in one go.

### Partial Integration

If Copilot can't process some files (too vague, duplicate, etc.), it will:

- Process what it can
- Leave problematic files for manual review
- Report which files couldn't be processed and why

You can then improve those files and re-run integration.

### Manual Override

If you prefer to follow the template manually:

1. Copy `_KNOWLEDGE_TEMPLATE.md` to new file
1. Fill in all sections
1. Use proper filename (CATEGORY_KEYWORDS.md)
1. Manually update INDEX.md
1. Commit changes

No Copilot integration needed.

______________________________________________________________________

## Comparison: Old vs New

### Old Workflow (Complex)

1. Open GitHub issue template
1. Fill 13+ form fields
1. Submit issue
1. Go to Actions tab
1. Trigger workflow manually
1. Wait for workflow to run (2-3 minutes)
1. Check for validation errors
1. If errors, fix issue and re-run
1. Wait for PR creation
1. Review PR
1. Merge PR

**Time**: 10-15 minutes\
**Steps**: 11 steps\
**Complexity**: High (workflows, Python scripts, GitHub API)

### New Workflow (Simple)

1. Create `.md` file with notes
1. Run Copilot command
1. Review & commit

**Time**: 2-3 minutes\
**Steps**: 3 steps\
**Complexity**: Low (just Copilot)

______________________________________________________________________

## FAQ

**Q: Do I need to follow the template structure when creating notes?**\
A: No! Write quick notes however you like. Copilot handles formatting.

**Q: What if I'm not sure about the category?**\
A: Don't worry! Copilot will determine it based on your content.

**Q: Can I edit the article after integration?**\
A: Yes! Edit the generated file directly and commit changes.

**Q: What if Copilot makes a mistake?**\
A: Just edit the file manually to correct it. Copilot's output is a starting point.

**Q: Can I use the old workflow with GitHub issues?**\
A: No, that workflow has been removed. Use the simple Copilot command instead.

**Q: Will this work offline?**\
A: No, Copilot requires internet connection. But you can always create files manually.

______________________________________________________________________

**Last Updated**: 2026-02-05\
**Version**: 1.0 (Simplified Workflow)
