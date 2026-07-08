"""
format_checker.py — Article quality validation (Tiers A, B, C).
Standalone module; no DB imports. All data passed as parameters.
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class CheckType(str, Enum):
    """Where the issue was detected."""
    STRUCTURAL = "structural"
    METADATA   = "metadata"
    TEMPLATE   = "template"


class Severity(str, Enum):
    """Issue severity — drives score deductions."""
    ERROR   = "error"
    WARNING = "warning"
    INFO    = "info"


# Deduction per severity level — used by compute_score()
SEVERITY_DEDUCTIONS: dict[Severity, int] = {
    Severity.ERROR:   20,
    Severity.WARNING: 10,
    Severity.INFO:     3,
}

_HEADING_RE = re.compile(r"^(#{1,6})\s")
_CODE_FENCE_RE = re.compile(r"^```")
_CODE_FENCE_LANG_RE = re.compile(r"^```\S")
_ORDERED_LIST_RE = re.compile(r"^\d+\.\s")

_INTERNAL_LINK_RE = re.compile(r'\[([^\]]*)\]\(([^)#]+\.md)(?:[#][^)]*)?\)')
_TABLE_SEP_RE = re.compile(r'^\s*\|[\s|:-]+\|\s*$')
_GFM_ALERT_RE = re.compile(r'^>\s*\[!([A-Z]+)\]')
_EMPTY_ALT_IMAGE_RE = re.compile(r'!\[\s*\]\(')
_FRONTMATTER_NO_BOLD_RE = re.compile(r'^(?!\*\*)(Category|Tags|Date Added)\s*:', re.IGNORECASE)
_VALID_ALERT_TYPES: frozenset[str] = frozenset({"NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"})
_CHUNK_MAX_CHARS = 2500  # Warning threshold — indexer splits at 2000c, but warn only for sections markedly over that limit
_H1_H3_RE = re.compile(r"^(#{1,3})\s")  # H1–H3 only — matches indexer split boundaries

# Human-readable label → internal doc_type key (duplicate from indexer.py — no import to avoid DB deps)
_LABEL_TO_DOCTYPE: dict[str, str] = {
    "AL Language":       "al",
    "C# / .NET":         "csharp",
    "MAUI":              "maui",
    "Python":            "python",
    "Dev Tools & MCP":   "dev_tool",
    "Teachable Moment":  "teachable_moment",
    "Instruction":       "instruction",
    "Pattern":           "pattern",
    "Knowledge":         "knowledge",
    "Guide":             "guide",
}
_VALID_DOC_TYPE_LABELS: frozenset[str] = frozenset(_LABEL_TO_DOCTYPE.keys())


@dataclass
class FormatIssue:
    check_type: CheckType
    severity: Severity
    issue_code: str
    line_no: int | None
    description: str
    ollama_suggestion: str | None = field(default=None)


def check_article(
    content: str,
    doc_type: str,
    tags: str | None,
    filepath: str,
    title: str = "",
    date_added: str = "",
    index_md_content: str = "",
    repo_root: str = "",
) -> list[FormatIssue]:
    """Run Tiers A, B, C synchronously. Returns all issues found."""
    issues: list[FormatIssue] = []
    issues.extend(_check_structural(content, filepath, repo_root))
    issues.extend(_check_metadata(content, doc_type, tags, filepath, title, date_added, index_md_content))
    issues.extend(_check_template(content, doc_type))
    issues.extend(_check_format_consistent(content))
    return issues


def compute_score(issues: list[FormatIssue]) -> int:
    """Convert issue list to a 0–100 quality score. max(0, 100 - deductions)."""
    deductions = sum(SEVERITY_DEDUCTIONS.get(i.severity, 0) for i in issues)
    return max(0, 100 - deductions)


def score_to_grade(score: int) -> str:
    """Convert numeric score to letter grade."""
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 45:
        return "D"
    return "F"


# ---------------------------------------------------------------------------
# Tier A — Structural (pure markdown, no DB)
# ---------------------------------------------------------------------------

def _check_structural(content: str, filepath: str = "", repo_root: str = "") -> list[FormatIssue]:
    issues: list[FormatIssue] = []
    lines = content.splitlines()

    h1_found = False
    max_heading_seen = 0
    last_heading_lineno: int | None = None  # tracks empty_section
    last_heading_level: int | None = None   # tracks level for empty_section false-positive guard
    last_heading_text: str = ""
    in_code_block = False
    fence_depth = 0  # backtick count of the opening fence
    last_non_blank_lineno: int | None = None
    last_non_blank_is_heading = False

    for i, line in enumerate(lines, start=1):
        # Code fence state tracking (depth-aware: 4-backtick blocks suppress inner 3-backtick fences)
        if _CODE_FENCE_RE.match(line):
            line_depth = len(line) - len(line.lstrip("`"))
            if not in_code_block:
                # Opening fence — check for missing language tag
                fence_depth = line_depth
                if not _CODE_FENCE_LANG_RE.match(line):
                    # Grab up to 3 lines of code content for context
                    snippet_lines = []
                    for sl in lines[i:i + 5]:  # lines[i] is line after fence (i is 1-based)
                        if sl.startswith("```"):
                            break
                        snippet_lines.append(sl.rstrip())
                    snippet = "\n".join(snippet_lines[:3])
                    issues.append(FormatIssue(
                        check_type=CheckType.STRUCTURAL, severity=Severity.INFO,
                        issue_code="unlabeled_code_block", line_no=i,
                        description=f"Code fence at line {i} has no language tag.\nPreview:\n{snippet}",
                    ))
                # Opening fence is content — clear empty_section tracker
                last_heading_lineno = None
                last_heading_level = None
                in_code_block = True
            elif line_depth >= fence_depth:
                # Closing fence — must have >= backtick count of opener
                in_code_block = False
                fence_depth = 0
            # else: inner fence (fewer backticks than opener) — treat as content, no toggle
            continue

        if in_code_block:
            continue

        if not line.strip():
            continue  # blank line — skip

        m = _HEADING_RE.match(line)
        is_heading = bool(m)

        if is_heading:
            level = len(m.group(1))  # type: ignore[union-attr]

            # missing_h1: first heading encountered is not H1
            if not h1_found:
                if level == 1:
                    h1_found = True
                else:
                    issues.append(FormatIssue(
                        check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                        issue_code="missing_h1", line_no=1,
                        description="No H1 heading found before first sub-heading.",
                    ))
                    h1_found = True  # emit once only

            # heading_level_skip: H3 without a preceding H2
            if level == 3 and max_heading_seen < 2:
                issues.append(FormatIssue(
                    check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                    issue_code="heading_level_skip", line_no=i,
                    description="H3 heading found without a preceding H2.",
                ))

            # deep_heading: H4 or deeper
            if level >= 4:
                issues.append(FormatIssue(
                    check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                    issue_code="deep_heading", line_no=i,
                    description=f"H{level} heading is deeper than recommended (H3 max).",
                ))

            # empty_section: previous heading had no content before this one.
            # Guard: only fire when the new heading is at the same or shallower level —
            # a deeper heading (child) means the parent has content in its children.
            if last_heading_lineno is not None and level <= last_heading_level:  # type: ignore[operator]
                issues.append(FormatIssue(
                    check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                    issue_code="empty_section", line_no=last_heading_lineno,
                    description=f"Section '{last_heading_text}' is empty — add content below this heading.",
                ))

            max_heading_seen = max(max_heading_seen, level)
            last_heading_lineno = i
            last_heading_level = level
            last_heading_text = line.rstrip()
        else:
            # Non-heading content — clears empty_section tracking
            last_heading_lineno = None
            last_heading_level = None

        last_non_blank_lineno = i
        last_non_blank_is_heading = is_heading

    # After full scan: no headings at all
    if not h1_found:
        issues.append(FormatIssue(
            check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
            issue_code="missing_h1", line_no=1,
            description="No H1 heading found in the document.",
        ))

    # trailing_only_heading: last non-blank element is a heading
    if last_non_blank_is_heading and last_non_blank_lineno is not None:
        issues.append(FormatIssue(
            check_type=CheckType.STRUCTURAL, severity=Severity.INFO,
            issue_code="trailing_only_heading", line_no=last_non_blank_lineno,
            description="The last non-empty element is a heading with no content following it.",
        ))

    issues.extend(_check_duplicate_h2(lines))
    issues.extend(_check_malformed_table(lines))
    issues.extend(_check_missing_image_alt(lines))
    issues.extend(_check_invalid_gfm_alert(lines))
    issues.extend(_check_section_too_large(lines))
    if repo_root:
        issues.extend(_check_broken_internal_links(lines, filepath, repo_root))

    return issues


# ---------------------------------------------------------------------------
# Tier B — Metadata (cross-reference; data passed as parameters)
# ---------------------------------------------------------------------------

def _check_metadata(
    content: str,
    doc_type: str,
    tags: str | None,
    filepath: str,
    title: str,
    date_added: str,
    index_md_content: str,
) -> list[FormatIssue]:
    issues: list[FormatIssue] = []
    filename = Path(filepath).name

    # not_in_index — only for KB articles (not uploaded files)
    if index_md_content and not filepath.startswith("_uploaded/"):
        norm = filepath.replace("\\", "/")
        if filename not in index_md_content and norm not in index_md_content:
            issues.append(FormatIssue(
                check_type=CheckType.METADATA, severity=Severity.ERROR,
                issue_code="not_in_index", line_no=None,
                description=f"Article '{filename}' is not referenced in docs/articles/INDEX.md.",
            ))

    # missing_tags
    if not tags or not str(tags).strip():
        issues.append(FormatIssue(
            check_type=CheckType.METADATA, severity=Severity.WARNING,
            issue_code="missing_tags", line_no=None,
            description="Article has no tags — reduces discoverability in MCP searches.",
        ))

    # **Doc Type** field: required in every article
    doc_type_match = re.search(r'^\*\*Doc Type\*\*\s*:\s*(.+)$', content, re.MULTILINE)
    if not doc_type_match:
        issues.append(FormatIssue(
            check_type=CheckType.METADATA, severity=Severity.ERROR,
            issue_code="missing_doc_type", line_no=None,
            description=(
                "Article is missing **Doc Type**: field — required for classification. "
                f"Valid labels: {', '.join(sorted(_VALID_DOC_TYPE_LABELS))}"
            ),
        ))
    else:
        label = doc_type_match.group(1).strip().rstrip("\\").strip()
        if label not in _VALID_DOC_TYPE_LABELS:
            issues.append(FormatIssue(
                check_type=CheckType.METADATA, severity=Severity.WARNING,
                issue_code="unknown_doc_type_label", line_no=None,
                description=(
                    f'Unknown Doc Type label "{label}". '
                    f"Valid labels: {', '.join(sorted(_VALID_DOC_TYPE_LABELS))}"
                ),
            ))

    # title_mismatch: compare H1 with stored title (if both provided)
    if title:
        h1 = _extract_h1(content)
        if h1:
            ratio = difflib.SequenceMatcher(None, h1.lower(), title.lower()).ratio()
            if ratio < 0.6:
                issues.append(FormatIssue(
                    check_type=CheckType.METADATA, severity=Severity.INFO,
                    issue_code="title_mismatch", line_no=None,
                    description=(
                        f"H1 '{h1[:60]}' differs significantly from "
                        f"stored title '{title[:60]}' (similarity {ratio:.0%})."
                    ),
                ))

    # missing_date
    if not date_added or not str(date_added).strip():
        issues.append(FormatIssue(
            check_type=CheckType.METADATA, severity=Severity.INFO,
            issue_code="missing_date", line_no=None,
            description="Article has no date_added value.",
        ))

    issues.extend(_check_missing_frontmatter_bold(content))

    return issues


def _extract_h1(content: str) -> str:
    """Return the text of the first H1 heading, or empty string."""
    for line in content.splitlines():
        if line.startswith("# ") and not line.startswith("## "):
            return line[2:].strip()
    return ""


# ---------------------------------------------------------------------------
# Tier C — Template conformance (per doc_type)
# ---------------------------------------------------------------------------

def _check_template(content: str, doc_type: str) -> list[FormatIssue]:
    if doc_type == "teachable_moment":
        return _check_tm(content)
    if doc_type == "instruction":
        return _check_howto(content)
    if doc_type == "pattern":
        return _check_pattern(content)
    return []  # 'knowledge' and unknown types: no template checks


def _h2_headings(content: str) -> list[str]:
    """Return lower-cased H2 heading texts."""
    return [
        line[3:].strip().lower()
        for line in content.splitlines()
        if line.startswith("## ")
    ]


def _has_any(headings: list[str], *keywords: str) -> bool:
    return any(any(kw in h for kw in keywords) for h in headings)


def _check_tm(content: str) -> list[FormatIssue]:
    issues = []
    h2 = _h2_headings(content)

    if not _has_any(h2, "problem", "what happened", "issue"):
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.WARNING,
            issue_code="tm_missing_problem", line_no=None,
            description="Teachable Moment is missing a Problem/Issue section (## Problem, ## What Happened, or ## Issue).",
        ))
    if not _has_any(h2, "fix", "solution", "resolution"):
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.WARNING,
            issue_code="tm_missing_fix", line_no=None,
            description="Teachable Moment is missing a Fix/Solution section (## Fix, ## Solution, or ## Resolution).",
        ))
    if "source" not in h2:
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.WARNING,
            issue_code="tm_missing_source", line_no=None,
            description="Teachable Moment is missing a '## Source' section.",
        ))
    if not _has_any(h2, "why", "root cause"):
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.INFO,
            issue_code="tm_missing_root_cause", line_no=None,
            description="Teachable Moment has no Root Cause section (## Why or ## Root Cause).",
        ))
    return issues


def _check_howto(content: str) -> list[FormatIssue]:
    issues = []
    h2 = _h2_headings(content)

    has_steps = any(_ORDERED_LIST_RE.match(line) for line in content.splitlines())
    if not has_steps:
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.WARNING,
            issue_code="howto_no_steps", line_no=None,
            description="HOW_TO article has no ordered list (numbered steps expected).",
        ))
    if not _has_any(h2, "prerequisite"):
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.INFO,
            issue_code="howto_no_prerequisites", line_no=None,
            description="HOW_TO article has no Prerequisites section.",
        ))
    return issues


def _check_pattern(content: str) -> list[FormatIssue]:
    issues = []
    h2 = _h2_headings(content)

    if not _has_any(h2, "pattern", "implementation", "solution"):
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.WARNING,
            issue_code="pattern_no_implementation", line_no=None,
            description="Pattern article has no Implementation/Solution section.",
        ))
    if not _has_any(h2, "when to use"):
        issues.append(FormatIssue(
            check_type=CheckType.TEMPLATE, severity=Severity.INFO,
            issue_code="pattern_no_when_to_use", line_no=None,
            description="Pattern article has no 'When to Use' section.",
        ))
    return issues


# ---------------------------------------------------------------------------
# New Tier A checks (v1.7.3)
# ---------------------------------------------------------------------------

def _check_section_too_large(lines: list[str]) -> list[FormatIssue]:
    """Warn when a section's prose exceeds the indexer chunk limit.

    Uses H1–H3 boundaries (_H1_H3_RE) to match what the indexer splits on.
    Code fences are excluded from the character count (Option B).
    """
    issues: list[FormatIssue] = []
    section_name: str = ""
    section_start: int | None = None
    section_chars: int = 0
    in_code_block: bool = False
    for i, line in enumerate(lines, start=1):
        if _CODE_FENCE_RE.match(line):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if _H1_H3_RE.match(line):
            if section_start is not None and section_chars > _CHUNK_MAX_CHARS:
                issues.append(FormatIssue(
                    check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                    issue_code="chunk_too_large", line_no=section_start,
                    description=(
                        f"Section '{section_name.lstrip('#').strip()}' is {section_chars} chars, "
                        f"exceeding the {_CHUNK_MAX_CHARS}-char limit. It will be split "
                        f"mid-section during indexing, reducing embedding coherence."
                    ),
                ))
            section_name = line.rstrip()
            section_start = i
            section_chars = 0
        elif section_start is not None:
            section_chars += len(line)
    # Check final section
    if section_start is not None and section_chars > _CHUNK_MAX_CHARS:
        issues.append(FormatIssue(
            check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
            issue_code="chunk_too_large", line_no=section_start,
            description=(
                f"Section '{section_name.lstrip('#').strip()}' is {section_chars} chars, "
                f"exceeding the {_CHUNK_MAX_CHARS}-char limit. It will be split "
                f"mid-section during indexing, reducing embedding coherence."
            ),
        ))
    return issues


def _check_duplicate_h2(lines: list[str]) -> list[FormatIssue]:
    """MD024: two H2 headings with identical text (outside code blocks)."""
    issues: list[FormatIssue] = []
    in_code_block = False
    seen: dict[str, int] = {}
    reported: set[str] = set()

    for i, line in enumerate(lines, start=1):
        if _CODE_FENCE_RE.match(line):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if line.startswith("## "):
            text_raw = line[3:].strip()
            text_key = text_raw.lower()
            if text_key in seen and text_key not in reported:
                reported.add(text_key)
                issues.append(FormatIssue(
                    check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                    issue_code="duplicate_h2_headings", line_no=seen[text_key],
                    description=f"H2 heading '{text_raw}' appears more than once — headings should be unique within an article.",
                ))
            else:
                seen[text_key] = i
    return issues


def _check_broken_internal_links(lines: list[str], filepath: str, repo_root: str) -> list[FormatIssue]:
    """MD052: relative .md link targets that don't exist on disk."""
    issues: list[FormatIssue] = []
    in_code_block = False
    article_dir = (Path(repo_root) / filepath).parent if filepath else Path(repo_root)

    for i, line in enumerate(lines, start=1):
        if _CODE_FENCE_RE.match(line):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        for m in _INTERNAL_LINK_RE.finditer(line):
            target = m.group(2)
            if target.startswith(("http://", "https://", "mailto:", "#", "/")):
                continue
            try:
                resolved = (article_dir / target).resolve()
                if not resolved.exists():
                    issues.append(FormatIssue(
                        check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                        issue_code="broken_internal_link", line_no=i,
                        description=f"Internal link target not found: '{target}'",
                    ))
            except (OSError, ValueError):
                pass
    return issues


def _check_missing_image_alt(lines: list[str]) -> list[FormatIssue]:
    """MD045: images with empty alt text."""
    issues: list[FormatIssue] = []
    in_code_block = False

    for i, line in enumerate(lines, start=1):
        if _CODE_FENCE_RE.match(line):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if _EMPTY_ALT_IMAGE_RE.search(line):
            issues.append(FormatIssue(
                check_type=CheckType.STRUCTURAL, severity=Severity.INFO,
                issue_code="missing_image_alt", line_no=i,
                description=f"Image at line {i} has empty alt text — add a description: ![description](url)",
            ))
    return issues


def _check_invalid_gfm_alert(lines: list[str]) -> list[FormatIssue]:
    """GFM alerts: > [!TYPE] where TYPE is not a recognised alert type."""
    issues: list[FormatIssue] = []
    in_code_block = False

    for i, line in enumerate(lines, start=1):
        if _CODE_FENCE_RE.match(line):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        m = _GFM_ALERT_RE.match(line)
        if m:
            alert_type = m.group(1)
            if alert_type not in _VALID_ALERT_TYPES:
                issues.append(FormatIssue(
                    check_type=CheckType.STRUCTURAL, severity=Severity.INFO,
                    issue_code="invalid_gfm_alert", line_no=i,
                    description=(
                        f"Invalid GFM alert type '[!{alert_type}]' at line {i}. "
                        "Valid types: NOTE, TIP, IMPORTANT, WARNING, CAUTION."
                    ),
                ))
    return issues


def _check_malformed_table(lines: list[str]) -> list[FormatIssue]:
    """MD055/MD058: pipe table without a separator row."""
    issues: list[FormatIssue] = []
    in_code_block = False
    in_table = False
    table_start = 0
    has_sep = False
    row_count = 0

    def _flush() -> None:
        nonlocal in_table, has_sep, row_count, table_start
        if in_table and row_count >= 2 and not has_sep:
            issues.append(FormatIssue(
                check_type=CheckType.STRUCTURAL, severity=Severity.WARNING,
                issue_code="malformed_table", line_no=table_start,
                description=(
                    f"Pipe table at line {table_start} has no separator row "
                    "(|---|---| expected after the header row)."
                ),
            ))
        in_table = False
        has_sep = False
        row_count = 0

    for i, line in enumerate(lines, start=1):
        if _CODE_FENCE_RE.match(line):
            _flush()
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        is_pipe = line.strip().startswith("|")
        if is_pipe:
            if not in_table:
                in_table = True
                table_start = i
                has_sep = False
                row_count = 0
            row_count += 1
            if _TABLE_SEP_RE.match(line):
                has_sep = True
        else:
            if in_table:
                _flush()

    _flush()
    return issues


# ---------------------------------------------------------------------------
# New Tier B check (v1.7.3)
# ---------------------------------------------------------------------------

def _check_missing_frontmatter_bold(content: str) -> list[FormatIssue]:
    """Frontmatter Category/Tags/Date Added fields should use **bold**: format."""
    issues: list[FormatIssue] = []
    for i, line in enumerate(content.splitlines()[:20], start=1):
        m = _FRONTMATTER_NO_BOLD_RE.match(line.strip())
        if m:
            field = m.group(1)
            issues.append(FormatIssue(
                check_type=CheckType.METADATA, severity=Severity.WARNING,
                issue_code="missing_frontmatter_bold", line_no=i,
                description=f"Frontmatter field '{field}' should use bold format: **{field}**: value",
            ))
    return issues


# ---------------------------------------------------------------------------
# mdformat consistency check (v1.7.3) — INFO, skipped if mdformat not installed
# ---------------------------------------------------------------------------

def _check_format_consistent(content: str) -> list[FormatIssue]:
    """Check if mdformat would change the content (requires mdformat + mdformat-gfm)."""
    try:
        import mdformat  # type: ignore[import]
        formatted = mdformat.text(content, extensions=["gfm"], options={"wrap": "keep"})
        if formatted != content:
            return [FormatIssue(
                check_type=CheckType.STRUCTURAL, severity=Severity.INFO,
                issue_code="format_inconsistent", line_no=None,
                description="mdformat would reformat this article — use Auto-Format to apply consistent GFM formatting.",
            )]
    except ImportError:
        pass
    except Exception:
        pass  # malformed markdown mdformat cannot process — skip silently
    return []
