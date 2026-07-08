"""
fix_quality.py — Phase 2 article quality auto-fixer.

Reads format_issues from knowledge.db and applies fixes directly to markdown files.
Run from the repo root:
    python knowledge-mcp-server/fix_quality.py [--dry-run]

Auto-fixes applied:
  1. title_mismatch    — update DB title to match H1
  2. broken_internal_link — resolve bare filenames to actual paths; skip if file not found
  3. unlabeled_code_block — add language tag where detectable
  4. deep_heading      — promote h4+ to h3
  5. format_inconsistent — mdformat pass (skipped if mdformat not installed)
  6. not_in_index      — dismiss for test-scenarios/ and manual files

Generates:
  docs/QUALITY_QUESTIONS.md — issues requiring human judgment
"""
from __future__ import annotations

import argparse
import os
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

REPO_ROOT = Path(__file__).parent.parent
DB_PATH = REPO_ROOT / "knowledge-mcp-server" / "knowledge.db"
ARTICLES_DIR = REPO_ROOT / "docs" / "articles"
QUESTIONS_OUT = REPO_ROOT / "docs" / "QUALITY_QUESTIONS.md"

_CODE_FENCE_RE = re.compile(r"^```")
_CODE_FENCE_LANG_RE = re.compile(r"^```(\S+)")
_DEEP_HEADING_RE = re.compile(r"^(#{4,})\s")


# ---------------------------------------------------------------------------
# Language detection for unlabeled code blocks
# ---------------------------------------------------------------------------

_DOCTYPE_TO_LANG: dict[str, str] = {
    "al": "al",
    "csharp": "csharp",
    "maui": "csharp",
    "python": "python",
}

_AL_HINTS = re.compile(
    r"^\s*(procedure|trigger|codeunit|pageextension|tableextension|report|"
    r"page|table|enum|interface|field|var|begin|end;|namespace\s+\w+\.\w+)",
    re.MULTILINE | re.IGNORECASE,
)
_PYTHON_HINTS = re.compile(
    r"^\s*(def |class |import |from .+ import|if __name__|@\w+\s*\n)",
    re.MULTILINE,
)
_CSHARP_HINTS = re.compile(
    r"^\s*(using\s+\w+;|namespace\s+\w+;|public\s+class|private\s+\w|"
    r"protected\s+\w|\[ServiceBehavior|\[Route)",
    re.MULTILINE,
)
_BASH_HINTS = re.compile(r"^\s*(#!.*/bash|#!.*/sh|\$\s+\w|git\s+\w|npm\s+\w|dotnet\s+\w)", re.MULTILINE)
_POWERSHELL_HINTS = re.compile(r"^\s*(\$\w+\s*=|\w+-\w+\s|\[cmdletbinding\]|param\s*\()", re.MULTILINE)
_JSON_HINTS = re.compile(r"^\s*[\{\[]", re.MULTILINE)
_YAML_HINTS = re.compile(r"^[\w-]+:\s", re.MULTILINE)
_SQL_HINTS = re.compile(r"^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE TABLE|ALTER TABLE|DROP)", re.MULTILINE | re.IGNORECASE)
_XML_HINTS = re.compile(r"^\s*<[a-zA-Z]", re.MULTILINE)


def _detect_language(snippet: str, doc_type: str) -> tuple[str, bool]:
    """Return (language, is_confident). Confident if we're sure enough to auto-fix."""
    if not snippet.strip():
        return ("", False)

    # AL is very specific — high confidence
    if _AL_HINTS.search(snippet):
        return ("al", True)
    if doc_type == "al":
        return ("al", False)  # doc type hint but no code hint — low confidence

    if _PYTHON_HINTS.search(snippet):
        return ("python", True)
    if doc_type == "python":
        return ("python", False)

    if _CSHARP_HINTS.search(snippet):
        return ("csharp", True)
    if doc_type in ("csharp", "maui"):
        return ("csharp", False)

    if _POWERSHELL_HINTS.search(snippet):
        return ("powershell", True)
    if _BASH_HINTS.search(snippet):
        return ("bash", True)
    if _SQL_HINTS.search(snippet):
        return ("sql", True)
    if _XML_HINTS.search(snippet):
        return ("xml", True)
    # JSON/YAML: only confident if the pattern is clear
    if _JSON_HINTS.search(snippet) and snippet.strip().startswith(("{", "[")):
        return ("json", True)
    if _YAML_HINTS.search(snippet):
        return ("yaml", True)

    # Fall back to doc_type if there is one
    fallback = _DOCTYPE_TO_LANG.get(doc_type, "")
    return (fallback, False)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_h1(content: str) -> str:
    for line in content.splitlines():
        if line.startswith("# ") and not line.startswith("## "):
            return line[2:].strip()
    return ""


def _build_filename_map() -> dict[str, Path]:
    """Glob all .md files under docs/articles/ and map bare filename → path."""
    result: dict[str, Path] = {}
    for p in ARTICLES_DIR.rglob("*.md"):
        result[p.name] = p
    return result


def _read_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _write_file(path: Path, content: str, dry_run: bool) -> None:
    if dry_run:
        print(f"  [DRY-RUN] would write {path.relative_to(REPO_ROOT)}")
        return
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Fix 1 — title_mismatch: update DB title to match H1
# ---------------------------------------------------------------------------

def fix_title_mismatch(conn: sqlite3.Connection, dry_run: bool) -> int:
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT fi.doc_id, d.filepath, d.title
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'title_mismatch' AND fi.dismissed = 0
    """)
    rows = cur.fetchall()
    fixed = 0
    for doc_id, filepath, stored_title in rows:
        full = REPO_ROOT / filepath
        if not full.exists():
            print(f"  SKIP (file not found): {filepath}")
            continue
        content = _read_file(full)
        h1 = _extract_h1(content)
        if not h1:
            print(f"  SKIP (no H1): {filepath}")
            continue
        print(f"  {filepath}")
        print(f"    DB title : {stored_title!r}")
        print(f"    H1 title : {h1!r}")
        if not dry_run:
            cur.execute("UPDATE documents SET title = ? WHERE id = ?", (h1, doc_id))
            cur.execute("UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE doc_id = ? AND issue_code = 'title_mismatch'", (doc_id,))
        fixed += 1
    if not dry_run:
        conn.commit()
    return fixed


# ---------------------------------------------------------------------------
# Fix 2 — broken_internal_link: resolve bare filename links to actual paths
# ---------------------------------------------------------------------------

def fix_broken_links(conn: sqlite3.Connection, dry_run: bool) -> tuple[int, list[tuple]]:
    filename_map = _build_filename_map()
    cur = conn.cursor()
    cur.execute("""
        SELECT fi.doc_id, d.filepath, fi.description, fi.line_no
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'broken_internal_link' AND fi.dismissed = 0
        ORDER BY d.filepath
    """)
    rows = cur.fetchall()

    # Group by file
    by_file: dict[str, list[tuple]] = defaultdict(list)
    for doc_id, filepath, desc, line_no in rows:
        m = re.search(r"not found: '([^']+)'", desc)
        if m:
            by_file[filepath].append((doc_id, m.group(1), line_no))

    fixed_files = 0
    unfixable: list[tuple] = []

    for filepath, issues in by_file.items():
        full = REPO_ROOT / filepath
        if not full.exists():
            for doc_id, target, line_no in issues:
                unfixable.append((filepath, target, "article file not found on disk"))
            continue

        content = _read_file(full)
        file_dir = full.parent
        changed = False

        for doc_id, target, line_no in issues:
            target_path = Path(target)
            bare_name = target_path.name

            # 1. Try to resolve relative to the file's own dir
            resolved = (file_dir / target_path).resolve()
            if resolved.exists():
                # Already valid — dismiss the issue (stale)
                if not dry_run:
                    cur.execute("UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE doc_id = ? AND issue_code = 'broken_internal_link' AND description LIKE ?", (doc_id, f"%'{target}'%"))
                continue

            # 2. Only try bare-filename lookup if target has no directory component.
            # Paths like '../foo.md' or 'specs/archive/bar.md' go straight to unfixable
            # because filename_map could match the wrong file.
            if "/" not in target and "\\" not in target and bare_name in filename_map:
                actual_path = filename_map[bare_name]
                rel_str = os.path.relpath(actual_path, file_dir).replace("\\", "/")
                old_target_escaped = re.escape(target)
                content_new = re.sub(
                    r'(\[[^\]]*\]\()' + old_target_escaped + r'(\)|\s*#[^)]*\))',
                    lambda m2: m2.group(1) + rel_str + m2.group(2),
                    content,
                )
                if content_new != content:
                    print(f"  FIX link in {filepath}: '{target}' → '{rel_str}'")
                    content = content_new
                    changed = True
                    if not dry_run:
                        cur.execute("UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE doc_id = ? AND issue_code = 'broken_internal_link' AND description LIKE ?", (doc_id, f"%'{target}'%"))
                else:
                    unfixable.append((filepath, target, "regex replace found no match"))
            else:
                unfixable.append((filepath, target, "path has directory component or target not found — manual review needed"))

        if changed:
            _write_file(full, content, dry_run)
            fixed_files += 1

    if not dry_run:
        conn.commit()
    return fixed_files, unfixable


# ---------------------------------------------------------------------------
# Fix 3 — unlabeled_code_block: add language tag
# ---------------------------------------------------------------------------

def fix_unlabeled_code_blocks(conn: sqlite3.Connection, dry_run: bool) -> tuple[int, list[tuple]]:
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT fi.doc_id, d.filepath, d.doc_type
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'unlabeled_code_block' AND fi.dismissed = 0
    """)
    rows = cur.fetchall()

    fixed_count = 0
    uncertain: list[tuple] = []  # (filepath, line_no, snippet, detected_lang)

    for doc_id, filepath, doc_type in rows:
        full = REPO_ROOT / filepath
        if not full.exists():
            continue

        content = _read_file(full)
        lines = content.splitlines(keepends=True)
        new_lines = list(lines)
        in_code = False
        block_start: int | None = None
        block_lines: list[str] = []
        file_uncertain: list[tuple] = []
        offsets: dict[int, str] = {}  # line_idx → new_tag

        for idx, line in enumerate(lines):
            stripped = line.rstrip("\r\n")
            if _CODE_FENCE_RE.match(stripped):
                if not in_code:
                    # Opening fence
                    if not _CODE_FENCE_LANG_RE.match(stripped):
                        block_start = idx
                        block_lines = []
                        in_code = True
                    else:
                        in_code = True
                        block_start = None
                else:
                    # Closing fence
                    if block_start is not None:
                        # We captured an unlabeled block
                        snippet = "".join(block_lines[:20])
                        lang, confident = _detect_language(snippet, doc_type)
                        if confident and lang:
                            offsets[block_start] = lang
                        else:
                            file_uncertain.append((filepath, block_start + 1, snippet[:200], lang or "?"))
                    in_code = False
                    block_start = None
                    block_lines = []
                continue

            if in_code and block_start is not None:
                block_lines.append(line)

        if offsets:
            for idx, lang in offsets.items():
                # Replace the opening ``` with ```lang (1-based line_no = idx+1)
                new_lines[idx] = "```" + lang + "\n"
            _write_file(full, "".join(new_lines), dry_run)
            if not dry_run:
                # Only dismiss the specific line numbers we fixed, not all unlabeled blocks for this doc.
                # offsets is {0-based-index: lang}; DB line_no is 1-based.
                for idx in offsets:
                    line_no = idx + 1
                    cur.execute(
                        "UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc')"
                        " WHERE doc_id = ? AND issue_code = 'unlabeled_code_block' AND line_no = ?",
                        (doc_id, line_no),
                    )
            fixed_count += len(offsets)
            print(f"  {filepath}: fixed {len(offsets)} code fence(s) — {', '.join(set(offsets.values()))}")

        uncertain.extend(file_uncertain)

    if not dry_run:
        conn.commit()
    return fixed_count, uncertain


# ---------------------------------------------------------------------------
# Fix 4 — deep_heading: promote h4+ to h3
# ---------------------------------------------------------------------------

def fix_deep_headings(conn: sqlite3.Connection, dry_run: bool) -> int:
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT fi.doc_id, d.filepath
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'deep_heading' AND fi.dismissed = 0
    """)
    rows = cur.fetchall()

    fixed_files = 0
    for doc_id, filepath in rows:
        full = REPO_ROOT / filepath
        if not full.exists():
            continue

        content = _read_file(full)
        lines = content.splitlines(keepends=True)
        new_lines = []
        in_code = False
        changed = False

        for line in lines:
            stripped = line.rstrip("\r\n")
            if _CODE_FENCE_RE.match(stripped):
                in_code = not in_code
                new_lines.append(line)
                continue
            if in_code:
                new_lines.append(line)
                continue
            m = _DEEP_HEADING_RE.match(stripped)
            if m:
                depth = len(m.group(1))
                new_line = "### " + stripped[depth + 1:] + (line[len(stripped):] if len(line) > len(stripped) else "\n")
                new_lines.append(new_line)
                changed = True
            else:
                new_lines.append(line)

        if changed:
            _write_file(full, "".join(new_lines), dry_run)
            if not dry_run:
                cur.execute("UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE doc_id = ? AND issue_code = 'deep_heading'", (doc_id,))
            fixed_files += 1
            print(f"  {filepath}")

    if not dry_run:
        conn.commit()
    return fixed_files


# ---------------------------------------------------------------------------
# Fix 5 — format_inconsistent: mdformat pass
# ---------------------------------------------------------------------------

def fix_format_inconsistent(conn: sqlite3.Connection, dry_run: bool) -> tuple[int, int]:
    try:
        import mdformat  # type: ignore[import]
    except ImportError:
        print("  mdformat not installed — skipping format_inconsistent fixes")
        return 0, 0

    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT fi.doc_id, d.filepath
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'format_inconsistent' AND fi.dismissed = 0
    """)
    rows = cur.fetchall()

    fixed = 0
    skipped = 0
    for doc_id, filepath in rows:
        full = REPO_ROOT / filepath
        if not full.exists():
            skipped += 1
            continue

        content = _read_file(full)
        try:
            formatted = mdformat.text(content, extensions=["gfm"], options={"wrap": "keep"})
        except Exception as e:
            print(f"  SKIP (mdformat error: {e}): {filepath}")
            skipped += 1
            continue

        if formatted != content:
            _write_file(full, formatted, dry_run)
            if not dry_run:
                cur.execute("UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE doc_id = ? AND issue_code = 'format_inconsistent'", (doc_id,))
            fixed += 1
            print(f"  {filepath}")
        else:
            # mdformat reports consistent now — dismiss stale issue
            if not dry_run:
                cur.execute("UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE doc_id = ? AND issue_code = 'format_inconsistent'", (doc_id,))
            skipped += 1

    if not dry_run:
        conn.commit()
    return fixed, skipped


# ---------------------------------------------------------------------------
# Fix 6 — not_in_index: dismiss test-scenario and manual files
# ---------------------------------------------------------------------------

def fix_not_in_index(conn: sqlite3.Connection, dry_run: bool) -> int:
    cur = conn.cursor()
    # Dismiss test-scenario files (they're intentionally not in INDEX.md)
    # and KNOWLEDGE_MCP_SERVER_MANUAL.md (it's a user manual, not a KB article)
    cur.execute("""
        SELECT DISTINCT fi.doc_id, d.filepath
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'not_in_index' AND fi.dismissed = 0
    """)
    rows = cur.fetchall()
    dismissed = 0
    for doc_id, filepath in rows:
        if "test-scenarios/" in filepath or "test_scenarios/" in filepath or filepath.endswith("_MANUAL.md"):
            print(f"  Dismiss not_in_index (intentional): {filepath}")
            if not dry_run:
                cur.execute("UPDATE format_issues SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE doc_id = ? AND issue_code = 'not_in_index'", (doc_id,))
            dismissed += 1
    if not dry_run:
        conn.commit()
    return dismissed


# ---------------------------------------------------------------------------
# Generate questions file
# ---------------------------------------------------------------------------

def generate_questions_file(conn: sqlite3.Connection, uncertain_blocks: list[tuple], unfixable_links: list[tuple] | None = None) -> None:
    cur = conn.cursor()

    # Empty sections
    cur.execute("""
        SELECT d.filepath, fi.description, fi.line_no
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'empty_section' AND fi.dismissed = 0
        ORDER BY d.filepath, fi.line_no
    """)
    empty_sections = cur.fetchall()

    # Missing tags
    cur.execute("""
        SELECT d.filepath, d.doc_type, d.tags
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'missing_tags' AND fi.dismissed = 0
        ORDER BY d.filepath
    """)
    missing_tags = cur.fetchall()

    # pattern_no_when_to_use — structural question
    cur.execute("""
        SELECT d.filepath
        FROM format_issues fi
        JOIN documents d ON d.id = fi.doc_id
        WHERE fi.issue_code = 'pattern_no_when_to_use' AND fi.dismissed = 0
        ORDER BY d.filepath
    """)
    pattern_no_when = [r[0] for r in cur.fetchall()]

    lines: list[str] = [
        "# Quality Questions — Needs Human Input\n",
        "\n",
        "This file was generated by `knowledge-mcp-server/fix_quality.py`.\n",
        "Fill in answers and run the follow-up pass to apply them.\n",
        "\n",
    ]

    # ---- Empty sections ----
    lines.append("## Empty Sections\n\n")
    lines.append("These sections have a heading but no content. Add content or delete the heading.\n\n")
    lines.append("| Article | Line | Section Heading |\n")
    lines.append("|---------|------|-----------------|\n")
    for filepath, desc, line_no in empty_sections:
        # Extract heading from description: "Section '## Foo' is empty..."
        m = re.search(r"Section '([^']+)'", desc)
        heading = m.group(1) if m else desc[:60]
        rel = filepath.replace("\\", "/")
        lines.append(f"| `{rel}` | {line_no or '—'} | `{heading}` |\n")
    lines.append("\n")

    # ---- Missing tags ----
    lines.append("## Missing Tags\n\n")
    lines.append("These articles have no tags — add 2-5 relevant tags to improve MCP search.\n\n")
    lines.append("| Article | Doc Type | Current Tags | Suggested Tags |\n")
    lines.append("|---------|----------|--------------|----------------|\n")
    for filepath, doc_type, tags in missing_tags:
        rel = filepath.replace("\\", "/")
        tags_display = tags or "_(none)_"
        lines.append(f"| `{rel}` | {doc_type} | {tags_display} |  |\n")
    lines.append("\n")

    # ---- Pattern articles missing When to Use ----
    if pattern_no_when:
        lines.append("## Pattern Articles — Missing 'When to Use' Section\n\n")
        lines.append("Add a `## When to Use` section explaining which scenario this pattern applies to.\n\n")
        for fp in pattern_no_when:
            lines.append(f"- `{fp}`\n")
        lines.append("\n")

    # ---- Uncertain code blocks ----
    if uncertain_blocks:
        lines.append("## Uncertain Code Blocks\n\n")
        lines.append("These code blocks could not be auto-labeled. Specify the language tag.\n\n")
        lines.append("| Article | Line | Detected Guess | Snippet |\n")
        lines.append("|---------|------|----------------|---------|\n")
        for filepath, line_no, snippet, guess in uncertain_blocks:
            rel = filepath.replace("\\", "/")
            snippet_safe = snippet.replace("\n", " ").replace("|", "\\|")[:80]
            lines.append(f"| `{rel}` | {line_no} | `{guess}` | `{snippet_safe}` |\n")
        lines.append("\n")

    # ---- Unfixable broken links ----
    if unfixable_links:
        lines.append("## Unfixable Broken Links\n\n")
        lines.append("These internal links could not be auto-resolved. Fix the path manually.\n\n")
        lines.append("| Article | Target | Reason |\n")
        lines.append("|---------|--------|--------|\n")
        for filepath, target, reason in unfixable_links:
            rel = filepath.replace("\\", "/")
            lines.append(f"| `{rel}` | `{target}` | {reason} |\n")
        lines.append("\n")

    QUESTIONS_OUT.write_text("".join(lines), encoding="utf-8")
    print(f"\nQuestions file written: {QUESTIONS_OUT.relative_to(REPO_ROOT)}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Article quality auto-fixer")
    parser.add_argument("--dry-run", action="store_true", help="Show what would change without writing files")
    args = parser.parse_args()
    dry = args.dry_run

    if dry:
        print("=== DRY RUN — no files will be written ===\n")

    conn = sqlite3.connect(DB_PATH)

    print("── Fix 1: title_mismatch (update DB title to match H1)")
    n = fix_title_mismatch(conn, dry)
    print(f"   → {n} title(s) updated\n")

    print("── Fix 2: broken_internal_link (resolve bare filename links)")
    n, unfixable = fix_broken_links(conn, dry)
    print(f"   → {n} file(s) updated; {len(unfixable)} link(s) not resolvable\n")

    print("── Fix 3: unlabeled_code_block (add language tag)")
    n, uncertain_blocks = fix_unlabeled_code_blocks(conn, dry)
    print(f"   → {n} fence(s) tagged; {len(uncertain_blocks)} uncertain (→ questions file)\n")

    print("── Fix 4: deep_heading (promote h4+ to h3)")
    n = fix_deep_headings(conn, dry)
    print(f"   → {n} file(s) updated\n")

    print("── Fix 5: format_inconsistent (mdformat pass)")
    fixed, skipped = fix_format_inconsistent(conn, dry)
    print(f"   → {fixed} file(s) reformatted; {skipped} skipped\n")

    print("── Fix 6: not_in_index (dismiss test-scenarios + manuals)")
    n = fix_not_in_index(conn, dry)
    print(f"   → {n} issue(s) dismissed\n")

    if not dry:
        print("── Generating docs/QUALITY_QUESTIONS.md")
        generate_questions_file(conn, uncertain_blocks, unfixable)
    else:
        print("── [DRY-RUN] skipping docs/QUALITY_QUESTIONS.md generation")

    conn.close()
    print("\nDone. Review git diff before committing.")


if __name__ == "__main__":
    main()
