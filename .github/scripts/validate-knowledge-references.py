#!/usr/bin/env python3
"""
Validates that all non-superseded, non-AL knowledge articles in
docs/articles/INDEX.md are referenced in either
.github/copilot-instructions.md OR docs/CONTENT_MAP.md.

Exit codes:
  0 — all articles referenced (or explicitly exempt)
  1 — one or more articles are missing from both reference files

Exempt from individual-reference requirement:
  - Articles marked (SUPERSEDED) in the title column
  - Articles in the 'al/' subfolder — covered by the folder-level pointer:
      "📂 AL-Specific Knowledge Articles … docs/articles/al/"
"""

import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
INDEX_PATH = REPO_ROOT / "docs" / "articles" / "INDEX.md"
INSTRUCTIONS_PATH = REPO_ROOT / ".github" / "copilot-instructions.md"
MAP_PATH = REPO_ROOT / "docs" / "CONTENT_MAP.md"

# Regex: match the link column of a knowledge article row
# Captures the relative path inside ()
LINK_RE = re.compile(r"\[([^\]]+\.md)\]\(([^)]+\.md)\)")


def load_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"ERROR: file not found: {path}")
        sys.exit(1)


def parse_index(index_text: str) -> list[tuple[str, str]]:
    """
    Return list of (title, relative_path) for every article row in INDEX.md.

    Only rows that:
      - Have exactly 4 pipe-separated columns (table data rows)
      - Contain a markdown link in the last column
    are considered article rows.
    """
    articles: list[tuple[str, str]] = []
    for line in index_text.splitlines():
        line = line.strip()
        if not line.startswith("|") or line.startswith("| ---") or line.startswith("| Title") or line.startswith("| Article"):
            continue

        # Split on pipes, strip whitespace from each cell
        cells = [c.strip() for c in line.split("|")]
        # cells[0] is empty (before first |), cells[-1] is empty (after last |)
        cells = [c for c in cells if c]

        if len(cells) != 4:
            continue  # not an article row (e.g. stats rows have 2 cells)

        title = cells[0]
        link_cell = cells[3]

        match = LINK_RE.search(link_cell)
        if not match:
            continue

        rel_path = match.group(2)  # e.g. "agents/AGENT_FOCUS_RULES_PATTERN.md"
        articles.append((title, rel_path))

    return articles


def is_exempt(title: str, rel_path: str) -> tuple[bool, str]:
    """Return (exempt, reason) if the article doesn't need an individual reference."""
    if "(SUPERSEDED)" in title:
        return True, "superseded"
    if rel_path.startswith("al/"):
        return True, "al/ folder covered by folder-level pointer"
    return False, ""


def filename_referenced(filename: str, instructions_text: str, map_text: str) -> bool:
    """Check whether the bare filename appears in copilot-instructions.md OR KNOWLEDGE_CONTENT_MAP.md."""
    return filename in instructions_text or filename in map_text


def main() -> int:
    index_text = load_text(INDEX_PATH)
    instructions_text = load_text(INSTRUCTIONS_PATH)
    map_text = load_text(MAP_PATH)

    articles = parse_index(index_text)
    if not articles:
        print("ERROR: no article rows found in INDEX.md — check the format.")
        print("If INDEX.md is intentionally empty, this is unexpected; fix the parser.")
        return 1

    missing: list[tuple[str, str]] = []
    exempt_count = 0
    checked_count = 0

    for title, rel_path in articles:
        exempt, _ = is_exempt(title, rel_path)
        if exempt:
            exempt_count += 1
            continue

        filename = Path(rel_path).name
        checked_count += 1
        if not filename_referenced(filename, instructions_text, map_text):
            missing.append((title, rel_path))

    # ── Summary ────────────────────────────────────────────────────────────────
    print(f"Knowledge base audit")
    print(f"  Total articles in INDEX.md : {len(articles)}")
    print(f"  Exempt (superseded / al/)  : {exempt_count}")
    print(f"  Checked                    : {checked_count}")
    print(f"  Missing references         : {len(missing)}")
    print()

    if missing:
        print("❌ The following articles are NOT referenced in copilot-instructions.md or KNOWLEDGE_CONTENT_MAP.md:")
        for title, rel_path in missing:
            print(f"   • {rel_path}  ({title})")
        print()
        print("Fix: add a link to each missing article in the appropriate section of")
        print("     .github/copilot-instructions.md or docs/CONTENT_MAP.md,")
        print("     then re-run this check.")
        return 1

    print("✅ All checked articles are referenced in copilot-instructions.md or KNOWLEDGE_CONTENT_MAP.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
