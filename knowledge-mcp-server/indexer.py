"""Crawls repo docs, parses INDEX.md metadata, and builds the SQLite index.

Architecture:
  documents  — one row per source file (full content kept for domain tools)
  chunks     — one row per heading-delimited section (what gets embedded + searched)
  chunks_fts — FTS5 virtual table mirroring chunks (manual sync required)
  chunks_vec — sqlite-vec k-NN index keyed by chunk id
  meta       — embedding model identity guard (name + dim stored on first run)
"""

import hashlib
import re
import sqlite3
from datetime import date
from pathlib import Path
from typing import NamedTuple

_EXCLUDED_DIRS = {
    "archive",
    "cleanup-reports",
}

DEFAULT_SCAN_PATHS: list[dict] = [
    {"path": "docs/articles",    "type": None,           "recursive": True},
    {"path": "docs/domains",     "type": "guide",        "recursive": False},
    {"path": "docs/languages",   "type": "guide",        "recursive": False},
    {"path": "docs/development", "type": "guide",        "recursive": False},
    {"path": "docs/reference",   "type": "guide",        "recursive": True},
    {"path": ".github",          "type": "instruction",  "recursive": False},
]

DEFAULT_SKIP_FILENAMES: set[str] = {"index.md", "_knowledge_template.md", "readme.md", "copilot-instructions.md"}
DEFAULT_EXCLUDED_DIRS: set[str] = {"archive", "cleanup-reports"}
DEFAULT_CHUNK_MAX_CHARS: int = 2000
DEFAULT_CHUNK_OVERLAP_CHARS: int = 200

_KEYWORD_STOPWORDS = {
    "TM", "AL", "PATTERN", "GUIDE", "WORKFLOW", "PRINCIPLE", "ARCHITECTURE",
    "HOW", "TO", "THE", "A", "AN", "AND", "OR", "FOR", "IN", "OF", "WITH",
    "ON", "AT", "BY", "VS", "MD",
}

_CHUNK_MAX_CHARS = 2000
_CHUNK_OVERLAP_CHARS = 200


class Chunk(NamedTuple):
    ordinal: int
    heading_path: str
    chunk_text: str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def _is_in_fence(lines: list[str], up_to: int) -> bool:
    """Return True if line index `up_to` is inside an open ``` or ~~~ block."""
    in_fence = False
    fence_marker: str | None = None
    for line in lines[:up_to]:
        stripped = line.strip()
        if not in_fence:
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = True
                fence_marker = stripped[:3]
        else:
            if stripped.startswith(fence_marker):  # type: ignore[arg-type]
                in_fence = False
                fence_marker = None
    return in_fence


def _split_oversized(
    text: str,
    heading_path: str,
    chunk_max: int | None = None,
    chunk_overlap: int | None = None,
) -> list[str]:
    """Split `text` into overlapping windows, never cutting inside a fenced block."""
    _max  = chunk_max     if chunk_max     is not None else _CHUNK_MAX_CHARS
    _over = chunk_overlap if chunk_overlap is not None else _CHUNK_OVERLAP_CHARS
    # Guard: overlap must be < max to ensure the window advances each iteration
    if _over >= _max:
        _over = max(0, _max - 1)

    if len(text) <= _max:
        return [text]

    windows: list[str] = []
    start = 0
    while start < len(text):
        end = start + _max
        if end >= len(text):
            windows.append(text[start:])
            break

        # Extend end forward past any open fence
        segment = text[start:end]
        lines_so_far = segment.split("\n")
        if _is_in_fence(lines_so_far, len(lines_so_far)):
            # Find the closing fence after `end`
            rest = text[end:]
            close = re.search(r"^(`{3,}|~{3,})", rest, re.MULTILINE)
            if close:
                end = end + close.end()
            else:
                end = len(text)  # unclosed fence — take the rest

        # After fence extension end may have reached the end of text — take rest and stop
        if end >= len(text):
            windows.append(text[start:])
            break

        windows.append(text[start:end])
        start = end - _over

    if len(windows) == 1:
        return windows

    # Suffix windows with [1/N] … [N/N]
    n = len(windows)
    suffixed = []
    for i, w in enumerate(windows):
        suffix = f" [{i + 1}/{n}]"
        if heading_path and w.startswith(heading_path):
            # Insert suffix immediately after the heading line
            w = heading_path + suffix + w[len(heading_path):]
        else:
            # No heading (or heading_path is ''): suffix the first line
            first_nl = w.find("\n")
            if first_nl >= 0:
                w = w[:first_nl] + suffix + w[first_nl:]
            else:
                w = w + suffix
        suffixed.append(w)
    return suffixed


def _chunk_document(
    content: str,
    doc_type: str,
    chunk_max: int | None = None,
    chunk_overlap: int | None = None,
) -> list[Chunk]:
    """Split a document into heading-delimited chunks for indexing."""
    # Short-circuit only if there are no structural headings (e.g. pure prose snippets)
    has_headings = bool(re.search(r'^#{1,3}\s+', content, re.MULTILINE))
    if not has_headings:
        return [Chunk(ordinal=0, heading_path="", chunk_text=content.strip())]

    lines = content.split("\n")
    heading_re = re.compile(r"^(#{1,3})\s+(.+)")

    stack: list[str] = []        # current H1 > H2 > H3 ancestry
    current_body_lines: list[str] = []
    chunks: list[Chunk] = []
    ordinal = 0

    def _flush(body_lines: list[str], hp: str) -> None:
        nonlocal ordinal
        body = "\n".join(body_lines).strip()
        if not body:
            return
        chunk_text = f"{hp}\n\n{body}".strip() if hp else body
        for window in _split_oversized(chunk_text, hp, chunk_max=chunk_max, chunk_overlap=chunk_overlap):
            if window.strip():
                chunks.append(Chunk(ordinal=ordinal, heading_path=hp, chunk_text=window))
                ordinal += 1

    # Track fence state incrementally (O(N)) rather than re-scanning per line (O(N²)).
    in_fence = False
    fence_marker: str | None = None

    for line in lines:
        stripped = line.strip()
        m = heading_re.match(line)
        if m and not in_fence:
            level = len(m.group(1))  # 1, 2, or 3
            title = m.group(2).strip()

            # Flush accumulated body under the previous heading
            _flush(current_body_lines, " > ".join(stack))
            current_body_lines = []

            # Update stack: pop down to parent level, then push
            stack = stack[: level - 1]
            stack.append(title)
        else:
            current_body_lines.append(line)

        # Update fence state for the next iteration
        if not in_fence:
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = True
                fence_marker = stripped[:3]
        elif stripped.startswith(fence_marker):  # type: ignore[arg-type]
            in_fence = False
            fence_marker = None

    # Flush final section
    _flush(current_body_lines, " > ".join(stack))

    if not chunks:
        return [Chunk(ordinal=0, heading_path="", chunk_text=content.strip())]

    return chunks


def _load_sqlite_vec(conn: sqlite3.Connection) -> None:
    """Load the sqlite-vec extension into an existing connection."""
    try:
        import sqlite_vec
        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)
    except Exception as exc:
        print(f"  Warning: sqlite-vec not available ({exc}). Semantic search will be disabled.")


def _migrate_content_hash_v2(conn: sqlite3.Connection) -> None:
    if conn.execute(
        "SELECT value FROM meta WHERE key='migration_content_hash_v2'"
    ).fetchone():
        return
    # Pre-deduplicate before creating UNIQUE index — existing duplicates would cause
    # CREATE UNIQUE INDEX to fail even with IF NOT EXISTS.
    # Meta key is inside the same script so a mid-run crash does not leave DDL committed
    # but the guard unset (which would re-run the DELETE on next startup).
    # chunks_fts rebuild clears orphan FTS rows left by the cascade-deleted chunks.
    conn.executescript("""
        DELETE FROM documents
        WHERE id NOT IN (SELECT MIN(id) FROM documents GROUP BY sha256);
        CREATE UNIQUE INDEX IF NOT EXISTS idx_doc_hash ON documents(sha256);
        CREATE TABLE IF NOT EXISTS index_skipped (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            filepath     TEXT NOT NULL,
            skipped_at   TEXT DEFAULT (datetime('now','utc')),
            reason       TEXT NOT NULL,
            duplicate_of TEXT NOT NULL
        );
        INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild');
        INSERT OR IGNORE INTO meta VALUES ('migration_content_hash_v2', '1');
    """)


def _migrate_docs_fts_v3(conn: sqlite3.Connection) -> None:
    if conn.execute(
        "SELECT value FROM meta WHERE key='migration_docs_fts_v3'"
    ).fetchone():
        return
    # Do NOT catch OperationalError here — failure must not write the meta key,
    # otherwise docs_fts boost stays permanently disabled with no diagnostic.
    # Meta key is inside the same script so a mid-run crash does not leave the table
    # created but the guard unset, which would attempt to re-run on every startup.
    conn.executescript("""
        CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
            title, tags,
            content=documents, content_rowid=id,
            tokenize='porter ascii'
        );
        INSERT OR IGNORE INTO meta VALUES ('migration_docs_fts_v3', '1');
    """)


def _migrate_docs_fts_rebuild_v3a(conn: sqlite3.Connection) -> None:
    if conn.execute(
        "SELECT value FROM meta WHERE key='migration_docs_fts_rebuild_v3a'"
    ).fetchone():
        return
    # FTS5 external-content tables created with CREATE VIRTUAL TABLE have an empty
    # inverted index. Without an explicit rebuild, DELETE operations on docs_fts fail
    # with "database disk image is malformed" because FTS5 tries to update token counts
    # against an uninitialised segment tree.
    try:
        conn.executescript("""
            INSERT INTO docs_fts(docs_fts) VALUES('rebuild');
            INSERT OR IGNORE INTO meta VALUES ('migration_docs_fts_rebuild_v3a', '1');
        """)
    except sqlite3.OperationalError as exc:
        print(f"  [WARN] docs_fts rebuild skipped (will retry on next startup): {exc}")


def _ensure_schema(conn: sqlite3.Connection, embed_model: str, embed_dim: int) -> None:
    """Create tables if absent; detect and migrate old schema."""
    tables = {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )}

    # Old schema detection: has docs_fts but no chunks table
    if "docs_fts" in tables and "chunks" not in tables:
        print("  Old schema detected — dropping and rebuilding with new chunked schema...")
        conn.execute("DROP TABLE IF EXISTS docs_fts")
        conn.execute("DROP TABLE IF EXISTS documents")
        tables = set()

    if "chunks" not in tables:
        conn.executescript(f"""
            PRAGMA journal_mode = WAL;
            PRAGMA busy_timeout = 5000;
            PRAGMA foreign_keys = ON;

            CREATE TABLE documents (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                filepath       TEXT    NOT NULL UNIQUE,
                filename       TEXT    NOT NULL,
                title          TEXT    NOT NULL,
                content        TEXT    NOT NULL,
                doc_type       TEXT    NOT NULL,
                category       TEXT,
                tags           TEXT,
                tm_number      INTEGER,
                topic_keywords TEXT,
                date_added     TEXT,
                mtime          REAL    NOT NULL DEFAULT 0,
                sha256         TEXT    NOT NULL DEFAULT '',
                embed_status   TEXT    NOT NULL DEFAULT 'pending'
                               CHECK(embed_status IN ('pending','done','failed'))
            );

            CREATE TABLE chunks (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_id       INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                ordinal      INTEGER NOT NULL,
                heading_path TEXT    NOT NULL,
                chunk_text   TEXT    NOT NULL
            );

            CREATE VIRTUAL TABLE chunks_fts USING fts5(
                heading_path, chunk_text,
                content=chunks,
                content_rowid=id,
                tokenize='porter ascii'
            );

            CREATE TABLE meta (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE embed_queue (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_id       INTEGER NOT NULL UNIQUE
                             REFERENCES documents(id) ON DELETE CASCADE,
                chunks_count INTEGER NOT NULL DEFAULT 0,
                priority     INTEGER NOT NULL DEFAULT 5,
                enqueued_at  TEXT NOT NULL DEFAULT (datetime('now','utc')),
                started_at   TEXT,
                completed_at TEXT,
                attempts     INTEGER NOT NULL DEFAULT 0,
                status       TEXT NOT NULL DEFAULT 'pending'
                             CHECK(status IN ('pending','running','done','failed')),
                error        TEXT
            );

            CREATE INDEX idx_embed_queue_status
                ON embed_queue(status, priority, enqueued_at);
        """)

        # Insert initial meta values
        conn.execute("INSERT OR IGNORE INTO meta VALUES ('embed_model', ?)", (embed_model,))
        conn.execute("INSERT OR IGNORE INTO meta VALUES ('embed_dim', ?)", (str(embed_dim),))

        # chunks_vec dimension depends on the active model; create it now
        try:
            conn.execute(
                f"CREATE VIRTUAL TABLE IF NOT EXISTS chunks_vec USING vec0("
                f"chunk_id INTEGER PRIMARY KEY, embedding FLOAT[{embed_dim}])"
            )
        except sqlite3.OperationalError:
            pass

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chunks_sparse_index (
                token    TEXT    NOT NULL,
                chunk_id INTEGER NOT NULL,
                weight   REAL    NOT NULL,
                PRIMARY KEY (token, chunk_id),
                FOREIGN KEY (chunk_id) REFERENCES chunks(id) ON DELETE CASCADE
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_csi_chunk ON chunks_sparse_index(chunk_id)"
        )

    # Always run migrations for both new and existing databases
    _migrate_content_hash_v2(conn)
    _migrate_docs_fts_v3(conn)
    _migrate_docs_fts_rebuild_v3a(conn)


def _check_model_identity(conn: sqlite3.Connection, embed_model: str, embed_dim: int) -> None:
    """Wipe chunk embeddings if the embedding model has changed."""
    try:
        stored_model = conn.execute(
            "SELECT value FROM meta WHERE key = 'embed_model'"
        ).fetchone()
        stored_dim = conn.execute(
            "SELECT value FROM meta WHERE key = 'embed_dim'"
        ).fetchone()
    except sqlite3.OperationalError:
        return  # meta table not yet created

    if stored_model is None or stored_dim is None:
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('embed_model', ?)", (embed_model,))
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('embed_dim', ?)", (str(embed_dim),))
        return

    if stored_model["value"] != embed_model or stored_dim["value"] != str(embed_dim):
        print(f"  Embedding model changed ({stored_model['value']} -> {embed_model}) "
              f"- wiping chunk embeddings for full re-embed...")
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('embed_model', ?)", (embed_model,))
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('embed_dim', ?)", (str(embed_dim),))

        # Recreate chunks_vec with the new dimension.
        # DROP before CREATE so the dimension constraint is updated.
        try:
            conn.execute("DROP TABLE IF EXISTS chunks_sparse_index")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS chunks_sparse_index (
                    token    TEXT    NOT NULL,
                    chunk_id INTEGER NOT NULL,
                    weight   REAL    NOT NULL,
                    PRIMARY KEY (token, chunk_id),
                    FOREIGN KEY (chunk_id) REFERENCES chunks(id) ON DELETE CASCADE
                )
            """)
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_csi_chunk ON chunks_sparse_index(chunk_id)"
            )
        except sqlite3.OperationalError as e:
            print(f"  Warning: could not rebuild chunks_sparse_index ({e}).")

        try:
            conn.execute("DROP TABLE IF EXISTS chunks_vec")
            conn.execute(
                f"CREATE VIRTUAL TABLE chunks_vec USING vec0("
                f"chunk_id INTEGER PRIMARY KEY, embedding FLOAT[{embed_dim}])"
            )
        except sqlite3.OperationalError as e:
            print(f"  Warning: could not rebuild chunks_vec ({e}). "
                  f"Restart with sqlite-vec available to restore semantic search.")

        # Drop doc_embeddings — same dimension constraint; recreated by _ensure_content_management_schema.
        # Failure to do this causes a silent dimension mismatch after a model upgrade.
        try:
            conn.execute("DROP TABLE IF EXISTS doc_embeddings")
        except sqlite3.OperationalError as e:
            print(f"  Warning: could not drop doc_embeddings ({e}).")

        # Reset embed_status so the background worker re-embeds all docs with the new model
        try:
            conn.execute("UPDATE documents SET embed_status = 'pending'")
            conn.execute("DELETE FROM embed_queue")
        except sqlite3.OperationalError:
            pass  # Tables may not exist on very first run


def _delete_doc(conn: sqlite3.Connection, filepath: str) -> None:
    """Remove a document and all its chunks from all tables."""
    row = conn.execute(
        "SELECT id FROM documents WHERE filepath = ?", (filepath,)
    ).fetchone()
    if not row:
        return
    doc_id = row["id"]

    # FTS5 external-content tables require manual DELETE (no auto-triggers)
    conn.execute(
        "DELETE FROM chunks_fts WHERE rowid IN "
        "(SELECT id FROM chunks WHERE doc_id = ?)",
        (doc_id,),
    )
    # docs_fts external-content table: must manually mirror every DELETE
    try:
        conn.execute("DELETE FROM docs_fts WHERE rowid = ?", (doc_id,))
    except sqlite3.OperationalError as e:
        if "no such table" not in str(e).lower():
            print(f"  [WARN] docs_fts delete failed for doc_id={doc_id}: {e}")
    # sqlite-vec also requires manual DELETE
    try:
        conn.execute(
            "DELETE FROM chunks_vec WHERE chunk_id IN "
            "(SELECT id FROM chunks WHERE doc_id = ?)",
            (doc_id,),
        )
    except sqlite3.OperationalError:
        pass  # vec table not available

    # Preserve analytics: nullify doc_id so the ON DELETE CASCADE doesn't wipe hit history.
    # The filepath column (added by _ensure_analytics_tables) allows re-linking after re-insertion.
    try:
        conn.execute("UPDATE doc_hits SET doc_id = NULL WHERE doc_id = ?", (doc_id,))
    except sqlite3.OperationalError:
        pass  # doc_hits table or filepath column not yet created (first run)

    # DELETE documents cascades to chunks table
    conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))


def _insert_doc_and_chunks(
    conn: sqlite3.Connection,
    path: Path,
    forced_type: str | None,
    metadata_map: dict,
    repo_root: Path,
    chunk_max: int | None = None,
    chunk_overlap: int | None = None,
) -> int:
    """Insert a document and all its chunks. Returns number of chunks inserted."""
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0

    meta = metadata_map.get(path.resolve(), {})
    title = meta.get("title") or _extract_title(raw, path.stem.replace("_", " ").title())
    tags = meta.get("tags", "")
    category = meta.get("category", "")
    date_added = meta.get("date_added", date.today().isoformat())
    doc_type = forced_type or _read_doc_type_from_content(raw) or "knowledge"
    tm_number = _extract_tm_number(path.name)
    topic_keywords = _extract_topic_keywords(path.stem)
    sha = _sha256(path)
    mtime = path.stat().st_mtime

    try:
        filepath = str(path.relative_to(repo_root)).replace("\\", "/")
    except ValueError:
        filepath = str(path).replace("\\", "/")

    # Content-hash dedup: skip if a different path with the same sha256 is already indexed
    existing = conn.execute(
        "SELECT filepath FROM documents WHERE sha256 = ?", (sha,)
    ).fetchone()
    if existing and existing["filepath"] != filepath:
        try:
            conn.execute(
                "INSERT INTO index_skipped (filepath, reason, duplicate_of) VALUES (?,?,?)",
                (filepath, "duplicate_content", existing["filepath"]),
            )
        except sqlite3.OperationalError:
            pass  # index_skipped not yet migrated — silent
        return 0

    conn.execute(
        """INSERT OR IGNORE INTO documents
           (filepath, filename, title, content, doc_type, category, tags,
            tm_number, topic_keywords, date_added, mtime, sha256)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (filepath, path.name, title, raw, doc_type, category, tags,
         tm_number, topic_keywords, date_added, mtime, sha),
    )
    if conn.execute("SELECT changes()").fetchone()[0] == 0:
        return 0  # Duplicate filepath — skipped

    doc_id = conn.execute(
        "SELECT id FROM documents WHERE filepath = ?", (filepath,)
    ).fetchone()["id"]

    # docs_fts external-content table: must manually mirror every INSERT
    try:
        conn.execute(
            "INSERT OR IGNORE INTO docs_fts(rowid, title, tags) VALUES (?,?,?)",
            (doc_id, title, tags or ""),
        )
    except sqlite3.OperationalError as e:
        if "no such table" not in str(e).lower():
            print(f"  [WARN] docs_fts insert failed for {filepath}: {e}")

    chunk_list = _chunk_document(raw, doc_type, chunk_max=chunk_max, chunk_overlap=chunk_overlap)
    for chunk in chunk_list:
        cur = conn.execute(
            "INSERT INTO chunks (doc_id, ordinal, heading_path, chunk_text) VALUES (?,?,?,?)",
            (doc_id, chunk.ordinal, chunk.heading_path, chunk.chunk_text),
        )
        chunk_id = cur.lastrowid

        # ⚠️ FTS5 external-content: must manually mirror every INSERT into chunks_fts
        conn.execute(
            "INSERT INTO chunks_fts(rowid, heading_path, chunk_text) VALUES (?,?,?)",
            (chunk_id, chunk.heading_path, chunk.chunk_text),
        )

    return len(chunk_list)


# ---------------------------------------------------------------------------
# Metadata helpers (unchanged from original)
# ---------------------------------------------------------------------------

def _extract_title(content: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)", content, re.MULTILINE)
    return m.group(1).strip() if m else fallback


def _extract_tm_number(filename: str) -> int | None:
    m = re.match(r"^TM_(\d+)_", filename, re.IGNORECASE)
    return int(m.group(1)) if m else None


def _extract_topic_keywords(stem: str) -> str:
    words = re.split(r"[_\-]", stem.upper())
    return " ".join(w.lower() for w in words if w and w not in _KEYWORD_STOPWORDS and len(w) > 1)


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
_DOCTYPE_TO_LABEL: dict[str, str] = {v: k for k, v in _LABEL_TO_DOCTYPE.items()}

_DOC_TYPE_FIELD_RE = re.compile(r'^\*\*Doc Type\*\*\s*:\s*(.+)$', re.MULTILINE)


def _read_doc_type_from_content(raw: str) -> str | None:
    """Read **Doc Type**: <label> from article header. Returns internal key or None."""
    m = _DOC_TYPE_FIELD_RE.search(raw)
    if not m:
        return None
    label = m.group(1).strip()
    return _LABEL_TO_DOCTYPE.get(label)  # None if unrecognised label


_TAGS_FIELD_RE = re.compile(r'^\*\*Tags\*\*\s*:\s*(.+)$', re.MULTILINE)


def _read_tags_from_content(raw: str) -> str:
    """Read **Tags**: <comma list> from article header. Returns '' if absent."""
    m = _TAGS_FIELD_RE.search(raw)
    return m.group(1).strip() if m else ""


def _parse_index_md(index_path: Path, new_knowledge_dir: Path) -> dict[Path, dict]:
    """Parse INDEX.md and return metadata keyed by resolved absolute Path."""
    metadata_map: dict[Path, dict] = {}
    if not index_path.exists():
        return metadata_map

    _section_map = {
        "🎯 patterns": "Patterns",
        "🔧 workarounds": "Workarounds",
        "✨ solutions": "Solutions",
        "⭐ best practices": "Best Practices",
        "🐛 bug fixes": "Bug Fixes",
        "📚 other": "Other",
    }

    current_category = ""
    row_re = re.compile(r"\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*\[.+?\]\((.+?)\)\s*\|")

    for line in index_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            label = line[3:].strip().lower()
            for key, val in _section_map.items():
                if key in label:
                    current_category = val
                    break
            else:
                current_category = ""
            continue

        m = row_re.search(line)
        if not m:
            continue
        title, tags_raw, date_added, link_path = m.group(1), m.group(2), m.group(3), m.group(4)
        resolved = (new_knowledge_dir / link_path).resolve()
        metadata_map[resolved] = {
            "title": title.strip(),
            "tags": tags_raw.strip(),
            "category": current_category,
            "date_added": date_added,
        }

    return metadata_map


def _iter_included_paths(
    repo_root: Path,
    scan_paths: list[dict] | None = None,
    skip_filenames: set[str] | None = None,
    excluded_dirs: set[str] | None = None,
):
    """Yield (path, forced_doc_type_or_None) for all docs to index.

    scan_paths is a list of dicts: {"path": "relative/path", "type": str|None, "recursive": bool}
    Defaults to DEFAULT_SCAN_PATHS when not provided.
    """
    _skip = skip_filenames if skip_filenames is not None else DEFAULT_SKIP_FILENAMES
    _excl = {d.lower() for d in (excluded_dirs if excluded_dirs is not None else _EXCLUDED_DIRS)}

    for entry in (scan_paths or DEFAULT_SCAN_PATHS):
        dir_path = repo_root / entry["path"]
        if not dir_path.exists():
            continue
        forced_type = entry.get("type")
        glob_fn = dir_path.rglob if entry.get("recursive", True) else dir_path.glob
        for path in glob_fn("*.md"):
            if path.name.lower() in _skip:
                continue
            if path.stem.upper().startswith("TEMPLATE_"):
                continue
            if any(part.lower() in _excl for part in path.relative_to(dir_path).parts):
                continue
            yield path, forced_type


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def build_index(
    repo_root: Path,
    db_path: Path,
    progress_cb=None,
    scan_paths: list[dict] | None = None,
    skip_filenames: set[str] | None = None,
    excluded_dirs: set[str] | None = None,
    chunk_max: int | None = None,
    chunk_overlap: int | None = None,
) -> int:
    """Incrementally build (or update) the SQLite index. Returns count of changed files.

    scan_paths overrides DEFAULT_SCAN_PATHS when provided.
    skip_filenames and excluded_dirs override the module-level defaults when provided.
    chunk_max and chunk_overlap override _CHUNK_MAX_CHARS/_CHUNK_OVERLAP_CHARS when provided.
    """
    from embedder import MODEL_NAME, MODEL_DIM

    new_knowledge = repo_root / "docs" / "articles"
    index_md = new_knowledge / "INDEX.md"
    metadata_map = _parse_index_md(index_md, new_knowledge)

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    conn.execute("PRAGMA foreign_keys = ON")
    _load_sqlite_vec(conn)

    try:
        _ensure_schema(conn, MODEL_NAME, MODEL_DIM)
        _check_model_identity(conn, MODEL_NAME, MODEL_DIM)

        # Detect INDEX.md changes — metadata (title, tags, category) comes from INDEX.md,
        # not the file itself. If INDEX.md changed, force re-index of all files it covers
        # even if the file content hash is unchanged.
        index_md_sha = _sha256(index_md) if index_md.exists() else ""
        stored_index_md_sha = ""
        try:
            row = conn.execute("SELECT value FROM meta WHERE key = 'index_md_sha'").fetchone()
            if row:
                stored_index_md_sha = row["value"]
        except sqlite3.OperationalError as exc:
            print(f"  [WARN] index_md_sha read failed: {exc}")
        index_md_changed = index_md_sha != stored_index_md_sha

        # Build set of repo-relative paths whose INDEX.md metadata actually changed.
        # Only those files need re-indexing — not every file INDEX.md covers.
        index_md_paths: set[str] = set()
        if index_md_changed:
            # Resolve metadata_map keys to repo-relative strings first so we can
            # query only the relevant DB rows rather than the entire documents table.
            new_meta_by_rel: dict[str, dict] = {}
            for p, new_m in metadata_map.items():
                try:
                    rel = str(p.relative_to(repo_root)).replace("\\", "/")
                except ValueError:
                    rel = str(p).replace("\\", "/")
                new_meta_by_rel[rel] = new_m

            # Load current DB metadata for only the INDEX.md-managed files
            old_meta: dict[str, dict] = {}
            if new_meta_by_rel:
                placeholders = ",".join("?" * len(new_meta_by_rel))
                try:
                    for row in conn.execute(
                        f"SELECT filepath, title, tags, category, date_added FROM documents"
                        f" WHERE filepath IN ({placeholders})",
                        list(new_meta_by_rel.keys()),
                    ):
                        old_meta[row["filepath"]] = {
                            "title": row["title"] or "",
                            "tags": row["tags"] or "",
                            "category": row["category"] or "",
                            "date_added": row["date_added"] or "",
                        }
                except sqlite3.OperationalError:
                    pass  # first run — old_meta stays empty; every entry below gets old=None → added

            for rel, new_m in new_meta_by_rel.items():
                old = old_meta.get(rel)
                # Defensive strips — _parse_index_md normalises title/tags; category comes
                # from a hardcoded map and date_added from a digits-only regex, so all four
                # are already clean, but .strip() here guards against future parser changes.
                if old is None or (
                    old["title"] != (new_m.get("title") or "").strip()
                    or old["tags"] != (new_m.get("tags") or "").strip()
                    or old["category"] != (new_m.get("category") or "").strip()
                    or old["date_added"] != (new_m.get("date_added") or "").strip()
                ):
                    index_md_paths.add(rel)

            if not index_md_paths:
                print("  [index] INDEX.md changed but no metadata differences detected — no files re-queued.")
            # Note: files removed from INDEX.md retain their last-known title/tags/category in
            # the DB until content changes force a natural re-index. Stale metadata may appear
            # in search results until then. Full removal detection is deferred.
            # Note: if a forced file shares a sha256 with another indexed doc,
            # _insert_doc_and_chunks silently skips it (pre-existing content-hash dedup guard).

        if progress_cb:
            progress_cb("Scanning", 0, 0, "Discovering files…")

        # Gather current files
        current_files: dict[str, tuple[str, Path, str | None]] = {}
        for path, forced_type in _iter_included_paths(
            repo_root, scan_paths,
            skip_filenames=skip_filenames,
            excluded_dirs=excluded_dirs,
        ):
            try:
                sha = _sha256(path)
            except OSError:
                continue
            try:
                rel = str(path.relative_to(repo_root)).replace("\\", "/")
            except ValueError:
                rel = str(path).replace("\\", "/")
            current_files[rel] = (sha, path, forced_type)

        # Fetch known files
        known: dict[str, str] = {}
        try:
            for row in conn.execute("SELECT filepath, sha256 FROM documents"):
                known[row["filepath"]] = row["sha256"]
        except sqlite3.OperationalError as exc:
            print(f"  [WARN] documents table unavailable: {exc}")

        # Pre-calculate work so we can report accurate progress totals
        to_delete = [fp for fp in known if fp not in current_files]
        to_upsert = [
            (fp, sha, path, ft)
            for fp, (sha, path, ft) in current_files.items()
            if fp not in known or known[fp] != sha or fp in index_md_paths
        ]
        total_ops = len(to_delete) + len(to_upsert)
        done_ops = 0

        if progress_cb:
            if total_ops > 0:
                progress_cb("Indexing", 0, total_ops, f"0 / {total_ops} files")
            else:
                progress_cb("Indexing", 0, 0, "Everything up to date")

        # Delete removed files
        deleted = 0
        for filepath in to_delete:
            _delete_doc(conn, filepath)
            deleted += 1
            done_ops += 1
            if progress_cb:
                progress_cb("Indexing", done_ops, total_ops, f"Removed {Path(filepath).name}")

        # Insert new / update changed
        changed = 0
        total_chunks = 0
        for fp, sha, path, forced_type in to_upsert:
            old_quality_score = None
            if fp in known:
                # Re-indexing is delete+insert, not update — documents.id is AUTOINCREMENT,
                # so the new row gets a fresh id and quality_score always starts NULL unless
                # we carry the old value forward by filepath (same idiom as the doc_hits
                # relink below).
                try:
                    score_row = conn.execute(
                        "SELECT quality_score FROM documents WHERE filepath = ?", (fp,)
                    ).fetchone()
                    old_quality_score = score_row["quality_score"] if score_row else None
                except sqlite3.OperationalError:
                    pass  # quality_score column not yet migrated (first run)
                _delete_doc(conn, fp)
            n = _insert_doc_and_chunks(conn, path, forced_type, metadata_map, repo_root,
                                       chunk_max=chunk_max, chunk_overlap=chunk_overlap)
            if n > 0:
                changed += 1
                total_chunks += n
            # Restore is gated on "row exists", not "has chunks" — a doc with zero chunks
            # (e.g. blanked to whitespace) still gets a documents row inserted (n == 0 just
            # means no chunk rows), and would otherwise silently lose its carried score.
            if old_quality_score is not None:
                try:
                    conn.execute(
                        "UPDATE documents SET quality_score = ? WHERE filepath = ?",
                        (old_quality_score, fp),
                    )
                except sqlite3.OperationalError:
                    pass
            done_ops += 1
            if progress_cb:
                progress_cb("Indexing", done_ops, total_ops, path.name)

        # Persist INDEX.md hash so the next run knows if it changed
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('index_md_sha', ?)", (index_md_sha,)
        )

        # Re-link analytics rows whose doc_id was nullified during re-indexing.
        # Matches orphaned doc_hits back to their (new) document row via filepath.
        try:
            conn.execute("""
                UPDATE doc_hits SET doc_id = (
                    SELECT d.id FROM documents d WHERE d.filepath = doc_hits.filepath
                )
                WHERE doc_id IS NULL AND filepath IS NOT NULL
            """)
        except sqlite3.OperationalError:
            pass  # doc_hits table or filepath column not yet created

        conn.commit()

        if changed == 0 and deleted == 0:
            print("  0 files changed.")
        else:
            print(f"  {changed} file(s) updated, {deleted} deleted, {total_chunks} chunks inserted.")

        n_queued = _enqueue_missing_embeddings(conn)
        if n_queued:
            print(f"  {n_queued} document(s) queued for background embedding.")
        return changed

    finally:
        conn.close()


def _generate_embeddings(conn: sqlite3.Connection, progress_cb=None, chunk_max: int | None = None) -> None:
    """Embed all chunks that have no entry in chunks_vec yet."""
    try:
        import numpy as np
        import sqlite_vec
        from embedder import embed_both
    except ImportError as exc:
        print(f"  Skipping embeddings: {exc}")
        return

    try:
        rows = conn.execute(
            """
            SELECT c.id, c.chunk_text FROM chunks c
            LEFT JOIN chunks_vec cv ON c.id = cv.chunk_id
            WHERE cv.chunk_id IS NULL
            """
        ).fetchall()
    except sqlite3.OperationalError as e:
        print(f"  Skipping embeddings: {e}")
        return

    if not rows:
        return

    total = len(rows)
    print(f"  Generating embeddings for {total} chunks...")
    if progress_cb:
        progress_cb("Embedding", 0, total, f"0 / {total} chunks")

    _BATCH = 12
    done = 0
    try:
        for batch_start in range(0, total, _BATCH):
            batch_rows = rows[batch_start:batch_start + _BATCH]
            _trunc = chunk_max if chunk_max is not None else _CHUNK_MAX_CHARS
            batch_texts = [r["chunk_text"][:_trunc] for r in batch_rows]
            batch_vecs, batch_sparse = embed_both(batch_texts)
            for row, vec, weights in zip(batch_rows, batch_vecs, batch_sparse):
                conn.execute(
                    "INSERT OR REPLACE INTO chunks_vec(chunk_id, embedding) VALUES (?, ?)",
                    (row["id"], sqlite_vec.serialize_float32(vec.astype(np.float32).tolist())),
                )
                for token, weight in weights.items():
                    conn.execute(
                        "INSERT OR REPLACE INTO chunks_sparse_index(token, chunk_id, weight)"
                        " VALUES (?, ?, ?)",
                        (token, row["id"], float(weight)),
                    )
            conn.commit()
        print("  Embeddings stored.")
    except Exception as exc:
        print(f"  Embedding generation failed: {exc} — search will fall back to FTS5/keyword.")


def _enqueue_missing_embeddings(conn: sqlite3.Connection) -> int:
    """Insert embed_queue rows for docs that have chunks but no vectors yet.
    Uses INSERT OR IGNORE — safe to call multiple times (UNIQUE doc_id constraint).
    Returns number of documents enqueued."""
    try:
        cur = conn.execute("""
            INSERT OR IGNORE INTO embed_queue (doc_id, chunks_count, priority)
            SELECT d.id, COUNT(c.id), 5
              FROM documents d
              JOIN chunks c ON c.doc_id = d.id
              LEFT JOIN chunks_vec cv ON cv.chunk_id = c.id
             WHERE cv.chunk_id IS NULL
             GROUP BY d.id
        """)
        conn.commit()
        return cur.rowcount
    except sqlite3.OperationalError as e:
        if "no such table" not in str(e).lower():
            import logging as _log
            _log.getLogger(__name__).warning(f"_enqueue_missing_embeddings: {e}")
        return 0
