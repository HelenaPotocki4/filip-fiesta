"""
recheck_all.py — Phase 3 quality re-check.

Re-runs format_checker on every article in the DB and updates quality_score +
format_issues. Run from repo root:

    python knowledge-mcp-server/recheck_all.py [--dry-run]

Prints before/after score-bucket distribution (0-59 / 60-79 / 80-100).
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
DB_PATH   = REPO_ROOT / "knowledge-mcp-server" / "knowledge.db"

sys.path.insert(0, str(REPO_ROOT / "knowledge-mcp-server"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

from format_checker import check_article, compute_score  # noqa: E402


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_context(content: str, line_no: int, radius: int = 1) -> str:
    lines = content.splitlines()
    start = max(0, line_no - 1 - radius)
    end   = min(len(lines), line_no + radius)
    return "\n".join(lines[start:end])


def _bucket(score: int | None) -> str:
    if score is None:
        return "unscored"
    if score < 60:
        return "0-59"
    if score < 80:
        return "60-79"
    return "80-100"


def _print_distribution(label: str, rows: list[dict]) -> None:
    buckets: dict[str, int] = {"0-59": 0, "60-79": 0, "80-100": 0, "unscored": 0}
    for r in rows:
        buckets[_bucket(r["quality_score"])] += 1
    total = len(rows)
    print(f"\n{label} (total {total} articles):")
    for name, count in buckets.items():
        pct = f"{count/total*100:.1f}%" if total else "—"
        print(f"  {name:>10}: {count:>4}  ({pct})")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Re-check quality scores for all articles.")
    parser.add_argument("--dry-run", action="store_true", help="Compute but do not write to DB.")
    args = parser.parse_args()

    index_md_path = REPO_ROOT / "docs" / "articles" / "INDEX.md"
    index_md_content = index_md_path.read_text(encoding="utf-8") if index_md_path.exists() else ""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    rows = conn.execute(
        "SELECT id, filepath, title, content, doc_type, tags, date_added, quality_score "
        "FROM documents ORDER BY id"
    ).fetchall()
    rows = [dict(r) for r in rows]

    print(f"Found {len(rows)} documents in DB.")
    _print_distribution("BEFORE", rows)

    updated = 0
    errors  = 0
    for row in rows:
        try:
            issues = check_article(
                content=row["content"],
                doc_type=row["doc_type"] or "",
                tags=row.get("tags"),
                filepath=row["filepath"],
                title=row.get("title", ""),
                date_added=row.get("date_added", ""),
                index_md_content=index_md_content,
                repo_root=str(REPO_ROOT),
            )
            score = compute_score(issues)

            if args.dry_run:
                row["quality_score"] = score
                updated += 1
                continue

            conn.execute(
                "DELETE FROM format_issues WHERE doc_id = ? AND dismissed = 0 AND suggestion_applied = 0",
                (row["id"],)
            )
            issue_rows = []
            for i in issues:
                ctx = _extract_context(row["content"], i.line_no) if i.line_no and row["content"] else None
                issue_rows.append((row["id"], i.check_type, i.severity, i.issue_code, i.line_no, i.description, ctx))
            if issue_rows:
                conn.executemany(
                    "INSERT INTO format_issues "
                    "(doc_id, check_type, severity, issue_code, line_no, description, context_text) "
                    "VALUES (?,?,?,?,?,?,?)",
                    issue_rows,
                )
            conn.execute("UPDATE documents SET quality_score = ? WHERE id = ?", (score, row["id"]))
            row["quality_score"] = score
            updated += 1

        except Exception as exc:
            print(f"  ERROR {row['filepath']}: {exc}", file=sys.stderr)
            errors += 1

    if not args.dry_run:
        conn.commit()

    conn.close()

    _print_distribution("AFTER", rows)
    suffix = " (dry-run — DB not written)" if args.dry_run else ""
    print(f"\nDone. Updated: {updated}  Errors: {errors}{suffix}")


if __name__ == "__main__":
    main()
