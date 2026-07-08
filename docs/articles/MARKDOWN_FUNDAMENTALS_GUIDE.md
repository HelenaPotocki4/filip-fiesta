# Markdown Fundamentals Guide

**Category**: ⭐ Best Practices
**Doc Type**: Knowledge
**Tags**: Markdown, Documentation, GitHub, GFM, CommonMark, Syntax, Writing, Formatting
**Date Added**: 2026-06-04

______________________________________________________________________

## Overview

Markdown is a lightweight markup language created by John Gruber in 2004. The design philosophy is readability-first: text in Markdown files should be readable even when not rendered. This guide covers core syntax, GitHub Flavored Markdown (GFM) extensions, and the flavor compatibility landscape relevant to developers writing KB articles, README files, and GitHub PR descriptions.

______________________________________________________________________

## How It Works

Markdown files (`.md` or `.markdown`) are passed through a **Markdown processor** (parser/renderer) that converts them to HTML. The pipeline:

```text
.md file  →  Markdown processor  →  HTML  →  browser / preview pane
```

### The Flavor Problem

There is no single "Markdown." Three variants are in common use:

| Flavor                             | Standard                | Key additions over original                          |
| ---------------------------------- | ----------------------- | ---------------------------------------------------- |
| **Original Gruber**                | 2004 spec               | Baseline — no tables, no task lists                  |
| **CommonMark**                     | Strict spec (2014+)     | Resolves ambiguities; no tables or task lists        |
| **GitHub Flavored Markdown (GFM)** | CommonMark + extensions | Tables, task lists, alerts, strikethrough, footnotes |

**This project uses GFM** — all GitHub PRs, README files, and this knowledge base render via GFM rules.

______________________________________________________________________

## Core Syntax

### Headings

```markdown
# H1 — page title
## H2 — major section
### H3 — subsection
#### H4
##### H5
###### H6
```

GitHub auto-generates a linked table of contents when a file has multiple headings.

### Text Styling

| Style         | Syntax                   | Result            |
| ------------- | ------------------------ | ----------------- |
| Bold          | `**text**` or `__text__` | **bold**          |
| Italic        | `*text*` or `_text_`     | *italic*          |
| Bold + Italic | `***text***`             | ***bold italic*** |
| Strikethrough | `~~text~~`               | ~~strikethrough~~ |
| Subscript     | `<sub>text</sub>`        | H₂O               |
| Superscript   | `<sup>text</sup>`        | E=mc²             |

### Code

**Inline code** — wrap in single backticks:

```markdown
Use `git status` to check state.
```

**Fenced code blocks** — triple backticks with a language tag:

````markdown
```python
def greet(name: str) -> str:
    return f"Hello, {name}"
```
````

Always include a language tag. This project's quality grader flags unlabeled code fences as an issue.

### Links

```markdown
[link text](https://example.com)              # external
[Guidelines](docs/CONTRIBUTING.md)            # relative path
[Jump to section](#how-it-works)              # anchor (lowercase, spaces→hyphens)
```

**Anchor rules**: letters lowercased, spaces become `-`, punctuation stripped. Duplicates get `-1`, `-2` suffixes.

### Images

```markdown
![alt text](path/to/image.png)
![alt text](https://example.com/image.png)
```

Use relative paths for images stored in the repo.

### Lists

**Unordered** (`-`, `*`, or `+`):

```markdown
- Item one
- Item two
  - Nested item
```

**Ordered**:

```markdown
1. First
2. Second
3. Third
```

**Nested** — indent with 2–4 spaces:

```markdown
1. Parent
   - Child
     - Grandchild
```

**Task lists**:

```markdown
- [x] Completed task
- [ ] Incomplete task
- [ ] \(Optional) escape parentheses like this
```

______________________________________________________________________

## GitHub Flavored Markdown (GFM) Extensions

These features are supported on GitHub but are **not part of CommonMark**. They may render differently or not at all in local editors, offline renderers, and this project's dashboard `renderMarkdown()` function.

### Tables

```markdown
| Column A | Column B | Column C |
|----------|----------|----------|
| Cell     | Cell     | Cell     |
```

Alignment with `:`:

```markdown
| Left     | Centre   | Right    |
|:---------|:--------:|---------:|
| text     | text     | text     |
```

### Alerts / Callouts

Five alert types using blockquote syntax. **GitHub-only** — renders as a plain blockquote in most local tools and this project's dashboard renderer.

```markdown
> [!NOTE]
> General information the reader should notice.

> [!TIP]
> Helpful advice or shortcut.

> [!IMPORTANT]
> Information critical to success.

> [!WARNING]
> Urgent information about potential risks.

> [!CAUTION]
> Actions that could have negative consequences.
```

### Footnotes

```markdown
This statement needs a citation.[^1]

[^1]: Source: Gruber, J. (2004). Daring Fireball.
```

### Mentions and References

```markdown
@username          # mention a GitHub user
@org/team-name     # mention a team
#123               # reference an issue or PR
```

### Color Models (GitHub Comments/Issues Only)

Backtick-wrapped color values render as inline swatches. **Only works in GitHub comments and issues — not in `.md` files or local renderers.**

```markdown
`#0969DA`             # HEX
`rgb(9, 105, 218)`    # RGB
`hsl(212, 92%, 45%)`  # HSL
```

______________________________________________________________________

## Line Breaks & Escaping

### Line Breaks

In `.md` files, a single newline does **not** create a visible line break — it's treated as a space. To force a break:

| Method              | Syntax                             |
| ------------------- | ---------------------------------- |
| Two trailing spaces | `line one  ` (2 spaces then Enter) |
| Backslash           | `line one\`                        |
| HTML tag            | `line one<br>`                     |

A blank line always creates a new paragraph.

### Escape Characters

Use `\` to prevent formatting characters from being interpreted:

```markdown
\*not italic\*
\**not bold\**
\[not a link\]
\# not a heading
```

### HTML Comments

Content inside HTML comments is hidden from the rendered output:

```markdown
<!-- This text will not appear in the rendered page -->
```

______________________________________________________________________

## Markdown Flavors Comparison

| Feature            | Original Gruber | CommonMark | GFM (GitHub) |
| ------------------ | :-------------: | :--------: | :----------: |
| Headings `#`       |       ✅        |     ✅     |      ✅      |
| Bold / Italic      |       ✅        |     ✅     |      ✅      |
| Inline code        |       ✅        |     ✅     |      ✅      |
| Fenced code blocks |       ❌        |     ✅     |      ✅      |
| Links / Images     |       ✅        |     ✅     |      ✅      |
| Unordered lists    |       ✅        |     ✅     |      ✅      |
| Ordered lists      |       ✅        |     ✅     |      ✅      |
| Tables             |       ❌        |     ❌     |      ✅      |
| Task lists         |       ❌        |     ❌     |      ✅      |
| Strikethrough `~~` |       ❌        |     ❌     |      ✅      |
| Alerts `[!NOTE]`   |       ❌        |     ❌     |      ✅      |
| Footnotes `[^1]`   |       ❌        |     ❌     |      ✅      |
| Autolinks          |       ❌        |     ✅     |      ✅      |

______________________________________________________________________

## Writing Quality Markdown for This KB

The knowledge MCP server runs a quality grader (`format_checker.py`) that scores every article 0–100. Low-scoring articles are flagged in the Quality tab. Understanding the checks helps you write articles that pass on the first scan.

### Required Metadata (20 pts each)

Every article must have these three frontmatter lines immediately after the `# Title`:

```markdown
**Category**: ⭐ Best Practices
**Tags**: Tag1, Tag2, Tag3
**Date Added**: YYYY-MM-DD
```

Missing any one is a `-20` error. The article must also be registered in `docs/articles/INDEX.md` — the grader flags `not_in_index` as a separate error.

### Structural Rules

| Rule                                                        | Severity | Deduction |
| ----------------------------------------------------------- | -------- | --------- |
| File must have a `# H1` title                               | error    | −20       |
| No skipped heading levels (e.g. H2 → H4)                    | warning  | −10       |
| No heading deeper than H4                                   | warning  | −10       |
| No empty sections (heading with no content before the next) | warning  | −10       |
| All fenced code blocks must have a language tag             | warning  | −10       |

The most common violations are **unlabeled code fences** and **empty sections**. Always write:

````markdown
```python
code here
```
````

### Template Rules (filename-prefix-based)

| Prefix     | doc_type         | Extra required sections             |
| ---------- | ---------------- | ----------------------------------- |
| `TM_`      | teachable_moment | Problem, Root Cause, Fix, Source    |
| `HOW_TO_`  | instruction      | Ordered steps, Prerequisites        |
| `PATTERN_` | pattern          | Implementation details, When to Use |
| (other)    | knowledge        | Structural + metadata only          |

### Score Thresholds

| Score  | Status                    |
| ------ | ------------------------- |
| 80–100 | ✅ Passing                |
| 60–79  | ⚠️ Warning                |
| 0–59   | ❌ Failing — fix required |

______________________________________________________________________

## See Also

- [Markdown Guide — Getting Started](https://www.markdownguide.org/getting-started/)
- [GitHub: Basic Writing and Formatting Syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
