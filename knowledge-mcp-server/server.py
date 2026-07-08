"""Knowledge MCP Server — indexes repo docs and exposes them as queryable tools."""

# Ensure dependencies are current on every startup — covers Windows Service restarts
# where start.ps1 (which runs pip install -e .) is bypassed.
import subprocess as _sp, sys as _sys
from pathlib import Path as _Path
_sp.run(
    [_sys.executable, "-m", "pip", "install", "-e", str(_Path(__file__).parent), "--quiet"],
    check=False,
)
del _sp, _Path

# Force UTF-8 stdout/stderr so Unicode chars in print() don't crash under
# Windows Service (which defaults to cp1252 for stdout).
import sys as _sys
_sys.stdout.reconfigure(encoding="utf-8", errors="replace")
_sys.stderr.reconfigure(encoding="utf-8", errors="replace")
del _sys

import asyncio
import collections
import datetime
import hashlib
import json
import logging
import math
import os
import re
import secrets
import shutil
import sqlite3
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, Response
from similarity import SIM_SIMILAR_DEFAULT, SIM_LIKELY_DUPLICATE_DEFAULT

# ---------------------------------------------------------------------------
# In-memory log buffer — last 300 records, exposed via GET /logs
# ---------------------------------------------------------------------------

_LOG_BUFFER: collections.deque = collections.deque(maxlen=300)
_LOG_LOCK = threading.Lock()


class _BufferHandler(logging.Handler):
    """Appends structured log records to _LOG_BUFFER."""
    def emit(self, record: logging.LogRecord) -> None:
        entry = {
            "ts": datetime.datetime.fromtimestamp(record.created).isoformat(timespec="seconds"),
            "level": record.levelname,
            "msg": self.format(record),
        }
        with _LOG_LOCK:
            _LOG_BUFFER.append(entry)


_logger = logging.getLogger("knowledge_mcp")
_logger.setLevel(logging.DEBUG)
_buf_handler = _BufferHandler()
_buf_handler.setFormatter(logging.Formatter("%(message)s"))
_logger.addHandler(_buf_handler)
# Also echo to stdout so the terminal still shows output
_stdout_handler = logging.StreamHandler()
_stdout_handler.setFormatter(logging.Formatter("%(message)s"))
_logger.addHandler(_stdout_handler)

# ---------------------------------------------------------------------------
# Tool-call logging helpers
# ---------------------------------------------------------------------------

def _log_tool(name: str, params: dict | None = None) -> None:
    _logger.debug(f"[tool] {name} called" + (f" {params}" if params else ""))

def _log_tool_done(name: str) -> None:
    _logger.debug(f"[tool] {name} done")

def _log_tool_err(name: str, exc: Exception) -> None:
    _logger.error(f"[tool] {name} error: {type(exc).__name__}: {exc}")


# ---------------------------------------------------------------------------
# Concurrency guard for search_knowledge (has await inside with _conn())
# ---------------------------------------------------------------------------

_tool_sem: asyncio.Semaphore | None = None

def _get_tool_sem() -> asyncio.Semaphore:
    global _tool_sem
    if _tool_sem is None:
        _tool_sem = asyncio.Semaphore(2)
    return _tool_sem

# Suppress uvicorn access-log spam in the buffer (keep it in stdout only via uvicorn's own logger)
logging.getLogger("uvicorn.access").propagate = False

_HERE = Path(__file__).parent

_env_file = _HERE / ".env"
if _env_file.exists():
    for _line in _env_file.read_text(encoding="utf-8").splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _, _v = _line.partition("=")
            _v = _v.strip().strip('"').strip("'")
            os.environ.setdefault(_k.strip(), _v)

REPO_ROOT = Path(os.environ.get("KNOWLEDGE_REPO_ROOT", str(_HERE.parent)))
DB_PATH = _HERE / "knowledge.db"
_HOST = os.environ.get("KNOWLEDGE_HOST", "127.0.0.1")
_PORT = int(os.environ.get("KNOWLEDGE_PORT", "9130"))
_OLLAMA_HOST     = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
_OLLAMA_MODEL    = os.environ.get("OLLAMA_MODEL", "")
_OLLAMA_EXE_PATH = ""  # empty = auto-detect; set from meta on startup
_QUERY_EXPANSION_ENABLED: bool = False
_QUERY_EXPANSION_TIMEOUT: float = 2.0
_MCP_EXPANSION_TIMEOUT: float = 3.0  # separate timeout for MCP tool calls (max 10s)
_MCP_SKIP_THRESHOLD: int = 3  # skip expansion if base search returns at least this many results

# ---------------------------------------------------------------------------
# Background embedding worker — globals
# ---------------------------------------------------------------------------

MAX_EMBED_ATTEMPTS  = 3      # retries before a queue row is marked 'failed'
EMBED_WORKER_POLL_S = 2.0    # seconds to sleep between polls when queue is empty

_EMBED_THREAD: threading.Thread | None = None
_embed_worker_error: str | None = None    # set if the worker thread exits with an exception
_embed_schema_ready = threading.Event()  # set by _run_initial_index after schema migration

# ---------------------------------------------------------------------------
# Background quality worker — globals
# ---------------------------------------------------------------------------

_QUALITY_THREAD: threading.Thread | None = None
_quality_schema_ready = threading.Event()  # set after schema migration, mirrors embed pattern
_QUALITY_SCAN_RUNNING = False              # True while /quality-check-all batch is active
_quality_scan_lock = threading.Lock()      # guards _QUALITY_SCAN_RUNNING
_AUTO_FORMAT_RUNNING = False              # True while /auto-format-all batch is active
_auto_format_lock = threading.Lock()      # guards _AUTO_FORMAT_RUNNING
_AUTO_FORMAT_ON_UPLOAD: bool = False      # loaded from meta at startup

_QUALITY_SCAN_PROGRESS: dict = {"current": 0, "total": 0}
_AUTO_FORMAT_PROGRESS: dict = {"current": 0, "total": 0}
_SMART_REFORMAT_PROGRESS: dict = {"current": 0, "total": 0, "changed": 0}
_QUALITY_SCAN_LAST_RESULTS: list = []
_AUTO_FORMAT_LAST_RESULTS: list = []
_QUALITY_SCAN_RAN_AT: str | None = None
_AUTO_FORMAT_RAN_AT: str | None = None
_SMART_REFORMAT_RUNNING = False
_smart_reformat_lock = threading.Lock()

_SIM_SCAN_RUNNING  = False              # True while /detect-similarities full scan is active
_sim_scan_lock     = threading.Lock()   # guards _SIM_SCAN_RUNNING
_SIM_SCAN_PROGRESS: dict = {"current": 0, "total": 0}
_CLASSIFY_RUNNING  = False              # True while /organize/classify batch is active
_classify_lock     = threading.Lock()   # guards _CLASSIFY_RUNNING


mcp = FastMCP("knowledge-base", stateless_http=True, host=_HOST, port=_PORT)

# ---------------------------------------------------------------------------
# Model TTL — unload the embedding model after N seconds of search inactivity
# ---------------------------------------------------------------------------

_MODEL_TTL: int = 600          # seconds; 0 = never auto-unload; set in main()
_ttl_timer: threading.Timer | None = None
_ttl_lock = threading.Lock()   # protects _ttl_timer only

# ---------------------------------------------------------------------------
# Dashboard state — updated by main() and _rebuild_and_unload()
# ---------------------------------------------------------------------------

_observer = None           # watchdog Observer; set after observer.start() in main()
_last_build_time: datetime.datetime | None = None   # set after each successful build_index()
_start_time: datetime.datetime = datetime.datetime.now()
_search_count: int = 0     # total searches served (MCP tool + REST endpoint)
_reindex_count: int = 0    # total successful re-indexes after startup
_error_count: int = 0      # errors logged via _log_error()
_index_ready: bool = False  # True after first build_index() completes
_index_progress: dict = {"phase": "", "current": 0, "total": 0, "detail": ""}


def _set_progress(phase: str, current: int = 0, total: int = 0, detail: str = "") -> None:
    _index_progress["phase"] = phase
    _index_progress["current"] = current
    _index_progress["total"] = total
    _index_progress["detail"] = detail


_NOT_READY_MSG = "Knowledge index is still building — please wait a moment and try again."

# ---------------------------------------------------------------------------
# Settings password — SHA-256 hashed, stored in meta table
# ---------------------------------------------------------------------------

_DEFAULT_PASSWORD_HASH = hashlib.sha256(
    os.environ.get("KNOWLEDGE_MCP_DEFAULT_PASSWORD", "P@ssw0rd").encode()
).hexdigest()
_SESSION_TOKENS: dict[str, float] = {}   # token -> expiry epoch
_SESSION_TTL = 8 * 3600                  # 8 hours
_SESSION_LOCK = threading.Lock()


def _load_password_hash() -> str:
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'settings_password_hash'"
            ).fetchone()
            return row["value"] if row else _DEFAULT_PASSWORD_HASH
    except Exception:
        return _DEFAULT_PASSWORD_HASH


def _save_password_hash(hash_str: str) -> None:
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('settings_password_hash', ?)", (hash_str,)
        )
        conn.commit()


def _issue_token() -> str:
    token = secrets.token_hex(32)
    expiry = time.time() + _SESSION_TTL
    with _SESSION_LOCK:
        _SESSION_TOKENS[token] = expiry
        # prune expired tokens while we're here
        now = time.time()
        for t in [t for t, exp in _SESSION_TOKENS.items() if exp < now]:
            del _SESSION_TOKENS[t]
    return token


def _check_session_token(request: Request) -> bool:
    token = request.headers.get("X-Settings-Token", "")
    if not token:
        return False
    with _SESSION_LOCK:
        expiry = _SESSION_TOKENS.get(token)
        if expiry is None:
            return False
        if time.time() > expiry:
            del _SESSION_TOKENS[token]
            return False
        return True


def _invalidate_all_tokens() -> None:
    with _SESSION_LOCK:
        _SESSION_TOKENS.clear()


# ---------------------------------------------------------------------------
# Topic Cards — domain-scoped tool constants
# ---------------------------------------------------------------------------

_STATIC_TOOL_NAMES: frozenset[str] = frozenset({
    "search_knowledge", "get_teachable_moment", "get_pattern",
    "get_instruction", "list_instructions",
})
_TOOL_NAME_RE = re.compile(r'^[a-z][a-z0-9_]{1,39}$')

_BUILTIN_TOOL_DEFAULTS: dict[str, str] = {
    "search_knowledge": (
        "Search all knowledge base documents using hybrid FTS5 + semantic + sparse retrieval. "
        "Use for topic exploration, concept questions, or when you don't know which article to read. "
        "Not for: fetching a specific known article — use get_pattern, get_teachable_moment, or get_instruction for those."
    ),
    "get_pattern": (
        "Retrieve a full coding pattern or best-practice article by topic keyword. "
        "Use when you know a pattern exists (e.g. 'error collection', 'tempblob', 'try function'). "
        "Not for: open-ended topic search — use search_knowledge for that."
    ),
    "get_teachable_moment": (
        "Fetch a Teachable Moment (TM) article by its number (e.g. 42 for TM #42). "
        "Use when you know the exact TM number. "
        "Not for: finding TMs by topic — use search_knowledge with a description of the problem instead."
    ),
    "get_instruction": (
        "Fetch a specific HOW_TO guide or instruction file by partial title or keyword. "
        "Use when you know which guide you need by name. "
        "Not for: browsing what guides exist — use list_instructions for that."
    ),
    "list_instructions": (
        "List all available HOW_TO guides and instruction files with their titles and filepaths. "
        "Use to discover what guides exist before fetching one with get_instruction. "
        "Not for: searching article content — use search_knowledge for that."
    ),
    "get_answer": (
        "Get a synthesized answer using Ollama to summarize top search results into a direct response. "
        "Use for factual questions when you want a concise answer, not a list of articles. "
        "Not for: browsing articles or finding all docs on a topic — use search_knowledge for that. "
        "Returns fallback excerpts if Ollama is unavailable."
    ),
    "get_related_articles": (
        "Find articles related to a given document by semantic similarity. "
        "Pass a filepath (e.g. 'docs/articles/PATTERN_FOO.md') or partial document title. "
        "Returns up to 5 related articles with similarity scores. "
        "Not for: general keyword searches — use search_knowledge for those."
    ),
    "add_note": (
        "Save a new article or note into the knowledge base during this session. "
        "Use when you want to preserve a finding, workaround, or reference for future sessions. "
        "Not for: updating or editing existing articles — use the dashboard for edits."
    ),
    "get_recent_articles": (
        "List the most recently added articles in the knowledge base, newest first. "
        "Use at session start to check what has been added since last time. "
        "Not for: searching by topic — use search_knowledge for that."
    ),
    "propose_article": (
        "Propose a new markdown article for admin review before it enters the knowledge base. "
        "Anyone can call this — it does NOT require admin authentication, and the article does "
        "NOT become searchable until a human admin reviews and confirms it in the dashboard. "
        "Not for: articles that should be searchable immediately — use add_note for that instead."
    ),
}


def _load_builtin_tools_config() -> dict[str, bool]:
    """Read builtin_tools_config from meta. Missing key → all enabled (safe upgrade path)."""
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'builtin_tools_config'"
            ).fetchone()
            if row:
                stored = json.loads(row["value"])
                return {name: stored.get(name, True) for name in _BUILTIN_TOOL_DEFAULTS}
    except Exception as exc:
        _logger.debug("builtin_tools_config unavailable: %s", exc)
    return {name: True for name in _BUILTIN_TOOL_DEFAULTS}

DEFAULT_TOPIC_CARDS: list[dict] = [
    {
        "display_name": "AL Language",
        "tool_name": "al_language",
        "when_to_use": (
            "BEFORE writing or changing any AL / Business Central code, check here FIRST for the "
            "project's established pattern instead of coding from general knowledge — codeunit "
            "architecture, table/page extensions, permission sets, event subscribers, AL error "
            "handling, BC API integration, AL performance, XLIFF localization, BC deployment."
        ),
        "when_not_to_use": (
            "Not for Python, C#, MAUI, or general programming questions — use the relevant domain tool."
        ),
        "description": (
            "BEFORE writing or changing any AL / Business Central code, check here FIRST for the "
            "project's established pattern instead of coding from general knowledge — codeunit "
            "architecture, table/page extensions, permission sets, event subscribers, AL error "
            "handling, BC API integration, AL performance, XLIFF localization, BC deployment."
        ),
        "filter_types": json.dumps(["al"]),
        "filter_tags": "al",
        "filter_path": None,
    },
    {
        "display_name": "Python",
        "tool_name": "python",
        "when_to_use": (
            "BEFORE writing or changing Python code, check here FIRST for the documented pattern — "
            "async/await, type hints, dataclasses, pytest, decorators, context managers, packaging, "
            "tooling (pip/venv/uv), standard library, and Python 3.12–3.16 features."
        ),
        "when_not_to_use": (
            "Not for AL/Business Central, C#, or MAUI questions — use the relevant domain tool."
        ),
        "description": (
            "BEFORE writing or changing Python code, check here FIRST for the documented pattern — "
            "async/await, type hints, dataclasses, pytest, decorators, context managers, packaging, "
            "tooling (pip/venv/uv), standard library, and Python 3.12–3.16 features."
        ),
        "filter_types": json.dumps(["python"]),
        "filter_tags": "python",
        "filter_path": None,
    },
    {
        "display_name": "C# & .NET",
        "tool_name": "csharp_dotnet",
        "when_to_use": (
            "BEFORE writing or changing C# / .NET code, check here FIRST for the documented pattern — "
            "async/await Task patterns, LINQ, dependency injection, Entity Framework, records, "
            "nullable reference types, ASP.NET Core, .NET runtime, and .NET 8/9 features."
        ),
        "when_not_to_use": (
            "Not for MAUI mobile/UI questions — use search_maui. "
            "Not for Python or AL questions — use the relevant domain tool."
        ),
        "description": (
            "BEFORE writing or changing C# / .NET code, check here FIRST for the documented pattern — "
            "async/await Task patterns, LINQ, dependency injection, Entity Framework, records, "
            "nullable reference types, ASP.NET Core, .NET runtime, and .NET 8/9 features."
        ),
        "filter_types": json.dumps(["csharp"]),
        "filter_tags": "csharp",
        "filter_path": None,
    },
    {
        "display_name": ".NET MAUI",
        "tool_name": "maui",
        "when_to_use": (
            "BEFORE building or changing .NET MAUI UI, check here FIRST for the documented pattern — "
            "MVVM, Shell navigation, platform-specific bindings, ContentPage layouts, CollectionView, "
            "data binding, Xamarin.Forms migration, and cross-platform UI design."
        ),
        "when_not_to_use": (
            "Not for general C#/.NET (non-UI) questions — use search_csharp_dotnet instead."
        ),
        "description": (
            "BEFORE building or changing .NET MAUI UI, check here FIRST for the documented pattern — "
            "MVVM, Shell navigation, platform-specific bindings, ContentPage layouts, CollectionView, "
            "data binding, Xamarin.Forms migration, and cross-platform UI design."
        ),
        "filter_types": json.dumps(["maui"]),
        "filter_tags": "maui",
        "filter_path": None,
    },
    {
        "display_name": "Dev Tools & MCP",
        "tool_name": "dev_tools",
        "when_to_use": (
            "BEFORE configuring an MCP server, Claude Code tool, or Copilot integration — or setting "
            "up development tooling — check here FIRST for the setup guide and known gotchas instead "
            "of guessing at config. Covers MCP server guides and tooling documentation."
        ),
        "when_not_to_use": (
            "Not for language-specific questions (AL, Python, C#, MAUI) — use the relevant domain tool."
        ),
        "description": (
            "BEFORE configuring an MCP server, Claude Code tool, or Copilot integration — or setting "
            "up development tooling — check here FIRST for the setup guide and known gotchas instead "
            "of guessing at config. Covers MCP server guides and tooling documentation."
        ),
        "filter_types": json.dumps(["dev_tool"]),
        "filter_tags": "mcp",
        "filter_path": None,
    },
    {
        "display_name": "Teachable Moments",
        "tool_name": "teachable_moments",
        "when_to_use": (
            "BEFORE implementing anything AI agents commonly get wrong — a pattern, posting routine, "
            "permission check, status flow, migration, git/branch workflow, review step, or "
            "tool-selection decision — check here FIRST for a documented incident and follow its "
            "lesson before writing code. Also use to recall a specific Teachable Moment by number."
        ),
        "when_not_to_use": (
            "Not for general knowledge lookups — use search_knowledge or a domain-specific tool instead."
        ),
        "description": (
            "BEFORE implementing anything AI agents commonly get wrong — a pattern, posting routine, "
            "permission check, status flow, migration, git/branch workflow, review step, or "
            "tool-selection decision — check here FIRST for a documented incident and follow its "
            "lesson before writing code. Also use to recall a specific Teachable Moment by number."
        ),
        "filter_types": json.dumps(["teachable_moment"]),
        "filter_path": None,
    },
]


def _load_ollama_config() -> tuple[str, str, str]:
    """Load Ollama host, model, and exe_path from meta table, falling back to env-var globals."""
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'ollama_config'"
            ).fetchone()
            if row:
                cfg = json.loads(row["value"])
                return (
                    cfg.get("host", _OLLAMA_HOST),
                    cfg.get("model", _OLLAMA_MODEL),
                    cfg.get("exe_path", ""),
                )
    except Exception as exc:
        _logger.debug(f"_load_ollama_config: meta not ready or error ({exc}), using env defaults")
    return _OLLAMA_HOST, _OLLAMA_MODEL, ""


def _save_ollama_config(host: str, model: str, exe_path: str = "") -> None:
    """Persist Ollama host, model, and optional exe_path to the meta table."""
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('ollama_config', ?)",
            (json.dumps({"host": host, "model": model, "exe_path": exe_path}),),
        )


def _load_query_expansion_enabled() -> bool:
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'query_expansion_enabled'"
            ).fetchone()
            if row:
                return row["value"] == "1"
    except Exception as exc:
        _logger.debug(f"_load_query_expansion_enabled: {exc}")
    return False


def _load_auto_format_on_upload() -> bool:
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'auto_format_on_upload'"
            ).fetchone()
            if row:
                return row["value"] == "1"
    except Exception as exc:
        _logger.debug(f"_load_auto_format_on_upload: {exc}")
    return False


def _save_auto_format_on_upload(enabled: bool) -> None:
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('auto_format_on_upload', ?)",
            ("1" if enabled else "0",),
        )
        conn.commit()


def _load_query_expansion_timeout() -> float:
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'query_expansion_timeout'"
            ).fetchone()
            if row:
                return max(0.5, min(180.0, float(row["value"])))
    except Exception as exc:
        _logger.debug(f"_load_query_expansion_timeout: {exc}")
    return 2.0


def _load_mcp_expansion_timeout() -> float:
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'mcp_expansion_timeout'"
            ).fetchone()
            if row:
                return max(0.5, min(10.0, float(row["value"])))
    except Exception as exc:
        _logger.debug(f"_load_mcp_expansion_timeout: {exc}")
    return 3.0


def _load_scan_paths() -> list[dict]:
    """Load scan paths from the meta table, falling back to DEFAULT_SCAN_PATHS."""
    from indexer import DEFAULT_SCAN_PATHS
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'scan_paths'"
            ).fetchone()
            if row:
                return json.loads(row["value"])
    except Exception as exc:
        _logger.debug("scan_paths unavailable: %s", exc)
    return DEFAULT_SCAN_PATHS


def _save_scan_paths(paths: list[dict]) -> None:
    """Persist scan paths to the meta table."""
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('scan_paths', ?)",
            (json.dumps(paths),),
        )
        conn.commit()


_KNOWN_INDEX_CONFIG_KEYS = {"skip_filenames", "excluded_dirs", "chunk_max_chars", "chunk_overlap_chars"}


def _load_index_config() -> dict:
    """Load index filter/chunk config from the meta table, falling back to defaults."""
    from indexer import (DEFAULT_SKIP_FILENAMES, DEFAULT_EXCLUDED_DIRS,
                         DEFAULT_CHUNK_MAX_CHARS, DEFAULT_CHUNK_OVERLAP_CHARS)
    defaults: dict = {
        "skip_filenames": sorted(DEFAULT_SKIP_FILENAMES),
        "excluded_dirs":  sorted(DEFAULT_EXCLUDED_DIRS),
        "chunk_max_chars": DEFAULT_CHUNK_MAX_CHARS,
        "chunk_overlap_chars": DEFAULT_CHUNK_OVERLAP_CHARS,
    }
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'index_config'"
            ).fetchone()
            if row:
                stored = {k: v for k, v in json.loads(row["value"]).items()
                          if k in _KNOWN_INDEX_CONFIG_KEYS}
                defaults.update(stored)
    except Exception:
        pass
    return defaults


def _save_index_config(config: dict) -> None:
    """Persist index config to the meta table."""
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('index_config', ?)",
            (json.dumps(config),),
        )
        conn.commit()


def _build_index_kwargs() -> dict:
    """Return all build_index() keyword arguments loaded from persisted config."""
    cfg = _load_index_config()
    return dict(
        scan_paths=_load_scan_paths(),
        skip_filenames=set(cfg["skip_filenames"]),
        excluded_dirs=set(cfg["excluded_dirs"]),
        chunk_max=cfg["chunk_max_chars"],
        chunk_overlap=cfg["chunk_overlap_chars"],
    )


def _load_server_description() -> str:
    """Load user-defined server description from meta table."""
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'server_description'"
            ).fetchone()
            return row["value"] if row else ""
    except Exception:
        return ""


def _save_server_description(desc: str) -> None:
    """Persist server description to meta table."""
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('server_description', ?)", (desc,)
        )
        conn.commit()


def _load_server_title() -> str:
    """Load configurable dashboard title from meta table."""
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'server_title'"
            ).fetchone()
            return row["value"] if row else "BE-terna Knowledge Server"
    except Exception:
        return "BE-terna Knowledge Server"


def _save_server_title(title: str) -> None:
    """Persist dashboard title to meta table."""
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('server_title', ?)", (title[:200],)
        )
        conn.commit()


def _load_server_logo_url() -> str:
    """Load optional logo URL from meta table."""
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'server_logo_url'"
            ).fetchone()
            return row["value"] if row else ""
    except Exception:
        return ""


def _save_server_logo_url(url: str) -> None:
    """Persist logo URL to meta table."""
    with _conn(load_vec=False) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO meta VALUES ('server_logo_url', ?)", (url[:500],)
        )
        conn.commit()


def _get_version() -> str:
    """Read server version — installed package metadata first, inline TOML parse fallback."""
    import importlib.metadata
    try:
        return importlib.metadata.version("knowledge-mcp-server")
    except Exception as exc:
        _logger.debug("package metadata unavailable: %s", exc)
    try:
        text = (_HERE / "pyproject.toml").read_text(encoding="utf-8")
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("version") and "=" in stripped:
                return stripped.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception as exc:
        _logger.debug("pyproject.toml unreadable: %s", exc)
    return "unknown"


# ---------------------------------------------------------------------------
# Watchdog concurrency guard — prevents simultaneous build_index() calls
# ---------------------------------------------------------------------------

_rebuild_timer: threading.Timer | None = None
_rebuild_lock = threading.Lock()        # protects _rebuild_timer handle
_index_lock = threading.Lock()          # held for the duration of build_index(); non-blocking acquire
_stats_lock = threading.Lock()          # protects _search_count increments/reads/resets
_index_pending = False                  # set when a file event arrives while indexing is running
_index_pending_lock = threading.Lock()  # protects _index_pending read-check-act atomicity


def _schedule_model_unload() -> None:
    """(Re)start the idle TTL countdown. Safe to call from any thread or coroutine.

    The lock is held only for microseconds (cancel + create timer), so calling
    this from within an asyncio coroutine does not meaningfully block the loop.
    """
    global _ttl_timer
    import embedder as _emb
    if _MODEL_TTL <= 0 or _emb._FTS_ONLY:
        return
    with _ttl_lock:
        if _ttl_timer is not None:
            _ttl_timer.cancel()
        _ttl_timer = threading.Timer(_MODEL_TTL, _do_unload_model)
        _ttl_timer.daemon = True   # does not block process exit
        _ttl_timer.start()


def _do_unload_model() -> None:
    """Timer callback — unloads the model, then clears the timer handle."""
    global _ttl_timer
    import embedder
    try:
        embedder.unload_model()
        _logger.info("Embedding model unloaded (idle TTL expired)")
    finally:
        with _ttl_lock:
            _ttl_timer = None


@contextmanager
def _conn(load_vec: bool = True):
    from indexer import _load_sqlite_vec
    c = sqlite3.connect(str(DB_PATH))
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode = WAL")
    c.execute("PRAGMA busy_timeout = 5000")
    c.execute("PRAGMA foreign_keys = ON")
    if load_vec:
        _load_sqlite_vec(c)
    try:
        yield c
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()


# ---------------------------------------------------------------------------
# Analytics — persistent hit tracking and zero-result query log (SQLite)
# ---------------------------------------------------------------------------

def _ensure_analytics_tables() -> None:
    """Create doc_hits and failed_queries tables if they don't exist yet."""
    with _conn(load_vec=False) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS doc_hits (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_id  INTEGER REFERENCES documents(id) ON DELETE CASCADE,
                query   TEXT,
                source  TEXT,
                hit_at  TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS failed_queries (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                query      TEXT NOT NULL,
                source     TEXT,
                queried_at TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_dh_doc  ON doc_hits(doc_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_dh_time ON doc_hits(hit_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_fq_q    ON failed_queries(query)")
        try:
            conn.execute("ALTER TABLE failed_queries ADD COLUMN quality TEXT DEFAULT 'miss'")
        except sqlite3.OperationalError:
            pass  # column already exists
        try:
            conn.execute("ALTER TABLE doc_hits ADD COLUMN filepath TEXT")
        except sqlite3.OperationalError:
            pass  # column already exists
        # Backfill filepath for pre-fix rows so the re-link step in build_index can resolve them.
        conn.execute("""
            UPDATE doc_hits SET filepath = (
                SELECT d.filepath FROM documents d WHERE d.id = doc_hits.doc_id
            )
            WHERE doc_hits.filepath IS NULL AND doc_hits.doc_id IS NOT NULL
        """)
        try:
            conn.execute("ALTER TABLE documents ADD COLUMN verified_date TEXT DEFAULT NULL")
            # Backfill existing articles as verified today — they are trusted content
            _now = datetime.datetime.now(datetime.timezone.utc).isoformat()
            conn.execute("UPDATE documents SET verified_date = ? WHERE verified_date IS NULL", (_now,))
        except sqlite3.OperationalError:
            pass  # column already exists
        conn.execute(
            "INSERT OR IGNORE INTO meta (key, value) VALUES ('staleness_days', '180')"
        )
        conn.execute("""
            CREATE TABLE IF NOT EXISTS query_expansions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                query       TEXT    NOT NULL,
                variants    TEXT    NOT NULL DEFAULT '[]',
                latency_ms  INTEGER NOT NULL DEFAULT 0,
                expanded_at TEXT    NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_qe_time ON query_expansions(expanded_at)")
        try:
            conn.execute("ALTER TABLE doc_hits ADD COLUMN tool_name TEXT DEFAULT NULL")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_dh_tool ON doc_hits(tool_name)")
        except sqlite3.OperationalError:
            pass
        try:
            conn.execute("ALTER TABLE failed_queries ADD COLUMN tool_name TEXT DEFAULT NULL")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_fq_tool ON failed_queries(tool_name)")
        except sqlite3.OperationalError:
            pass
        conn.execute("INSERT OR IGNORE INTO meta(key, value) VALUES ('ctx_expansion_total', '0')")
        conn.execute("INSERT OR IGNORE INTO meta(key, value) VALUES ('ctx_expansion_hits', '0')")


def _increment_meta(conn, key: str) -> None:
    """Atomically increment an integer counter stored as TEXT in the meta table."""
    conn.execute("INSERT OR IGNORE INTO meta(key, value) VALUES(?, '0')", (key,))
    conn.execute(
        "UPDATE meta SET value = CAST(CAST(value AS INTEGER) + 1 AS TEXT) WHERE key = ?",
        (key,),
    )


def _read_meta_int(conn, key: str) -> int:
    """Read an integer counter from the meta table; return 0 if key absent."""
    row = conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
    return int(row["value"]) if row else 0


# ---------------------------------------------------------------------------
# Embed schema migration — handles existing DBs upgrading to v1.5.0
# ---------------------------------------------------------------------------

def _ensure_embed_schema() -> None:
    """Add embed_status column + embed_queue table to an existing DB (idempotent migration)."""
    with _conn(load_vec=False) as conn:
        # embed_status column on documents
        try:
            conn.execute(
                "ALTER TABLE documents ADD COLUMN embed_status TEXT NOT NULL DEFAULT 'pending' "
                "CHECK(embed_status IN ('pending','done','failed'))"
            )
        except sqlite3.OperationalError as e:
            msg = str(e).lower()
            if "duplicate column" not in msg and "no such table" not in msg:
                raise

        # Back-fill: mark already-embedded docs as done
        try:
            conn.execute("""
                UPDATE documents SET embed_status = 'done'
                WHERE id IN (
                    SELECT DISTINCT c.doc_id FROM chunks c
                    JOIN chunks_vec cv ON cv.chunk_id = c.id
                )
            """)
        except sqlite3.OperationalError:
            pass  # chunks_vec may not exist if sqlite-vec not installed

        # embed_queue table — UNIQUE(doc_id) prevents duplicate rows
        conn.execute("""
            CREATE TABLE IF NOT EXISTS embed_queue (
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
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_embed_queue_status "
            "ON embed_queue(status, priority, enqueued_at)"
        )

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

        # embed_error column on documents — persists failure message for UI display
        try:
            conn.execute("ALTER TABLE documents ADD COLUMN embed_error TEXT")
        except sqlite3.OperationalError as e:
            msg = str(e).lower()
            if "duplicate column" not in msg and "no such table" not in msg:
                raise


# ---------------------------------------------------------------------------
# Quality schema migration
# ---------------------------------------------------------------------------

def _ensure_quality_schema() -> None:
    """Add quality_score to documents + format_issues table (idempotent migration)."""
    with _conn(load_vec=False) as conn:
        try:
            conn.execute("ALTER TABLE documents ADD COLUMN quality_score INTEGER")
        except sqlite3.OperationalError as e:
            msg = str(e).lower()
            if "duplicate column" not in msg and "no such table" not in msg:
                raise

        conn.execute("""
            CREATE TABLE IF NOT EXISTS format_issues (
                id                 INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_id             INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                check_type         TEXT    NOT NULL,
                severity           TEXT    NOT NULL CHECK(severity IN ('error','warning','info')),
                issue_code         TEXT    NOT NULL,
                line_no            INTEGER,
                description        TEXT    NOT NULL,
                ollama_suggestion  TEXT,
                suggestion_applied BOOL    NOT NULL DEFAULT 0,
                dismissed          BOOL    NOT NULL DEFAULT 0,
                checked_at         TEXT    NOT NULL DEFAULT (datetime('now','utc')),
                dismissed_at       TEXT
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_format_issues_doc "
            "ON format_issues(doc_id, dismissed)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_format_issues_sev "
            "ON format_issues(severity, dismissed)"
        )
        conn.execute(
            "INSERT OR IGNORE INTO meta VALUES ('quality_threshold', '70')"
        )
        conn.execute(
            "INSERT OR IGNORE INTO meta VALUES ('sim_similar_threshold', ?)",
            (str(SIM_SIMILAR_DEFAULT),)
        )
        conn.execute(
            "INSERT OR IGNORE INTO meta VALUES ('sim_likely_duplicate_threshold', ?)",
            (str(SIM_LIKELY_DUPLICATE_DEFAULT),)
        )

        try:
            conn.execute("ALTER TABLE format_issues ADD COLUMN context_text TEXT")
        except sqlite3.OperationalError:
            pass  # column already exists

        conn.execute("""
            CREATE TABLE IF NOT EXISTS article_history (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_id         INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                changed_at     TEXT    NOT NULL DEFAULT (datetime('now','utc')),
                content_before TEXT    NOT NULL,
                content_after  TEXT    NOT NULL
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_article_history_doc "
            "ON article_history (doc_id, changed_at DESC)"
        )
        conn.execute("PRAGMA foreign_keys = ON")
        conn.commit()


# ---------------------------------------------------------------------------
# Content management schema migration (v2.0.0)
# ---------------------------------------------------------------------------

def _ensure_content_management_schema() -> None:
    """Add doc_embeddings virtual table, doc_similarities, folder_suggestions,
    and folder columns to documents. Idempotent migration."""
    import embedder
    embed_dim = embedder.MODEL_DIM
    vec0_available = False  # initialized here — avoids UnboundLocalError if an unexpected
                            # exception escapes the with-block before the try/else sets it

    # Step 1 — Create doc_embeddings virtual table (requires vec0 extension)
    with _conn(load_vec=True) as conn:
        # Dimension mismatch guard: if stored embed_dim differs from current model,
        # the existing table has the wrong slot width — drop it so it is recreated below.
        # On first install meta may not exist yet — guard with try/except.
        try:
            stored = conn.execute(
                "SELECT value FROM meta WHERE key = 'embed_dim'"
            ).fetchone()
        except sqlite3.OperationalError:
            stored = None  # meta not yet created — fresh install

        if stored and stored["value"] != str(embed_dim):
            conn.execute("DROP TABLE IF EXISTS doc_embeddings")

        try:
            conn.execute(
                f"CREATE VIRTUAL TABLE IF NOT EXISTS doc_embeddings "
                f"USING vec0(doc_id INTEGER PRIMARY KEY, embedding FLOAT[{embed_dim}])"
            )
        except sqlite3.OperationalError as e:
            _logger.warning(
                "doc_embeddings table creation failed (sqlite-vec not available?): %s", e
            )
            vec0_available = False
        else:
            vec0_available = True

    # Steps 2–6 — Normal SQLite DDL (no vec0 needed)
    # folder_suggestions, ALTER TABLE columns, and indexes proceed regardless of vec0 availability.
    # doc_similarities is gated: it is semantically tied to doc_embeddings and not useful without it.
    with _conn(load_vec=False) as conn:
        for col_ddl in [
            "ALTER TABLE documents ADD COLUMN folder TEXT",
            "ALTER TABLE documents ADD COLUMN folder_confidence FLOAT",
        ]:
            try:
                conn.execute(col_ddl)
            except sqlite3.OperationalError as e:
                if "duplicate column" not in str(e).lower():
                    raise

        if vec0_available:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS doc_similarities (
                  id             INTEGER PRIMARY KEY AUTOINCREMENT,
                  source_doc_id  INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                  similar_doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                  similarity     FLOAT NOT NULL,
                  detected_at    TEXT NOT NULL DEFAULT (datetime('now','utc')),
                  dismissed      BOOL NOT NULL DEFAULT 0,
                  dismissed_at   TEXT,
                  UNIQUE(source_doc_id, similar_doc_id),
                  CHECK(source_doc_id < similar_doc_id)
                )""")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS folder_suggestions (
              id               INTEGER PRIMARY KEY AUTOINCREMENT,
              doc_id           INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
              suggested_folder TEXT NOT NULL,
              confidence       FLOAT NOT NULL,
              reason           TEXT NOT NULL CHECK(reason IN ('filename_pattern','doc_type','ollama')),
              created_at       TEXT NOT NULL DEFAULT (datetime('now','utc')),
              applied          BOOL NOT NULL DEFAULT 0,
              applied_at       TEXT,
              UNIQUE(doc_id)
            )""")

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_documents_folder "
            "ON documents(folder) WHERE folder IS NOT NULL"
        )

        if vec0_available:
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_doc_sim_sim "
                "ON doc_similarities(similarity DESC) WHERE dismissed = 0"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_doc_sim_similar_doc "
                "ON doc_similarities(similar_doc_id)"
            )

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_folder_suggestions_applied "
            "ON folder_suggestions(applied, confidence DESC)"
        )


# ---------------------------------------------------------------------------
# Embed queue — crash recovery, worker, status helpers
# ---------------------------------------------------------------------------

def _recover_embed_queue(conn) -> None:
    """Reset 'running' rows left by an unclean shutdown. Called once at worker startup."""
    conn.execute(
        """UPDATE embed_queue SET status='pending', started_at=NULL, attempts=attempts+1
           WHERE status='running' AND attempts < ?""", (MAX_EMBED_ATTEMPTS,)
    )
    conn.execute(
        "UPDATE embed_queue SET status='failed' WHERE status='running' AND attempts >= ?",
        (MAX_EMBED_ATTEMPTS,)
    )
    # Sync documents.embed_status for rows just marked failed (mirrors _handle_embed_failure)
    conn.execute("""
        UPDATE documents SET embed_status='failed'
        WHERE id IN (SELECT doc_id FROM embed_queue WHERE status='failed')
    """)
    # Re-enqueue pending docs with no queue row (e.g. uploaded before queue table existed)
    conn.execute("""
        INSERT OR IGNORE INTO embed_queue (doc_id, chunks_count, priority)
        SELECT d.id, COUNT(c.id), 5
          FROM documents d JOIN chunks c ON c.doc_id = d.id
         WHERE d.embed_status = 'pending'
         GROUP BY d.id
    """)
    conn.commit()


def _handle_embed_failure(conn, queue_id: int, doc_id: int, prior_attempts: int,
                          exc: Exception) -> None:
    """Increment attempts; mark failed or reset to pending depending on retry count."""
    attempts = prior_attempts + 1
    new_status = "failed" if attempts >= MAX_EMBED_ATTEMPTS else "pending"
    conn.execute(
        "UPDATE embed_queue SET status=?, attempts=?, error=? WHERE id=?",
        (new_status, attempts, str(exc), queue_id)
    )
    if new_status == "failed":
        conn.execute(
            "UPDATE documents SET embed_status='failed', embed_error=? WHERE id=?",
            (str(exc), doc_id)
        )
    else:
        conn.execute("UPDATE documents SET embed_error=NULL WHERE id=?", (doc_id,))
    conn.commit()


def _fetch_and_embed_one() -> bool:
    """Atomically fetch one pending queue row, embed its chunks, and mark done.
    The entire fetch-mark-embed-done sequence runs in one thread with no await points
    (no TOCTOU race). Returns True if work was done, False if queue empty."""
    import embedder as _emb
    if _emb._FTS_ONLY:
        return False

    try:
        with _conn(load_vec=True) as conn:
            row = conn.execute(
                """SELECT id, doc_id, attempts FROM embed_queue
                   WHERE status = 'pending'
                   ORDER BY priority, enqueued_at LIMIT 1"""
            ).fetchone()
            if row is None:
                return False

            conn.execute(
                "UPDATE embed_queue SET status='running', started_at=datetime('now','utc') WHERE id=?",
                (row["id"],)
            )
            conn.commit()

            try:
                import numpy as np
                import sqlite_vec
                from embedder import embed_both

                chunks = conn.execute(
                    """SELECT c.id, c.chunk_text FROM chunks c
                       LEFT JOIN chunks_vec cv ON cv.chunk_id = c.id
                      WHERE c.doc_id = ? AND cv.chunk_id IS NULL""",
                    (row["doc_id"],)
                ).fetchall()

                if chunks:
                    _EMBED_BATCH = 12
                    for i in range(0, len(chunks), _EMBED_BATCH):
                        batch = chunks[i : i + _EMBED_BATCH]
                        batch_texts = [c["chunk_text"] for c in batch]
                        dense_vecs, sparse_weights = embed_both(batch_texts)
                        for chunk, vec, weights in zip(batch, dense_vecs, sparse_weights):
                            conn.execute(
                                "INSERT OR REPLACE INTO chunks_vec(chunk_id, embedding) VALUES (?, ?)",
                                (
                                    chunk["id"],
                                    sqlite_vec.serialize_float32(
                                        vec.astype(np.float32).tolist()
                                    ),
                                ),
                            )
                            for token, weight in weights.items():
                                conn.execute(
                                    "INSERT OR REPLACE INTO chunks_sparse_index"
                                    "(token, chunk_id, weight) VALUES (?, ?, ?)",
                                    (token, chunk["id"], float(weight)),
                                )

                conn.execute(
                    "UPDATE documents SET embed_status='done', embed_error=NULL WHERE id=?",
                    (row["doc_id"],)
                )
                conn.execute(
                    "UPDATE embed_queue SET status='done', completed_at=datetime('now','utc') WHERE id=?",
                    (row["id"],)
                )
                conn.commit()
                # NOTE: return True moved below — new blocks run after commit, outside inner try/except

            except Exception as exc:
                _logger.warning(f"Embed worker: failed doc_id={row['doc_id']}: {exc}")
                _handle_embed_failure(conn, row["id"], row["doc_id"], row["attempts"], exc)
                return True  # work was attempted

            # Both blocks below are outside the inner try/except.
            # Failures here do not re-mark an already-done doc as failed.

            # Compute mean-pooled doc embedding in a fresh connection.
            # The outer conn has committed — a second writer is safe in WAL mode.
            try:
                with _conn(load_vec=True) as embed_conn:
                    from similarity import _compute_doc_embedding
                    _compute_doc_embedding(row["doc_id"], embed_conn)
            except Exception as exc:
                _logger.warning(
                    f"Embed worker: doc_embedding failed doc_id={row['doc_id']}: {exc}"
                )

            # Spawn incremental similarity scan in a daemon thread.
            try:
                from similarity import _run_incremental_similarity_scan
                with _conn(load_vec=False) as _sim_conn:
                    _sim_threshold, _ = _get_sim_thresholds(_sim_conn)
                threading.Thread(
                    target=_run_incremental_similarity_scan,
                    args=(row["doc_id"], _conn, _logger, _sim_threshold),
                    daemon=True
                ).start()
            except Exception as exc:
                _logger.warning(
                    f"Embed worker: similarity scan spawn failed doc_id={row['doc_id']}: {exc}"
                )

            return True

    except sqlite3.OperationalError:
        return False  # embed_queue table not yet ready


def _get_embed_counts() -> dict:
    """Read embed_status counts from documents + running count from embed_queue."""
    with _conn(load_vec=False) as conn:
        rows = conn.execute(
            "SELECT embed_status, COUNT(*) as n FROM documents GROUP BY embed_status"
        ).fetchall()
        counts: dict = {"pending": 0, "done": 0, "failed": 0}
        for r in rows:
            if r["embed_status"] in counts:
                counts[r["embed_status"]] = r["n"]
        running = conn.execute(
            "SELECT COUNT(*) as n FROM embed_queue WHERE status='running'"
        ).fetchone()["n"]
        counts["running"] = running
        return counts


def _embedding_worker() -> None:
    """Runs in a daemon thread. Waits for schema readiness then drains embed_queue."""
    global _embed_worker_error
    try:
        # Wait for _run_initial_index to finish schema migration before touching embed_queue
        _embed_schema_ready.wait(120)

        # Crash recovery: reset any 'running' rows left by an unclean prior shutdown
        try:
            with _conn(load_vec=False) as conn:
                _recover_embed_queue(conn)
        except sqlite3.OperationalError:
            pass  # DB may not exist yet on first run

        while True:
            did_work = _fetch_and_embed_one()
            if not did_work:
                time.sleep(EMBED_WORKER_POLL_S)
    except Exception as exc:
        _embed_worker_error = str(exc)
        _logger.error(f"Embedding worker crashed: {exc}")


# ---------------------------------------------------------------------------
# Quality worker — helpers, background scan, format_issues persistence
# ---------------------------------------------------------------------------

def _extract_context(content: str, line_no: int, radius: int = 1) -> str:
    """Extract lines around line_no (1-based) from content."""
    lines = content.splitlines()
    start = max(0, line_no - 1 - radius)
    end = min(len(lines), line_no + radius)
    return "\n".join(lines[start:end])


def _save_format_issues(doc_id: int, issues: list, content: str = "") -> None:
    """Replace non-dismissed/non-applied format_issues for doc_id with fresh results."""
    with _conn(load_vec=False) as conn:
        conn.execute(
            "DELETE FROM format_issues "
            "WHERE doc_id = ? AND dismissed = 0 AND suggestion_applied = 0",
            (doc_id,)
        )
        rows = []
        for i in issues:
            ctx = _extract_context(content, i.line_no) if i.line_no and content else None
            rows.append((doc_id, i.check_type, i.severity, i.issue_code, i.line_no, i.description, ctx))
        conn.executemany(
            """INSERT INTO format_issues
               (doc_id, check_type, severity, issue_code, line_no, description, context_text)
               VALUES (?,?,?,?,?,?,?)""",
            rows,
        )
        conn.commit()


def _read_index_md_content() -> str:
    """Read docs/articles/INDEX.md, or '' if it doesn't exist.

    check_article()'s `not_in_index` ERROR check is gated on this being non-empty
    (format_checker.py:268) — any caller that skips this arg silently disables
    that check. Shared here so /staging/content's preview and
    _check_and_save_quality's real scan can't drift apart.
    """
    index_md_path = REPO_ROOT / "docs/articles/INDEX.md"
    return index_md_path.read_text(encoding="utf-8") if index_md_path.exists() else ""


def _check_and_save_quality(row: dict) -> dict | None:
    """Run Tiers A+B+C for one document row, persist score + issues, return quality dict."""
    try:
        from format_checker import check_article, compute_score, score_to_grade
        index_md_content = _read_index_md_content()
        issues = check_article(
            content=row["content"],
            doc_type=row["doc_type"],
            tags=row.get("tags"),
            filepath=row["filepath"],
            title=row.get("title", ""),
            date_added=row.get("date_added", ""),
            index_md_content=index_md_content,
            repo_root=str(REPO_ROOT),
        )
        score = compute_score(issues)
        _save_format_issues(row["id"], issues, content=row.get("content", ""))
        with _conn(load_vec=False) as conn:
            conn.execute(
                "UPDATE documents SET quality_score = ? WHERE id = ?",
                (score, row["id"])
            )
            conn.commit()
        errors   = sum(1 for i in issues if i.severity == "error")
        warnings = sum(1 for i in issues if i.severity == "warning")
        infos    = sum(1 for i in issues if i.severity == "info")
        return {"score": score, "grade": score_to_grade(score),
                "errors": errors, "warnings": warnings, "infos": infos}
    except Exception as exc:
        _logger.warning(f"Quality check failed for doc_id={row.get('id')}: {exc}")
        return None


def _get_quality_summary() -> dict:
    """Return quality summary counts from the DB."""
    with _conn(load_vec=False) as conn:
        threshold_row = conn.execute(
            "SELECT value FROM meta WHERE key='quality_threshold'"
        ).fetchone()
        threshold = int(threshold_row["value"]) if threshold_row else 70

        total_docs = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        below_count = conn.execute(
            "SELECT COUNT(*) FROM documents "
            "WHERE quality_score IS NOT NULL AND quality_score < ?",
            (threshold,)
        ).fetchone()[0]
        unscanned_count = conn.execute(
            "SELECT COUNT(*) FROM documents WHERE quality_score IS NULL"
        ).fetchone()[0]
        avg_row = conn.execute(
            "SELECT AVG(quality_score) FROM documents WHERE quality_score IS NOT NULL"
        ).fetchone()
        avg_score = round(avg_row[0], 1) if avg_row[0] is not None else None

        issue_counts = {"error": 0, "warning": 0, "info": 0}
        for row in conn.execute(
            "SELECT severity, COUNT(*) as cnt FROM format_issues "
            "WHERE dismissed = 0 GROUP BY severity"
        ).fetchall():
            issue_counts[row["severity"]] = row["cnt"]

        staleness_row = conn.execute(
            "SELECT value FROM meta WHERE key='staleness_days'"
        ).fetchone()
        staleness_days = int(staleness_row["value"]) if staleness_row else 180
        cutoff = (
            datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=staleness_days)
        ).isoformat()
        try:
            stale_count = conn.execute(
                "SELECT COUNT(*) FROM documents "
                "WHERE verified_date IS NOT NULL AND verified_date < ?",
                (cutoff,),
            ).fetchone()[0]
            unverified_count = conn.execute(
                "SELECT COUNT(*) FROM documents WHERE verified_date IS NULL"
            ).fetchone()[0]
        except sqlite3.OperationalError:
            stale_count = 0
            unverified_count = 0

    return {
        "threshold": threshold,
        "below_count": below_count,
        "total_docs": total_docs,
        "avg_score": avg_score,
        "unscanned_count": unscanned_count,
        "scanning": _QUALITY_SCAN_RUNNING,
        "error_count": issue_counts["error"],
        "warning_count": issue_counts["warning"],
        "info_count": issue_counts["info"],
        "scan_current": _QUALITY_SCAN_PROGRESS["current"],
        "scan_total": _QUALITY_SCAN_PROGRESS["total"],
        "stale_count": stale_count,
        "unverified_count": unverified_count,
        "staleness_days": staleness_days,
    }


def _get_sim_thresholds(conn) -> tuple:
    """Return (sim_similar, sim_likely_duplicate) from meta, with defaults."""
    rows = {r["key"]: r["value"] for r in conn.execute(
        "SELECT key, value FROM meta WHERE key IN "
        "('sim_similar_threshold','sim_likely_duplicate_threshold')"
    ).fetchall()}
    try:
        sim = float(rows.get("sim_similar_threshold", SIM_SIMILAR_DEFAULT))
    except (ValueError, TypeError):
        sim = SIM_SIMILAR_DEFAULT
    try:
        dup = float(rows.get("sim_likely_duplicate_threshold", SIM_LIKELY_DUPLICATE_DEFAULT))
    except (ValueError, TypeError):
        dup = SIM_LIKELY_DUPLICATE_DEFAULT
    return sim, dup


def _quality_scan_unscored() -> None:
    """Background daemon: check all docs with quality_score IS NULL at startup."""
    _quality_schema_ready.wait(120)
    try:
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT id, filepath, filename, title, content, doc_type, "
                "tags, date_added FROM documents WHERE quality_score IS NULL"
            ).fetchall()
        for row in [dict(r) for r in rows]:
            _check_and_save_quality(row)
    except Exception as exc:
        _logger.warning(f"Startup quality scan failed: {exc}")


def _quality_scan_all_worker(below_only: bool = False) -> None:
    """Background worker for /quality-check-all (and /quality-check-below-threshold)."""
    global _QUALITY_SCAN_RUNNING, _QUALITY_SCAN_LAST_RESULTS, _QUALITY_SCAN_RAN_AT
    try:
        with _conn(load_vec=False) as conn:
            if below_only:
                threshold_row = conn.execute(
                    "SELECT value FROM meta WHERE key='quality_threshold'"
                ).fetchone()
                threshold = int(threshold_row["value"] if threshold_row else 70)
                rows = conn.execute(
                    "SELECT id, filepath, filename, title, content, doc_type, "
                    "tags, date_added, quality_score FROM documents "
                    "WHERE quality_score IS NULL OR quality_score < ?",
                    (threshold,)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT id, filepath, filename, title, content, doc_type, "
                    "tags, date_added, quality_score FROM documents"
                ).fetchall()
        rows = [dict(r) for r in rows]
        _QUALITY_SCAN_PROGRESS["total"] = len(rows)
        _QUALITY_SCAN_PROGRESS["current"] = 0
        results = []
        for i, row in enumerate(rows):
            score_before = row.get("quality_score")
            quality = _check_and_save_quality(row)
            score_after = quality.get("score") if quality else score_before
            results.append({
                "doc_id": row["id"],
                "title": row["title"],
                "score_before": score_before,
                "score_after": score_after,
                "changed": score_before != score_after,
            })
            _QUALITY_SCAN_PROGRESS["current"] = i + 1
        _QUALITY_SCAN_LAST_RESULTS = results
        _QUALITY_SCAN_RAN_AT = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception as exc:
        _logger.warning(f"Quality scan-all failed: {exc}")
    finally:
        _QUALITY_SCAN_PROGRESS.update({"current": 0, "total": 0})  # reset before clearing flag
        with _quality_scan_lock:
            _QUALITY_SCAN_RUNNING = False
        _logger.info("Quality scan-all complete")


def _auto_format_all_worker() -> None:
    """Background worker for /auto-format-all: apply mdformat to .md docs below threshold."""
    global _AUTO_FORMAT_RUNNING, _AUTO_FORMAT_LAST_RESULTS, _AUTO_FORMAT_RAN_AT
    try:
        import mdformat  # type: ignore[import]
    except ImportError:
        _logger.warning("auto-format-all: mdformat not installed — worker exiting")
        with _auto_format_lock:
            _AUTO_FORMAT_RUNNING = False
        return
    try:
        with _conn(load_vec=False) as conn:
            threshold_row = conn.execute(
                "SELECT value FROM meta WHERE key='quality_threshold'"
            ).fetchone()
            threshold = int(threshold_row["value"] if threshold_row else 70)
            rows = conn.execute(
                "SELECT id, filepath, filename, title, content, doc_type, "
                "tags, date_added, quality_score FROM documents "
                "WHERE LOWER(filepath) LIKE '%.md' "
                "AND filepath NOT LIKE '_uploaded/%' "
                "AND (quality_score IS NULL OR quality_score < ?)",
                (threshold,)
            ).fetchall()
        rows = [dict(r) for r in rows]
        _AUTO_FORMAT_PROGRESS["total"] = len(rows)
        _AUTO_FORMAT_PROGRESS["current"] = 0
        reformatted = []
        for i, row in enumerate(rows):
            content = row["content"] or ""
            try:
                formatted = mdformat.text(content, extensions=["gfm"], options={"wrap": "keep"})
            except Exception as exc:
                _logger.debug(f"auto-format-all: mdformat skipped '{row['filepath']}': {exc}")
                _AUTO_FORMAT_PROGRESS["current"] = i + 1
                continue
            if formatted == content:
                _AUTO_FORMAT_PROGRESS["current"] = i + 1
                continue
            resolved = (REPO_ROOT / row["filepath"]).resolve()
            if not resolved.is_relative_to(REPO_ROOT.resolve()):
                _AUTO_FORMAT_PROGRESS["current"] = i + 1
                continue
            try:
                resolved.write_text(formatted, encoding="utf-8")
            except Exception as exc:
                _logger.warning(f"auto-format-all: write failed '{row['filepath']}': {exc}")
                _AUTO_FORMAT_PROGRESS["current"] = i + 1
                continue
            with _conn(load_vec=False) as conn:
                conn.execute("UPDATE documents SET content = ? WHERE id = ?", (formatted, row["id"]))
                conn.commit()
            row["content"] = formatted
            _check_and_save_quality(row)
            reformatted.append({
                "doc_id": row["id"],
                "title": row["title"],
                "filepath": row["filepath"],
            })
            _AUTO_FORMAT_PROGRESS["current"] = i + 1
        _AUTO_FORMAT_LAST_RESULTS = reformatted
        _AUTO_FORMAT_RAN_AT = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        _logger.info(f"auto-format-all complete — {len(reformatted)} document(s) reformatted")
    except Exception as exc:
        _logger.warning(f"auto-format-all failed: {exc}")
    finally:
        _AUTO_FORMAT_PROGRESS.update({"current": 0, "total": 0})  # reset before clearing flag
        with _auto_format_lock:
            _AUTO_FORMAT_RUNNING = False


def _ensure_topic_cards_table() -> None:
    """Create topic_cards table if absent — additive migration, safe to call on any DB version."""
    with _conn(load_vec=False) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS topic_cards (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                display_name TEXT NOT NULL,
                tool_name    TEXT NOT NULL UNIQUE,
                description  TEXT NOT NULL,
                filter_types TEXT,
                filter_tags  TEXT,
                filter_path  TEXT,
                created_at   TEXT DEFAULT (datetime('now')),
                updated_at   TEXT DEFAULT (datetime('now'))
            )
        """)


def _db_get_cards() -> list[dict]:
    try:
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT * FROM topic_cards ORDER BY display_name"
            ).fetchall()
            return [dict(r) for r in rows]
    except Exception:
        return []


# Canonical doc_type values. Used by GET /doc-types fallback and migrations.
_FALLBACK_DOC_TYPES = [
    "al", "csharp", "dev_tool", "guide", "instruction",
    "knowledge", "maui", "pattern", "python", "teachable_moment",
]

# Articles below this confidence are flagged "needs_review" in folder suggestions.
CLASSIFY_NEEDS_REVIEW_THRESHOLD = 0.6

# Four language card tool_names whose tag filters were always broken (no articles have **Tags**: frontmatter)
_STALE_CARD_TOOL_NAMES = ("al_language", "python", "csharp_dotnet", "maui")


def _seed_default_cards() -> None:
    """Insert DEFAULT_TOPIC_CARDS on first run (guarded by 'cards_seeded' meta flag).
    Check and insert happen in one connection to avoid the read-then-write race
    between the main thread and the background index thread.
    """
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'cards_seeded'"
            ).fetchone()
            if row:
                return
            for card in DEFAULT_TOPIC_CARDS:
                conn.execute(
                    "INSERT OR IGNORE INTO topic_cards "
                    "(display_name, tool_name, description, filter_types, filter_tags, filter_path)"
                    " VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        card["display_name"], card["tool_name"], card["description"],
                        card["filter_types"], card.get("filter_tags"), card["filter_path"],
                    ),
                )
            conn.execute("INSERT OR IGNORE INTO meta VALUES ('cards_seeded', '1')")
            _logger.info(f"Seeded {len(DEFAULT_TOPIC_CARDS)} default topic cards")
    except Exception as exc:
        _logger.warning(f"Could not seed default cards: {exc}")


def _migrate_card_filters() -> None:
    """One-time migration: clear tag filters from language cards.
    Uses filter_tags IS NOT NULL scoped by tool_name — clears any tag filter on these
    four cards regardless of value, preserving user customisations on all other cards.
    On a fresh install DEFAULT_TOPIC_CARDS already has filter_tags=None, so rowcount=0 and
    the function is a harmless no-op that still writes the guard key."""
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute("SELECT value FROM meta WHERE key='cards_filters_migrated_v1'").fetchone():
                return
            updated = 0
            for tool_name in _STALE_CARD_TOOL_NAMES:
                cur = conn.execute(
                    "UPDATE topic_cards SET filter_tags=NULL WHERE tool_name=? AND filter_tags IS NOT NULL",
                    (tool_name,),
                )
                updated += cur.rowcount
            conn.execute("INSERT OR IGNORE INTO meta VALUES ('cards_filters_migrated_v1','1')")
            _logger.info(f"Migrated language card filters: {updated} row(s) updated")
    except Exception as exc:
        _logger.warning(f"Card filter migration failed: {exc}")


def _migrate_language_card_filters() -> None:
    """Update language card filter_types and filter_tags for existing installs."""
    meta_key = 'migration_language_card_filters_v2'
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute("SELECT value FROM meta WHERE key=?", (meta_key,)).fetchone():
                return
            for card in DEFAULT_TOPIC_CARDS:
                if card.get("filter_tags") is None:
                    continue
                conn.execute(
                    """UPDATE topic_cards
                       SET filter_types=?, filter_tags=?
                       WHERE tool_name=? AND filter_types IS NULL""",
                    (card.get("filter_types"), card.get("filter_tags"), card["tool_name"]),
                )
            conn.execute("INSERT OR IGNORE INTO meta VALUES (?, '1')", (meta_key,))
            _logger.info("Language card filter_types and filter_tags updated")
    except Exception as exc:
        _logger.warning(f"Language card filters migration failed: {exc}")


def _migrate_folder_suggestions_doctype() -> None:
    """Add doc_type_suggestion column to folder_suggestions if absent."""
    meta_key = 'migration_folder_suggestions_doctype_v1'
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute("SELECT value FROM meta WHERE key=?", (meta_key,)).fetchone():
                return
            conn.execute(
                "ALTER TABLE folder_suggestions ADD COLUMN doc_type_suggestion TEXT"
            )
            conn.execute("INSERT OR IGNORE INTO meta VALUES (?, '1')", (meta_key,))
            _logger.info("Added doc_type_suggestion column to folder_suggestions")
    except Exception as exc:
        _logger.warning(f"folder_suggestions doctype migration failed: {exc}")


def _migrate_structured_description_v1() -> None:
    """One-time migration: add when_to_use/when_not_to_use columns and populate from description."""
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute("SELECT value FROM meta WHERE key='cards_structured_desc_v1'").fetchone():
                return
            for col in ("when_to_use TEXT", "when_not_to_use TEXT"):
                try:
                    conn.execute(f"ALTER TABLE topic_cards ADD COLUMN {col}")
                except Exception:
                    pass
            cur = conn.execute(
                "UPDATE topic_cards SET when_to_use=description WHERE when_to_use IS NULL"
            )
            conn.execute("INSERT OR IGNORE INTO meta VALUES ('cards_structured_desc_v1','1')")
            _logger.info(f"Migrated cards to structured description fields: {cur.rowcount} row(s)")
    except Exception as exc:
        _logger.warning(f"Structured description migration failed: {exc}")


# Byte-exact copy of the pre-v2.49.35 default card when_to_use/description strings (identical
# per card). Used ONLY as an equality guard so the re-author migration overwrites a card just
# when it still holds the old shipped default — never a user-customized card. New text is pulled
# live from DEFAULT_TOPIC_CARDS (single source of truth), so only the OLD side is frozen here.
_CARD_REAUTHOR_OLD_V1: dict[str, str] = {
    "al_language": (
        "Use for AL/Business Central development: codeunit architecture, table/page extensions, "
        "permission sets, event subscribers, AL error handling, BC API integration, "
        "AL performance, XLIFF localization, and BC deployment patterns."
    ),
    "python": (
        "Use for Python development: async/await patterns, type hints, dataclasses, pytest, "
        "decorators, context managers, packaging, and Python 3.12–3.16 features. "
        "Use for Python syntax, standard library, tooling (pip/venv/uv), or Python-specific patterns."
    ),
    "csharp_dotnet": (
        "Use for C# and .NET development: async/await Task patterns, LINQ, dependency injection, "
        "Entity Framework, records, nullable reference types, and .NET 8/9 features. "
        "Use for C# language questions, .NET runtime, ASP.NET Core, or general .NET architecture."
    ),
    "maui": (
        "Use for .NET MAUI mobile/desktop UI development: MVVM patterns, Shell navigation, "
        "platform-specific bindings, ContentPage layouts, CollectionView, data binding, "
        "Xamarin.Forms migration, and cross-platform UI design."
    ),
    "dev_tools": (
        "Use when configuring MCP servers, Claude Code tools, Copilot integrations, "
        "or setting up development tooling. Covers MCP server guides and tooling documentation."
    ),
    "teachable_moments": (
        "Use to recall a specific TM number or find lessons about error types, "
        "patterns to avoid, or hard-won conventions from real development incidents."
    ),
}


def _migrate_reauthor_default_cards_v1() -> None:
    """One-time: refresh the 6 default topic cards to action-triggered when_to_use/description.
    Overwrites a card ONLY when its stored when_to_use still equals the old shipped default
    (see _CARD_REAUTHOR_OLD_V1) — so any user-customized card is preserved untouched. The new
    text is read live from DEFAULT_TOPIC_CARDS to avoid a duplicated-string drift. On a fresh DB
    the cards are already seeded with the new text, so no row matches the old string and this is a
    no-op. Runs after _migrate_structured_description_v1 so when_to_use is never NULL here."""
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute("SELECT value FROM meta WHERE key='migration_reauthor_cards_v1'").fetchone():
                return
            new_by_tool = {c["tool_name"]: c for c in DEFAULT_TOPIC_CARDS}
            updated = 0
            for tool_name, old_text in _CARD_REAUTHOR_OLD_V1.items():
                card = new_by_tool.get(tool_name)
                if not card:
                    continue
                cur = conn.execute(
                    "UPDATE topic_cards SET when_to_use=?, description=? "
                    "WHERE tool_name=? AND when_to_use=?",
                    (card["when_to_use"], card["description"], tool_name, old_text),
                )
                updated += cur.rowcount
            conn.execute("INSERT OR IGNORE INTO meta VALUES ('migration_reauthor_cards_v1','1')")
            _logger.info(f"Re-authored default topic cards: {updated} row(s) updated")
    except Exception as exc:
        _logger.warning(f"Card re-author migration failed: {exc}")


def _migrate_dev_tools_path_v1() -> None:
    """One-time migration: clear incorrect docs/articles/tools/ path filter from dev_tools card.
    Articles live in docs/knowledge/knowledge/; the path filter was causing NO_MATCH on every query."""
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute("SELECT value FROM meta WHERE key='migration_dev_tools_path_v1'").fetchone():
                return
            conn.execute(
                "UPDATE topic_cards SET filter_path=NULL"
                " WHERE tool_name='dev_tools' AND filter_path='docs/articles/tools/'"
            )
            conn.execute("INSERT OR IGNORE INTO meta VALUES ('migration_dev_tools_path_v1','1')")
            _logger.info("Migrated dev_tools card: cleared stale path filter")
    except Exception as exc:
        _logger.warning(f"dev_tools path migration failed: {exc}")


_DOC_TYPE_FIELD_RE_SRV = re.compile(r'^\*\*Doc Type\*\*\s*:', re.MULTILINE)
_CATEGORY_FIELD_RE_SRV = re.compile(r'^(\*\*Category\*\*\s*:.+)$', re.MULTILINE)

_DOCTYPE_TO_LABEL_SRV: dict[str, str] = {
    "al":                "AL Language",
    "csharp":            "C# / .NET",
    "maui":              "MAUI",
    "python":            "Python",
    "dev_tool":          "Dev Tools & MCP",
    "teachable_moment":  "Teachable Moment",
    "instruction":       "Instruction",
    "pattern":           "Pattern",
    "knowledge":         "Knowledge",
    "guide":             "Guide",
}

_LABEL_TO_DOCTYPE_SRV: dict[str, str] = {
    "AL Language": "al", "C# / .NET": "csharp", "MAUI": "maui",
    "Python": "python", "Dev Tools & MCP": "dev_tool",
    "Teachable Moment": "teachable_moment", "Instruction": "instruction",
    "Pattern": "pattern", "Knowledge": "knowledge", "Guide": "guide",
}


def _inject_doc_type_field(raw: str, label: str) -> str:
    """Insert **Doc Type**: <label> into article header. Returns raw unchanged if field already present.

    Injection priority:
    1. Guard — field already present → no-op
    2. Has **Category**: line → insert on the next line
    3. Starts with --- frontmatter → insert after the opening --- line
    4. Fallback → insert after first blank line
    """
    if _DOC_TYPE_FIELD_RE_SRV.search(raw):
        return raw
    new_field = f"**Doc Type**: {label}"
    if _CATEGORY_FIELD_RE_SRV.search(raw):
        return _CATEGORY_FIELD_RE_SRV.sub(r'\1\n' + new_field, raw, count=1)
    if raw.startswith('---\n'):
        return raw.replace('---\n', f'---\n{new_field}\n', 1)
    return raw.replace('\n\n', f'\n{new_field}\n\n', 1)


def _trigger_reindex() -> None:
    """Spawn a background thread to rebuild the index. No-op if the index lock is busy."""
    def _do_reindex():
        global _last_build_time, _reindex_count, _error_count
        if not _index_lock.acquire(blocking=False):
            _logger.info("Reindex deferred — index lock busy; will apply on next scheduled reindex")
            return
        try:
            from indexer import build_index
            build_index(REPO_ROOT, DB_PATH, progress_cb=_set_progress, **_build_index_kwargs())
            _last_build_time = datetime.datetime.now()
            _reindex_count += 1
        except Exception as exc:
            _error_count += 1
            _logger.error(f"Background reindex failed: {exc}")
        finally:
            _set_progress("", 0, 0, "")
            _index_lock.release()
            import embedder as _emb
            _emb.unload_model()

    threading.Thread(target=_do_reindex, daemon=True, name="doctype-migrate-reindex").start()


def _migrate_doctype_to_file() -> None:
    """One-time migration: write **Doc Type**: <label> into article files that don't have it yet."""
    try:
        with _conn(load_vec=False) as conn:
            if conn.execute("SELECT value FROM meta WHERE key='migration_doctype_in_file_v1'").fetchone():
                return
            rows = conn.execute("SELECT filepath, doc_type FROM documents").fetchall()
    except Exception as exc:
        _logger.warning(f"doctype_in_file migration: could not read DB — {exc}")
        return

    updated: list[str] = []
    for row in rows:
        try:
            path = REPO_ROOT / row["filepath"]
            if not path.exists():
                continue
            raw = path.read_text(encoding="utf-8", errors="replace")
            label = _DOCTYPE_TO_LABEL_SRV.get(row["doc_type"], "Knowledge")
            new_raw = _inject_doc_type_field(raw, label)
            if new_raw is raw:
                continue
            path.write_text(new_raw, encoding="utf-8")
            updated.append(row["filepath"])
        except Exception as exc:
            _logger.warning(f"doctype_in_file migration: could not update {row['filepath']} — {exc}")

    try:
        with _conn(load_vec=False) as conn:
            conn.execute("INSERT OR IGNORE INTO meta VALUES ('migration_doctype_in_file_v1','1')")
    except Exception as exc:
        _logger.warning(f"doctype_in_file migration: could not set meta key — {exc}")
        return

    if updated:
        _logger.info(f"migration_doctype_in_file_v1: wrote **Doc Type** to {len(updated)} articles")
        _trigger_reindex()
    else:
        _logger.info("migration_doctype_in_file_v1: all articles already have **Doc Type** field")


def _record_hits(filepaths: list[str], query: str | None, source: str, tool_name: str | None = None) -> None:
    """Record which documents were surfaced. Fire-and-forget — errors are logged, not raised."""
    if not filepaths:
        return
    try:
        now = datetime.datetime.now().isoformat(timespec="seconds")
        placeholders = ",".join("?" * len(filepaths))
        with _conn(load_vec=False) as conn:
            id_rows = conn.execute(
                f"SELECT id, filepath FROM documents WHERE filepath IN ({placeholders})",
                filepaths,
            ).fetchall()
            for r in id_rows:
                conn.execute(
                    "INSERT INTO doc_hits (doc_id, filepath, query, source, hit_at, tool_name) VALUES (?, ?, ?, ?, ?, ?)",
                    (r["id"], r["filepath"], query, source, now, tool_name),
                )
    except Exception as exc:
        _logger.warning(f"Analytics: could not record hit: {exc}")


def _record_miss(query: str, source: str, quality: str = "miss", tool_name: str | None = None) -> None:
    """Record a query that returned no useful results (quality='miss') or only semantic hits (quality='semantic_only')."""
    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT INTO failed_queries (query, source, queried_at, quality, tool_name) VALUES (?, ?, ?, ?, ?)",
                (query, source, datetime.datetime.now().isoformat(timespec="seconds"), quality, tool_name),
            )
    except Exception as exc:
        _logger.warning(f"Analytics: could not record miss: {exc}")


def _record_expansion(query: str, variants: list[str], latency_ms: int) -> None:
    """Record a query expansion attempt. variants=[] means timed out or Ollama unavailable."""
    try:
        ts = datetime.datetime.now().isoformat(timespec="seconds")
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT INTO query_expansions (query, variants, latency_ms, expanded_at) VALUES (?,?,?,?)",
                (query, json.dumps(variants), latency_ms, ts),
            )
    except Exception as exc:
        _logger.debug(f"_record_expansion: {exc}")


_MAX_CONTENT_CHARS = 40_000


def _truncate(content: str, filepath: str) -> str:
    if len(content) <= _MAX_CONTENT_CHARS:
        return content
    return (
        content[:_MAX_CONTENT_CHARS]
        + f"\n\n---\n_Content truncated ({len(content):,} chars total). "
        f"Use `search_knowledge()` with a targeted query for excerpts from `{filepath}`._"
    )


_QUERY_STOPWORDS = frozenset({
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "as", "is", "are", "was", "were", "be",
    "been", "being", "have", "has", "had", "do", "does", "did", "will",
    "would", "could", "should", "may", "might", "shall", "can", "how",
    "what", "when", "where", "why", "who", "which", "that", "this",
    "these", "those", "it", "its", "not", "no", "nor", "so", "use",
    "used", "using", "work", "works",
    # Corpus-specific: near-zero IDF in this domain KB; keeping them dilutes specificity.
    # "guide"/"pattern" excluded — users search by article type ("singleton pattern" etc.)
    # "al" excluded — critical AL language queries must not be stripped in an AL-focused KB
    "language", "bc", "microsoft", "development",
})


def _sanitize_fts_query(query: str) -> str:
    """Convert a user query to a safe FTS5 MATCH expression."""
    # Pass boolean/quoted queries through unchanged — stopword stripping would produce
    # invalid FTS5 (e.g. "AL Language AND Interfaces" → "AND Interfaces" after stripping).
    if re.search(r'\b(?:AND|OR|NOT)\b', query.upper()):
        return query
    quote_count = query.count('"')
    if quote_count > 0:
        if quote_count % 2 == 0:
            return query
        query = query.replace('"', '')
    # Strip domain stopwords for plain (non-boolean, non-quoted) queries only
    tokens = query.split()
    filtered = [t for t in tokens if t.lower() not in _QUERY_STOPWORDS]
    if filtered:
        query = " ".join(filtered)
    return re.sub(r'[.:()\[\]{}!^+*]+', ' ', query).strip()


def _keyword_fallback(
    query: str,
    conn: sqlite3.Connection,
    doc_types: list[str] | None = None,
) -> list:
    """LIKE-based fallback when FTS5 + semantic both return nothing."""
    raw = re.split(r'[\s.,:;!?()\[\]{}]+', query.lower())
    terms = [t for t in raw if t and len(t) > 2 and t not in _QUERY_STOPWORDS]
    if not terms:
        terms = [t for t in raw if t and len(t) > 1]
    if not terms:
        return []

    type_clause = ""
    type_params: list = []
    if doc_types:
        placeholders = ",".join("?" * len(doc_types))
        type_clause = f"AND doc_type IN ({placeholders})"
        type_params = list(doc_types)

    conds = " OR ".join(
        ["(LOWER(title) LIKE ? ESCAPE '\\' OR LOWER(tags) LIKE ? ESCAPE '\\'"
         " OR LOWER(content) LIKE ? ESCAPE '\\')"] * len(terms)
    )
    like_params: list = []
    for t in terms:
        safe = t.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        like = f"%{safe}%"
        like_params.extend([like, like, like])

    return conn.execute(
        f"""
        SELECT id AS doc_id, title, filepath, doc_type, category, tags,
               SUBSTR(content, 1, 300) AS excerpt
        FROM documents
        WHERE ({conds})
        {type_clause}
        ORDER BY title
        LIMIT 10
        """,
        like_params + type_params,
    ).fetchall()


def _fts_search(
    safe_query: str,
    conn: sqlite3.Connection,
    limit: int = 30,
    doc_types: list[str] | None = None,
) -> list:
    """Return up to `limit` chunks from chunks_fts ranked by BM25."""
    if not safe_query:
        return []
    type_clause = ""
    type_params: list = []
    if doc_types:
        placeholders = ",".join("?" * len(doc_types))
        type_clause = f"AND d.doc_type IN ({placeholders})"
        type_params = list(doc_types)

    try:
        return conn.execute(
            f"""
            SELECT c.id AS chunk_id, d.id AS doc_id, c.ordinal, c.heading_path, c.chunk_text,
                   d.title, d.filepath, d.doc_type, d.category, d.tags,
                   snippet(chunks_fts, 1, '**', '**', '…', 30) AS excerpt
            FROM chunks_fts
            JOIN chunks c ON chunks_fts.rowid = c.id
            JOIN documents d ON c.doc_id = d.id
            WHERE chunks_fts MATCH ?
            {type_clause}
            ORDER BY chunks_fts.rank
            LIMIT {limit}
            """,
            (safe_query, *type_params),
        ).fetchall()
    except sqlite3.OperationalError:
        return []


def _semantic_search(
    query: str,
    conn: sqlite3.Connection,
    k: int = 30,
    doc_types: list[str] | None = None,
) -> list:
    """Return up to k chunks ranked by vector similarity via sqlite-vec."""
    try:
        from embedder import embed_one
    except ImportError:
        return []

    try:
        import sqlite_vec
        from embedder import embed_one_query
        qvec = embed_one_query(query)
        _schedule_model_unload()   # reset idle TTL — model was just used
        qvec_bytes = sqlite_vec.serialize_float32(qvec.tolist())
    except Exception:
        return []

    # sqlite-vec's virtual-table WHERE only supports MATCH and k=; apply doc_type
    # filter in Python after fetching so the extra AND predicate doesn't cause
    # an OperationalError or get silently ignored by the query planner.
    fetch_k = k if not doc_types else k * 4
    try:
        rows = conn.execute(
            """
            SELECT cv.chunk_id, cv.distance,
                   d.id AS doc_id, c.ordinal, c.heading_path, c.chunk_text,
                   d.title, d.filepath, d.doc_type, d.category, d.tags
            FROM chunks_vec cv
            JOIN chunks c ON cv.chunk_id = c.id
            JOIN documents d ON c.doc_id = d.id
            WHERE cv.embedding MATCH ? AND k = ?
            ORDER BY cv.distance
            """,
            (qvec_bytes, fetch_k),
        ).fetchall()
    except sqlite3.OperationalError:
        return []

    if doc_types:
        rows = [r for r in rows if r["doc_type"] in doc_types]
    return rows[:k]


def _sparse_search(
    query: str,
    conn: sqlite3.Connection,
    k: int = 30,
    doc_types: list[str] | None = None,
) -> list:
    """Return up to k chunks ranked by sparse lexical similarity (BGE-M3 lexical weights)."""
    from collections import defaultdict
    from embedder import embed_sparse_one

    try:
        q_weights = embed_sparse_one(query)
        _schedule_model_unload()
    except Exception:
        return []

    if not q_weights:
        return []

    # Prune near-zero query token weights — common tokens get near-zero weight from BGE-M3
    _SPARSE_WEIGHT_THRESHOLD = 0.01
    q_weights = {t: w for t, w in q_weights.items() if w >= _SPARSE_WEIGHT_THRESHOLD}
    if not q_weights:
        return []

    fetch_k = k * 4 if doc_types else k

    # Build CASE WHEN for SQL-side weighted scoring
    cases = " ".join("WHEN ? THEN ?" for _ in q_weights)
    weight_params: list = []
    for t, w in q_weights.items():
        weight_params.extend([t, float(w)])
    tokens = list(q_weights.keys())
    placeholders = ",".join("?" * len(tokens))

    try:
        rows = conn.execute(
            f"""
            SELECT
                csi.chunk_id,
                SUM(csi.weight * CASE csi.token {cases} ELSE 0.0 END) AS score,
                c.heading_path, c.chunk_text,
                d.id AS doc_id, d.title, d.filepath, d.doc_type, d.category, d.tags
            FROM chunks_sparse_index csi
            JOIN chunks c ON csi.chunk_id = c.id
            JOIN documents d ON c.doc_id = d.id
            WHERE csi.token IN ({placeholders})
            GROUP BY csi.chunk_id, c.heading_path, c.chunk_text,
                     d.id, d.title, d.filepath, d.doc_type, d.category, d.tags
            ORDER BY score DESC
            LIMIT ?
            """,
            weight_params + tokens + [fetch_k],
        ).fetchall()
    except sqlite3.OperationalError:
        return []

    result = [dict(row) for row in rows]
    if doc_types:
        result = [r for r in result if r["doc_type"] in doc_types]
    return result[:k]


def _rrf_accumulate(result_sets: list, rrf_k: int = 60) -> list[tuple[int, float]]:
    """Accumulate RRF scores across N result sets.
    Returns list of (chunk_id, score) sorted by score descending.
    Does NOT store rows — callers handle row precedence themselves."""
    scores: dict[int, float] = {}
    for result_list in result_sets:
        for rank, row in enumerate(result_list):
            cid = row["chunk_id"]
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (rrf_k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


def _rrf_fuse(
    fts_rows: list,
    sem_rows: list,
    sparse_rows: list | None = None,
    rrf_k: int = 60,
    top_k: int = 10,
) -> list[tuple[float, object]]:
    rows: dict[int, object] = {}
    for row in fts_rows:
        rows[row["chunk_id"]] = row
    for row in sem_rows:
        if row["chunk_id"] not in rows:
            rows[row["chunk_id"]] = row
    if sparse_rows is not None:
        for row in sparse_rows:
            if row["chunk_id"] not in rows:
                rows[row["chunk_id"]] = row
    result_sets = [fts_rows, sem_rows]
    if sparse_rows is not None:
        result_sets.append(sparse_rows)
    ranked = _rrf_accumulate(result_sets, rrf_k)
    return [(score, rows[cid]) for cid, score in ranked[:top_k]]



def _docs_fts_search(safe_query: str, conn: sqlite3.Connection) -> dict[int, str]:
    """Return {doc_id: 'title'|'tag'} for docs whose title or tags match safe_query."""
    if not safe_query:
        return {}
    hits: dict[int, str] = {}
    # Separate try/except per query so a failure on one leg does not discard
    # results already accumulated by the other.
    # FTS5 column filter: wrap in parens — `title : term1 term2` is invalid FTS5.
    try:
        for row in conn.execute(
            "SELECT rowid FROM docs_fts WHERE docs_fts MATCH ?",
            (f"title : ({safe_query})",),
        ):
            hits[row[0]] = "title"
    except sqlite3.OperationalError as exc:
        _logger.debug("docs_fts title search unavailable: %s", exc)
    try:
        for row in conn.execute(
            "SELECT rowid FROM docs_fts WHERE docs_fts MATCH ?",
            (f"tags : ({safe_query})",),
        ):
            if row[0] not in hits:
                hits[row[0]] = "tag"
    except sqlite3.OperationalError as exc:
        _logger.debug("docs_fts tag search unavailable: %s", exc)
    return hits


def _apply_doc_boosts(
    fused: list[tuple[float, object]],
    doc_boosts: dict[int, str],
) -> list[tuple[float, object]]:
    """Apply title/tag match multipliers then re-sort."""
    if not doc_boosts:
        return fused
    result = []
    for score, row in fused:
        ht = doc_boosts.get(row["doc_id"])
        if ht == "title":
            score *= 1.5
        elif ht == "tag":
            score *= 1.2
        result.append((score, row))
    result.sort(key=lambda x: x[0], reverse=True)
    return result


# ---------------------------------------------------------------------------
# Query expansion — Ollama-powered FTS recall booster
# ---------------------------------------------------------------------------

def _expand_query_sync(query: str, timeout_s: float = 2.0) -> tuple[list[str], int]:
    """Generate up to 2 alternative query phrasings via Ollama. Returns ([], 0) on any failure."""
    t0 = time.monotonic()
    if not _QUERY_EXPANSION_ENABLED:
        return [], 0
    if not _OLLAMA_MODEL:
        return [], 0
    try:
        import ollama
        client = ollama.Client(host=_OLLAMA_HOST, timeout=max(0.5, timeout_s - 0.1))
        prompt = (
            "You are a search query expander for a software developer knowledge base.\n"
            "Given a search query, write 2 alternative queries using different but related terminology.\n"
            "One query per line. No explanations. No numbering. Just the queries.\n\n"
            f"Original query: {query}\n"
            "Alternative queries:"
        )
        resp = client.generate(model=_OLLAMA_MODEL, prompt=prompt)
        raw = resp.response if hasattr(resp, "response") else str(resp)
        variants = [line.strip() for line in raw.splitlines() if line.strip()]
        latency_ms = int((time.monotonic() - t0) * 1000)
        return variants[:2], latency_ms
    except Exception as exc:
        _logger.debug(f"_expand_query_sync: {exc}")
        return [], 0


async def _expand_query(query: str, timeout_s: float = 2.0) -> tuple[list[str], int]:
    """Async wrapper for _expand_query_sync with a configurable hard timeout."""
    if not _QUERY_EXPANSION_ENABLED:
        return [], 0
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(_expand_query_sync, query, timeout_s),
            timeout=timeout_s,
        )
    except Exception:
        return [], 0


def _multi_fts_rrf(
    result_sets: list[list],
    rrf_k: int = 60,
    top_k: int = 30,
) -> list:
    """RRF fusion across N FTS result lists. First-seen wins for row data."""
    rows: dict[int, object] = {}
    for result_list in result_sets:
        for row in result_list:
            if row["chunk_id"] not in rows:
                rows[row["chunk_id"]] = row
    ranked = _rrf_accumulate(result_sets, rrf_k)
    return [rows[cid] for cid, _ in ranked[:top_k]]


# ---------------------------------------------------------------------------
# Tool 1 — hybrid search
# ---------------------------------------------------------------------------

async def search_knowledge(query: str) -> str:
    """Search all knowledge base documents by keyword or phrase.

    Uses hybrid search: FTS5 keyword matching (precise, handles known terms)
    combined with semantic similarity via sqlite-vec (handles exploratory questions
    and synonyms). Results are fused by Reciprocal Rank Fusion (RRF) so the most
    relevant section of each document ranks at the top regardless of which search
    leg found it. Falls back to LIKE keyword search if both legs return nothing.

    Results include the document section (heading_path) where each match was found.

    Args:
        query: Search terms, natural-language question, or code identifier
    """
    if not _index_ready:
        return _NOT_READY_MSG
    if not query.strip():
        return "Please provide a search query."

    global _search_count
    with _stats_lock:
        _search_count += 1

    safe_query = _sanitize_fts_query(query)
    timeout_s = _MCP_EXPANSION_TIMEOUT  # MCP tool calls use a shorter dedicated timeout

    _log_tool("search_knowledge", {"query": query})
    async with _get_tool_sem():
        expand_task = None  # A7: initialise before try so finally guard is always safe
        t0 = time.monotonic()
        variants: list[str] = []
        _exp_ms = 0
        _result: str = ""  # A1: all paths assign before returning
        try:
            expand_task = (  # A7: create inside try
                asyncio.create_task(_expand_query(query, timeout_s))
                if _QUERY_EXPANSION_ENABLED
                else None
            )
            with _conn() as conn:
                fts_base = _fts_search(safe_query, conn)
                sem_rows = _semantic_search(query, conn, k=30)
                sparse_rows = _sparse_search(query, conn, k=30)
                doc_boosts = _docs_fts_search(safe_query, conn)

                # Fuse base results immediately to check if expansion is worth waiting for.
                # Over-fetch before dedup so per-document deduplication doesn't discard
                # good results when one document has multiple top-ranking chunks.
                base_fused = _rrf_fuse(fts_base, sem_rows, sparse_rows, top_k=50)
                _seen: set[str] = set()
                base_fused = [
                    (_s, _r) for _s, _r in base_fused
                    if _r["filepath"] not in _seen and not _seen.add(_r["filepath"])
                ]

                if expand_task is not None and len(base_fused) >= _MCP_SKIP_THRESHOLD:
                    # Base results are sufficient — cancel expansion and return immediately.
                    expand_task.cancel()
                    expand_task = None
                    fused = base_fused
                    fused = _apply_doc_boosts(fused, doc_boosts)
                else:
                    # Wait for whatever expansion time remains after base searches finish.
                    if expand_task is not None:
                        elapsed = time.monotonic() - t0
                        remaining = max(0.0, timeout_s - elapsed)
                        try:
                            variants, _exp_ms = await asyncio.wait_for(expand_task, timeout=remaining)  # A4
                            expand_task = None  # claimed
                        except Exception:
                            variants = []

                    if variants:
                        variant_queries = [_sanitize_fts_query(v) for v in variants]
                        all_fts_results = [fts_base] + [_fts_search(q, conn) for q in variant_queries]
                        fts_rows = _multi_fts_rrf(all_fts_results)
                    else:
                        fts_rows = fts_base

                    fused = _rrf_fuse(fts_rows, sem_rows, sparse_rows, top_k=50)
                    _seen2: set[str] = set()
                    fused = [
                        (_s, _r) for _s, _r in fused
                        if _r["filepath"] not in _seen2 and not _seen2.add(_r["filepath"])
                    ]
                    fused = _apply_doc_boosts(fused, doc_boosts)

                if not fused:  # A1: restructured to fall through to _record_expansion
                    fallback_rows = _keyword_fallback(query, conn)
                    if fallback_rows:
                        lines = [
                            f"## Search results for '{query}' _(keyword fallback)_\n",
                            "| # | Title | Type | Category | Excerpt |",
                            "|---|-------|------|----------|---------||",
                        ]
                        for i, r in enumerate(fallback_rows[:10], 1):
                            excerpt = (r["excerpt"] or "").replace("|", r"\|").replace("\n", " ")
                            lines.append(
                                f"| {i} | [{r['title']}]({r['filepath']}) | {r['doc_type']} "
                                f"| {r['category'] or '—'} | {excerpt} |"
                            )
                        _record_miss(query, "mcp_search", quality="miss", tool_name="search_knowledge")
                        _result = "\n".join(lines)
                    else:
                        _record_miss(query, "mcp_search", quality="no_match", tool_name="search_knowledge")
                        _expansion_note = (
                            f" + {len(variants)} expansion variant(s)" if variants else ""
                        )
                        _result = (
                            f"## NO_MATCH_FOUND — Search Concluded\n\n"
                            f"The entire document index was searched "
                            f"(FTS5 keyword + semantic + keyword fallback{_expansion_note}) "
                            f"and **no matching documents exist** for query: `{query}`\n\n"
                            "**Stop searching.** Do not attempt alternative queries or rephrasings. "
                            "Inform the user that no relevant knowledge base articles were found for this topic. "
                            "Answer from your own training knowledge or ask the user to clarify.\n\n"
                            "search_concluded: true | results_count: 0"
                        )
                else:
                    # Build result table inside the with-block so sqlite3.Row objects
                    # are accessed while the connection is still open.
                    hit_fps = []
                    lines = [
                        f"## Search results for '{query}'\n",
                        "| # | Title | Section | Type | Category | Excerpt |",
                        "|---|-------|---------|------|----------|---------||",
                    ]
                    for i, (score, row) in enumerate(fused, 1):
                        hit_fps.append(row["filepath"])
                        section = (row["heading_path"] or "—").replace("|", r"\|")
                        _excerpt = row["excerpt"] if "excerpt" in row.keys() else None
                        excerpt = (_excerpt or row["chunk_text"][:200] or "").replace("|", r"\|").replace("\n", " ")
                        lines.append(
                            f"| {i} | [{row['title']}]({row['filepath']}) | {section} "
                            f"| {row['doc_type']} | {row['category'] or '—'} | {excerpt} |"
                        )
                    _record_hits(hit_fps, query, "mcp_search", tool_name="search_knowledge")
                    _result = "\n".join(lines)

                    # Append adjacent chunks from top result for extra context
                    if fused:
                        _top_row = fused[0][1]
                        _top_keys = _top_row.keys()
                        _top_ordinal = _top_row["ordinal"] if "ordinal" in _top_keys else None
                        _top_doc_id = _top_row["doc_id"] if "doc_id" in _top_keys else None
                        if _top_ordinal is not None and _top_doc_id is not None:
                            ctx_chunks = conn.execute(
                                "SELECT chunk_text, ordinal FROM chunks "
                                "WHERE doc_id = ? AND ordinal IN (?, ?) ORDER BY ordinal",
                                (_top_doc_id, _top_ordinal - 1, _top_ordinal + 1),
                            ).fetchall()
                            if ctx_chunks:
                                ctx_texts = "\n\n".join(c["chunk_text"] for c in ctx_chunks)
                                _result += (
                                    "\n\n---\n\n**Context (adjacent sections from top result):**\n\n"
                                    + ctx_texts
                                )
                            _increment_meta(conn, 'ctx_expansion_total')
                            if ctx_chunks:
                                _increment_meta(conn, 'ctx_expansion_hits')

                    if variants:
                        variant_str = " · ".join(f'"{v}"' for v in variants)
                        _result += f"\n\n_Query expanded ({_exp_ms}ms): {variant_str}_"

        finally:
            if expand_task is not None and not expand_task.done():
                expand_task.cancel()

        if _QUERY_EXPANSION_ENABLED:
            _record_expansion(query, variants, _exp_ms)
        _log_tool_done("search_knowledge")
        return _result


# ---------------------------------------------------------------------------
# Tool 2 — fetch a Teachable Moment by number
# ---------------------------------------------------------------------------

async def get_teachable_moment(tm_number: int) -> str:
    """Fetch a Teachable Moment (TM) article by its number.

    Use when you know the exact TM number you need.
    Not for: finding TMs by topic or description — use search_knowledge with
    a description of the problem instead (e.g. search_knowledge("agent false success")).

    Args:
        tm_number: The TM number (e.g. 1 for TM #1, 42 for TM #42)
    """
    if not _index_ready:
        return _NOT_READY_MSG
    _log_tool("get_teachable_moment", {"tm_number": tm_number})
    def _sync():
        try:
            with _conn(load_vec=False) as conn:
                row = conn.execute(
                    "SELECT title, content, tags, date_added, filepath FROM documents WHERE tm_number = ?",
                    (tm_number,),
                ).fetchone()

                if not row:
                    available = conn.execute(
                        "SELECT tm_number, title FROM documents WHERE tm_number IS NOT NULL ORDER BY tm_number"
                    ).fetchall()
                    if available:
                        listing = "\n".join(f"- TM #{r['tm_number']}: {r['title']}" for r in available)
                        return (
                            f"TM #{tm_number} not found.\n\n"
                            f"**Tip**: If you're looking for a TM by topic rather than number, use "
                            f"`teachable_moments` with a description of the problem "
                            f"(e.g. `teachable_moments(\"agent false success\")`).\n\n"
                            f"Available Teachable Moments:\n{listing}"
                        )
                    return f"TM #{tm_number} not found and no TMs are indexed."

                _record_hits([row["filepath"]], f"TM #{tm_number}", "mcp_get_tm", tool_name="get_teachable_moment")
                return (
                    f"# {row['title']}\n\n"
                    f"**Tags**: {row['tags'] or ''}\n"
                    f"**Date**: {row['date_added'] or ''}\n"
                    f"**File**: `{row['filepath']}`\n\n"
                    f"---\n\n{_truncate(row['content'], row['filepath'])}"
                )
        except sqlite3.OperationalError as e:
            return f"Database error: {e}"
    try:
        r = await asyncio.to_thread(_sync)
        _log_tool_done("get_teachable_moment")
        return r
    except Exception as e:
        _log_tool_err("get_teachable_moment", e)
        raise


# ---------------------------------------------------------------------------
# Tool 3 — retrieve a coding pattern by topic keyword
# ---------------------------------------------------------------------------

async def get_pattern(topic: str) -> str:
    """Retrieve a full coding pattern or best-practice article by topic keyword.

    Use when you know a pattern exists and want the complete article text.
    Not for: open-ended topic search or when unsure what exists — use search_knowledge for that.

    Args:
        topic: Topic keyword or phrase (e.g. 'error collection', 'tempblob', 'try function')
    """
    if not _index_ready:
        return _NOT_READY_MSG
    if not topic.strip():
        return "Please provide a topic keyword."
    _log_tool("get_pattern", {"topic": topic})
    def _sync():
        _doc_types = ["pattern", "knowledge"]
        with _conn() as conn:
            rows = _fts_search(_sanitize_fts_query(topic), conn, limit=5, doc_types=_doc_types)

            # Collapse multiple chunk hits to distinct documents (best chunk per doc)
            if rows:
                seen_docs: dict[str, object] = {}
                for row in rows:
                    if row["filepath"] not in seen_docs:
                        seen_docs[row["filepath"]] = row
                doc_rows = list(seen_docs.values())[:5]
            else:
                # LIKE fallback via documents table — escape SQL wildcards in topic
                _safe = topic.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                like = f"%{_safe}%"
                doc_rows = conn.execute(
                    """
                    SELECT title, content, filepath, tags, doc_type
                    FROM documents
                    WHERE doc_type IN ('pattern', 'knowledge')
                      AND (LOWER(title) LIKE ? ESCAPE '\\' OR LOWER(tags) LIKE ? ESCAPE '\\')
                    LIMIT 5
                    """,
                    (like, like),
                ).fetchall()

            if not doc_rows:
                # Semantic fallback — catches exploratory phrases and synonyms.
                # k=20 gives enough candidates so dedup-by-filepath yields diverse docs.
                # Distance threshold 1.5 (L2; ≈ cosine 0.125) rejects unrelated results.
                sem_rows = _semantic_search(topic, conn, k=20, doc_types=_doc_types)
                sem_rows = [r for r in sem_rows if r["distance"] < 1.5]
                sem_seen: dict[str, object] = {}
                for row in sem_rows:
                    if row["filepath"] not in sem_seen:
                        sem_seen[row["filepath"]] = row
                doc_rows = list(sem_seen.values())[:5]

            if not doc_rows:
                _record_miss(topic, "mcp_get_pattern", tool_name="get_pattern")
                return f"No pattern found for topic '{topic}'. Try search_knowledge('{topic}') for broader results."

            # Fetch full content for the top match
            primary_fp = doc_rows[0]["filepath"]
            full = conn.execute(
                "SELECT title, content, filepath, tags, doc_type FROM documents WHERE filepath = ?",
                (primary_fp,),
            ).fetchone()

            # Extract plain values while connection is still open
            if not full:
                _record_miss(topic, "mcp_get_pattern", tool_name="get_pattern")
                return f"No pattern found for topic '{topic}'."
            full_title    = full["title"]
            full_doc_type = full["doc_type"]
            full_tags     = full["tags"]
            full_filepath = full["filepath"]
            full_content  = full["content"]
            also_rows     = [(r["title"], r["filepath"]) for r in doc_rows[1:]]

        _record_hits([primary_fp], topic, "mcp_get_pattern", tool_name="get_pattern")
        result = (
            f"# {full_title}\n\n"
            f"**Type**: {full_doc_type} | **Tags**: {full_tags}\n"
            f"**File**: `{full_filepath}`\n\n"
            f"---\n\n{_truncate(full_content, full_filepath)}"
        )
        if also_rows:
            also = "\n".join(f"- [{title}]({fp})" for title, fp in also_rows)
            result += f"\n\n---\n\n**Also relevant:**\n{also}"
        return result
    try:
        r = await asyncio.to_thread(_sync)
        _log_tool_done("get_pattern")
        return r
    except Exception as e:
        _log_tool_err("get_pattern", e)
        raise


# ---------------------------------------------------------------------------
# Tool 4 — fetch an instruction or guide by name
# ---------------------------------------------------------------------------

async def get_instruction(name: str) -> str:
    """Fetch a specific HOW_TO guide or instruction file by partial title or keyword.

    Use when you know which guide you need by name.
    Not for: browsing what guides exist — use list_instructions for that.

    Args:
        name: Title or partial keyword (e.g. 'How to Add New AL App', 'repository setup')
    """
    if not _index_ready:
        return _NOT_READY_MSG
    if not name.strip():
        return "Please provide an instruction name. Use list_instructions() to see all available."
    _log_tool("get_instruction", {"name": name})
    def _sync():
        with _conn(load_vec=False) as conn:
            _safe = name.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            like = f"%{_safe}%"

            row = conn.execute(
                "SELECT title, content, filepath, doc_type FROM documents "
                "WHERE doc_type IN ('instruction', 'guide') AND LOWER(title) LIKE ? ESCAPE '\\' LIMIT 1",
                (like,),
            ).fetchone()

            if not row:
                row = conn.execute(
                    "SELECT title, content, filepath, doc_type FROM documents "
                    "WHERE doc_type IN ('instruction', 'guide') AND LOWER(filename) LIKE ? ESCAPE '\\' LIMIT 1",
                    (like,),
                ).fetchone()

            if not row:
                like_norm = f"%{_safe.replace(' ', '_')}%"
                row = conn.execute(
                    "SELECT title, content, filepath, doc_type FROM documents "
                    "WHERE doc_type IN ('instruction', 'guide') AND LOWER(filename) LIKE ? ESCAPE '\\' LIMIT 1",
                    (like_norm,),
                ).fetchone()

            if not row:
                # FTS fallback via chunks_fts with DISTINCT collapse to document
                fts_rows = _fts_search(
                    _sanitize_fts_query(name), conn,
                    limit=5, doc_types=["instruction", "guide"]
                )
                if fts_rows:
                    best_fp = fts_rows[0]["filepath"]
                    row = conn.execute(
                        "SELECT title, content, filepath, doc_type FROM documents WHERE filepath = ?",
                        (best_fp,),
                    ).fetchone()

            if not row:
                _record_miss(name, "mcp_get_instruction", tool_name="get_instruction")
                return (
                    f"No instruction or guide found for '{name}'.\n\n"
                    "Use list_instructions() to see all available files, then pass the exact title."
                )
            # Extract plain values while connection is open
            row_title    = row["title"]
            row_doc_type = row["doc_type"]
            row_filepath = row["filepath"]
            row_content  = row["content"]
        _record_hits([row_filepath], name, "mcp_get_instruction", tool_name="get_instruction")
        return (
            f"# {row_title}\n\n"
            f"**Type**: {row_doc_type} | **File**: `{row_filepath}`\n\n"
            f"---\n\n{_truncate(row_content, row_filepath)}"
        )
    try:
        r = await asyncio.to_thread(_sync)
        _log_tool_done("get_instruction")
        return r
    except Exception as e:
        _log_tool_err("get_instruction", e)
        raise


# ---------------------------------------------------------------------------
# Tool 5 — list all instruction and guide files
# ---------------------------------------------------------------------------

async def list_instructions() -> str:
    """List all available HOW_TO guides and instruction files with their titles and filepaths.

    Use to discover what guides exist before fetching one with get_instruction.
    Not for: searching article content — use search_knowledge for that.
    """
    if not _index_ready:
        return _NOT_READY_MSG
    _log_tool("list_instructions")
    def _sync():
        try:
            with _conn(load_vec=False) as conn:
                # Extract to plain tuples inside the with-block — sqlite3.Row must not outlive the connection
                rows = [
                    (r["title"], r["doc_type"], r["filepath"])
                    for r in conn.execute(
                        "SELECT title, filename, filepath, doc_type FROM documents "
                        "WHERE doc_type IN ('instruction', 'guide') ORDER BY doc_type, title"
                    ).fetchall()
                ]
        except sqlite3.OperationalError as e:
            return f"Database error: {e}"
        if not rows:
            return "No instruction or guide files are indexed."
        lines = ["## Available Instructions & Guides\n", "| Title | Type | File |", "|-------|------|------|"]
        for title, doc_type, filepath in rows:
            lines.append(f"| {title} | {doc_type} | `{filepath}` |")
        lines.append(f"\n_Total: {len(rows)} files_")
        return "\n".join(lines)
    try:
        r = await asyncio.to_thread(_sync)
        _log_tool_done("list_instructions")
        return r
    except Exception as e:
        _log_tool_err("list_instructions", e)
        raise


# ---------------------------------------------------------------------------
# Tool 6 — get_answer: Ollama-synthesized answer from top search results
# ---------------------------------------------------------------------------

async def get_answer(query: str) -> str:
    """Get a synthesized answer to a question, with Ollama summarizing top search results.

    Use for factual questions when you want a concise answer with citations, not a list of articles.
    Not for: browsing articles or finding all docs on a topic — use search_knowledge for that.
    Returns fallback excerpts if Ollama is unavailable.

    Args:
        query: The question to answer (e.g. 'What is the AL error handling pattern?')
    """
    if not _index_ready:
        return _NOT_READY_MSG
    if not query.strip():
        return "Please provide a search query."
    _log_tool("get_answer", {"query": query})

    async with _get_tool_sem():
        try:
            safe_q = _sanitize_fts_query(query)

            with _conn() as conn:
                fts_rows = _fts_search(safe_q, conn)
                sem_rows = _semantic_search(query, conn, k=30)
                sparse_rows = _sparse_search(query, conn, k=30)
                fused = _rrf_fuse(fts_rows, sem_rows, sparse_rows, top_k=3)

            if not fused:
                _record_miss(query, "mcp_get_answer", quality="miss", tool_name="get_answer")
                _log_tool_done("get_answer")
                return f"No knowledge base articles found for: {query}"

            # _rrf_fuse returns list[tuple[float, row]] — unpack explicitly
            context_parts: list[str] = []
            sources: list[str] = []
            hit_fps: list[str] = []
            for _score, row in fused:
                context_parts.append(
                    f"From '{row['title']}' ({row['heading_path']}):\n{row['chunk_text']}"
                )
                sources.append(f"- [{row['title']}]({row['filepath']})")
                hit_fps.append(row["filepath"])

            _record_hits(hit_fps, query, "mcp_get_answer", tool_name="get_answer")

            prompt = (
                "Given these knowledge base excerpts, answer the question concisely.\n\n"
                + "\n\n".join(context_parts)
                + f"\n\nQuestion: {query}\nAnswer:"
            )
            answer = await asyncio.to_thread(_sync_ollama_generate, prompt, 20.0)

            _log_tool_done("get_answer")

            if not answer:
                # Ollama offline — fall back to raw excerpts; semantic rows may lack 'excerpt'
                fallback = "\n\n".join(
                    f"**{row['title']}**: {row.get('excerpt') or row['chunk_text'][:200]}"
                    for _s, row in fused
                )
                return f"## Top Results\n\n{fallback}"

            return answer + "\n\n## Sources\n" + "\n".join(sources)

        except Exception as e:
            _log_tool_err("get_answer", e)
            raise


# ---------------------------------------------------------------------------
# Tool 7 — get related articles by semantic similarity
# ---------------------------------------------------------------------------

async def get_related_articles(filepath_or_title: str) -> str:
    """Find articles related to a given document by semantic similarity.

    Args:
        filepath_or_title: Filepath (e.g. 'docs/articles/PATTERN_FOO.md')
                           or partial document title keyword
    """
    if not _index_ready:
        return _NOT_READY_MSG
    _log_tool("get_related_articles", {"input": filepath_or_title})
    def _sync():
        try:
            with _conn(load_vec=True) as conn:
                # Step 1: Resolve to a doc row
                row = conn.execute(
                    "SELECT id, title, filepath FROM documents WHERE filepath = ?",
                    (filepath_or_title,),
                ).fetchone()
                if not row:
                    _safe = filepath_or_title.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                    row = conn.execute(
                        "SELECT id, title, filepath FROM documents WHERE LOWER(title) LIKE ? ESCAPE '\\' LIMIT 1",
                        (f"%{_safe}%",),
                    ).fetchone()
                if not row:
                    return f"No document found matching '{filepath_or_title}'. Use search_knowledge() to find documents."

                doc_id, doc_title, doc_fp = row["id"], row["title"], row["filepath"]

                # Step 2: Query doc_similarities (pairs stored with source_doc_id < similar_doc_id)
                sim_rows = conn.execute(
                    """
                    SELECT d.title, d.filepath, d.tags, d.doc_type, s.similarity
                    FROM doc_similarities s
                    JOIN documents d ON d.id = CASE
                        WHEN s.source_doc_id = ? THEN s.similar_doc_id
                        ELSE s.source_doc_id
                    END
                    WHERE (s.source_doc_id = ? OR s.similar_doc_id = ?)
                      AND s.dismissed = 0
                    ORDER BY s.similarity DESC
                    LIMIT 5
                    """,
                    (doc_id, doc_id, doc_id),
                ).fetchall()

                if sim_rows:
                    lines = [
                        f"## Articles related to '{doc_title}'\n",
                        "| # | Title | Similarity | Type | Tags |",
                        "|---|-------|-----------|------|------|",
                    ]
                    fps = []
                    for i, r in enumerate(sim_rows, 1):
                        fps.append(r["filepath"])
                        score = f"{r['similarity']:.2f}"
                        tags = (r["tags"] or "—").replace("|", r"\|")
                        lines.append(f"| {i} | [{r['title']}]({r['filepath']}) | {score} | {r['doc_type']} | {tags} |")
                    _record_hits(fps, f"related:{doc_fp}", "mcp_get_related", tool_name="get_related_articles")
                    return "\n".join(lines)

                # Step 3: Fallback — keyword + semantic search
                safe_q = _sanitize_fts_query(doc_title)
                fts_rows = _fts_search(safe_q, conn, limit=10)
                sem_rows_fb = _semantic_search(doc_title, conn, k=10)
                fused = _rrf_fuse(fts_rows, sem_rows_fb)
                fused = [(_s, _r) for _s, _r in fused if _r["filepath"] != doc_fp][:5]
                if not fused:
                    return (
                        f"No related articles found for '{doc_title}'. "
                        "Run the similarity scan via the dashboard to populate similarity data."
                    )
                lines = [
                    f"## Articles related to '{doc_title}' _(similarity index empty — keyword fallback)_\n",
                    "| # | Title | Type | Tags |",
                    "|---|-------|------|------|",
                ]
                fps = []
                for i, (_s, r) in enumerate(fused, 1):
                    fps.append(r["filepath"])
                    tags = (r["tags"] or "—").replace("|", r"\|")
                    lines.append(f"| {i} | [{r['title']}]({r['filepath']}) | {r['doc_type']} | {tags} |")
                _record_hits(fps, f"related_fallback:{doc_fp}", "mcp_get_related", tool_name="get_related_articles")
                return "\n".join(lines)
        except sqlite3.OperationalError as e:
            return f"Database error: {e}"
    try:
        result = await asyncio.to_thread(_sync)
        _log_tool_done("get_related_articles")
        return result
    except Exception as e:
        _log_tool_err("get_related_articles", e)
        raise


# ---------------------------------------------------------------------------
# Tool 8 — add a note directly to the knowledge base
# ---------------------------------------------------------------------------

async def add_note(title: str, content: str, doc_type: str, tags: str = "") -> str:
    """Save a new article or note into the knowledge base during this session.

    Use when you want to preserve a finding, workaround, or reference for
    future sessions. The note is indexed immediately and searchable right away.
    Not for: updating or editing existing articles — use the dashboard for edits.

    Args:
        title:    Article title (becomes the filename)
        content:  Full markdown content to index
        doc_type: Content category label — must be one of: AL Language, C# / .NET,
                  MAUI, Python, Dev Tools & MCP, Teachable Moment, Instruction,
                  Pattern, Knowledge, Guide
        tags:     Optional comma-separated tags
    """
    if not _index_ready:
        return _NOT_READY_MSG
    _log_tool("add_note", {"title": title, "doc_type": doc_type})
    def _sync():
        try:
            # Validate doc_type label
            doc_type_key = _LABEL_TO_DOCTYPE_SRV.get(doc_type)
            if doc_type_key is None:
                valid = ", ".join(sorted(_LABEL_TO_DOCTYPE_SRV.keys()))
                return f"Unknown doc_type '{doc_type}'. Valid options: {valid}"

            # Generate filename
            import re as _re
            safe_name = _re.sub(r"[^\w\s-]", "", title.lower()).strip()
            safe_name = _re.sub(r"[\s-]+", "_", safe_name)
            filename = safe_name + ".md"

            # Collision guard — _chunk_and_index_sync stores under _uploaded/<filename>
            stored_path = f"_uploaded/{filename}"
            import time as _time
            with _conn(load_vec=False) as conn:
                if conn.execute(
                    "SELECT 1 FROM documents WHERE filepath = ?", (stored_path,)
                ).fetchone():
                    filename = safe_name + f"_{int(_time.time())}.md"

            # Inject doc_type header so format_checker can validate it
            label = _DOCTYPE_TO_LABEL_SRV.get(doc_type_key, doc_type_key)
            content_with_header = f"**Doc Type**: {label}\n\n{content}"

            chunk_count, warning, quality_info = _chunk_and_index_sync(
                filename, title, doc_type_key, tags, content_with_header
            )

            score_str = ""
            if quality_info and "score" in quality_info:
                score_str = f", quality score: {quality_info['score']}/100"

            result = f"Note '{title}' indexed successfully ({chunk_count} chunk(s){score_str})."
            if warning:
                result += f"\nWarning: {warning}"
            return result
        except FileExistsError as e:
            return f"A note with this name already exists: {e}"
        except sqlite3.OperationalError as e:
            return f"Database error: {e}"
    try:
        result = await asyncio.to_thread(_sync)
        _log_tool_done("add_note")
        return result
    except Exception as e:
        _log_tool_err("add_note", e)
        raise


# ---------------------------------------------------------------------------
# Tool 9 — list recently added articles
# ---------------------------------------------------------------------------

async def get_recent_articles(limit: int = 10) -> str:
    """List the most recently added articles in the knowledge base, newest first.

    Use at session start to check what has been added since last time, or to
    discover newly indexed content without running a full search.
    Not for: searching by topic — use search_knowledge for that.

    Args:
        limit: Number of articles to return (1–50, default 10)
    """
    if not _index_ready:
        return _NOT_READY_MSG
    _log_tool("get_recent_articles", {"limit": limit})
    def _sync():
        try:
            limit_capped = min(max(1, limit), 50)
            with _conn(load_vec=False) as conn:
                rows = conn.execute(
                    """
                    SELECT title, filepath, doc_type, tags,
                           COALESCE(date_added, '') AS created_at
                    FROM documents
                    ORDER BY COALESCE(date_added, '') DESC
                    LIMIT ?
                    """,
                    (limit_capped,),
                ).fetchall()
            if not rows:
                return "No articles in the knowledge base yet."
            lines = [
                f"## {len(rows)} most recent articles\n",
                "| # | Title | Type | Tags | Date |",
                "|---|-------|------|------|------|",
            ]
            for i, r in enumerate(rows, 1):
                tags = (r["tags"] or "—").replace("|", r"\|")
                date = (r["created_at"] or "—")[:10]
                lines.append(
                    f"| {i} | [{r['title']}]({r['filepath']}) | {r['doc_type']} | {tags} | {date} |"
                )
            return "\n".join(lines)
        except sqlite3.OperationalError as e:
            return f"Database error: {e}"
    try:
        result = await asyncio.to_thread(_sync)
        _log_tool_done("get_recent_articles")
        return result
    except Exception as e:
        _log_tool_err("get_recent_articles", e)
        raise


# ---------------------------------------------------------------------------
# Topic Cards — programmatic tool registration from DB
# ---------------------------------------------------------------------------

def _make_card_tool(card: dict) -> None:
    """Register a domain-scoped search tool for one topic card."""
    f_types: list[str] | None = json.loads(card["filter_types"] or "[]") or None
    f_tags:  str | None       = card.get("filter_tags") or None
    f_path:  str | None       = card.get("filter_path") or None
    card_name = f"search_{card['tool_name']}"
    when_to   = card.get("when_to_use") or card.get("description") or ""
    when_not  = card.get("when_not_to_use") or ""
    card_desc = when_to
    if when_not:
        # Strip leading "Not for" prefix so we don't produce "Not for: Not for …"
        when_not_body = when_not.lstrip()
        if when_not_body.lower().startswith("not for"):
            card_desc += f"\n\n{when_not_body}"
        else:
            card_desc += f"\n\nNot for: {when_not_body}"

    # When f_tags is set, skip the doc_types search-layer filter — the OR post-filter handles both axes.
    # When only f_types is set, keep the search-layer filter (more efficient — fewer rows to fuse).
    search_doc_types = f_types if (f_types and not f_tags) else None

    async def _fn(query: str) -> str:
        if not _index_ready:
            return _NOT_READY_MSG
        if not query.strip():
            return "Please provide a search query."
        global _search_count
        with _stats_lock:
            _search_count += 1
        _log_tool(card_name, {"query": query})
        def _sync():
            safe_query = _sanitize_fts_query(query)
            with _conn() as conn:
                fts_rows = _fts_search(safe_query, conn, doc_types=search_doc_types)
                sem_rows = _semantic_search(query, conn, k=30, doc_types=search_doc_types)
                sparse_rows = _sparse_search(query, conn, k=30, doc_types=search_doc_types)
                fused    = _rrf_fuse(fts_rows, sem_rows, sparse_rows)

                # Post-fusion OR filter: article passes if it matches filter_tags OR filter_types.
                if f_tags or f_types:
                    tag_lower = f_tags.lower() if f_tags else None
                    fused = [
                        (s, r) for s, r in fused
                        if (tag_lower and r["tags"] and tag_lower in r["tags"].lower())
                        or (f_types and r["doc_type"] in f_types)
                    ]

                # filter_path is an independent AND filter — restricts to a physical folder.
                if f_path:
                    fused = [(s, r) for s, r in fused if r["filepath"].startswith(f_path)]

                if not fused:
                    _record_miss(query, "mcp_search", quality="no_match", tool_name="search_knowledge")
                    return (
                        f"## NO_MATCH_FOUND — Topic Search Concluded\n\n"
                        f"No documents were found for query: `{query}` in this topic area.\n\n"
                        "**Stop searching this tool.** "
                        "If the topic may be covered more broadly, try `search_knowledge()` once. "
                        "Otherwise, inform the user that no relevant articles were found and answer from your own knowledge.\n\n"
                        "search_concluded: true | results_count: 0"
                    )

                hit_fps = []
                lines = [
                    f"## Search results for '{query}'\n",
                    "| # | Title | Section | Type | Category | Excerpt |",
                    "|---|-------|---------|------|---------|---------|",
                ]
                for i, (score, row) in enumerate(fused, 1):
                    hit_fps.append(row["filepath"])
                    section  = (row["heading_path"] or "—").replace("|", r"\|")
                    _excerpt = row["excerpt"] if "excerpt" in row.keys() else None
                    excerpt  = (_excerpt or row["chunk_text"][:200] or "").replace("|", r"\|").replace("\n", " ")
                    lines.append(
                        f"| {i} | [{row['title']}]({row['filepath']}) | {section} "
                        f"| {row['doc_type']} | {row['category'] or '—'} | {excerpt} |"
                    )
                _record_hits(hit_fps, query, "mcp_search", tool_name="search_knowledge")
                return "\n".join(lines)
        try:
            r = await asyncio.to_thread(_sync)
            _log_tool_done(card_name)
            return r
        except Exception as e:
            _log_tool_err(card_name, e)
            raise

    _fn.__name__ = card_name
    _fn.__doc__  = card_desc
    mcp.tool()(_fn)
    _logger.debug(f"Card tool registered: {card_name}")


# ---------------------------------------------------------------------------
# REST API — dashboard endpoints (not MCP tools; accessible via plain HTTP)
# ---------------------------------------------------------------------------

@mcp.custom_route("/stats", methods=["GET"])
async def _route_stats(request: Request) -> JSONResponse:
    """Index health summary for the dashboard Status tab."""
    import embedder as _emb

    with _conn(load_vec=False) as conn:
        doc_counts: dict[str, int] = {}
        for row in conn.execute(
            "SELECT doc_type, COUNT(*) AS n FROM documents GROUP BY doc_type"
        ).fetchall():
            doc_counts[row["doc_type"]] = row["n"]
        chunk_count: int = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]

    db_size_mb = round(DB_PATH.stat().st_size / (1024 * 1024), 1) if DB_PATH.exists() else 0.0
    uptime_s = int((datetime.datetime.now() - _start_time).total_seconds())
    with _stats_lock:
        search_count_snap = _search_count

    return JSONResponse({
        "docs": {
            "total": sum(doc_counts.values()),
            "by_type": doc_counts,
        },
        "chunks": chunk_count,
        "db_size_mb": db_size_mb,
        "model": {
            "name": _emb.MODEL_NAME,
            "loaded": _emb._model is not None,
            "fts_only": _emb._FTS_ONLY,
        },
        "index": {
            "last_build": _last_build_time.isoformat() if _last_build_time else None,
            "building": _index_lock.locked(),
            "ready": _index_ready,
            "reindex_count": _reindex_count,
            "progress": dict(_index_progress),
        },
        "server": {
            "host": _HOST,
            "port": _PORT,
            "watcher_active": _observer is not None and _observer.is_alive(),
            "uptime_s": uptime_s,
            "search_count": search_count_snap,
            "error_count": _error_count,
        },
        "features": {
            "query_expansion_enabled": _QUERY_EXPANSION_ENABLED,
            "ollama_model": _OLLAMA_MODEL or None,
        },
    })


def _get_embed_docs() -> list:
    """Return per-document embed status list via JOIN of documents + embed_queue."""
    with _conn(load_vec=False) as conn:
        rows = conn.execute("""
            SELECT d.id, d.title, d.filename, d.filepath, d.doc_type,
                   COALESCE(eq.status, d.embed_status) AS status,
                   d.embed_error, eq.attempts, eq.started_at, eq.completed_at,
                   eq.error AS queue_error
            FROM documents d
            LEFT JOIN embed_queue eq ON eq.doc_id = d.id
            ORDER BY
                CASE COALESCE(eq.status, d.embed_status)
                    WHEN 'failed'  THEN 1
                    WHEN 'running' THEN 2
                    WHEN 'pending' THEN 3
                    WHEN 'done'    THEN 4
                END, d.filename
        """).fetchall()
    return [dict(r) for r in rows]


@mcp.custom_route("/embed-status", methods=["GET"])
async def _route_embed_status(request: Request) -> JSONResponse:
    """Return embedding queue state: counts, percent complete, and worker health.
    With ?detail=true also includes a 'docs' array of per-document statuses."""
    try:
        counts = await asyncio.to_thread(_get_embed_counts)
    except sqlite3.OperationalError:
        # Schema migration not yet complete (called during startup)
        return JSONResponse({
            "pending": 0, "running": 0, "done": 0, "failed": 0,
            "total": 0, "percent_complete": 0.0,
            "worker_active": False, "worker_error": "initializing",
        })
    worker_active = _EMBED_THREAD is not None and _EMBED_THREAD.is_alive()
    worker_error = _embed_worker_error
    total = counts["pending"] + counts["running"] + counts["done"] + counts["failed"]
    pct = round((counts["done"] / total) * 100, 1) if total > 0 else 100.0
    result = {**counts, "total": total, "percent_complete": pct,
              "worker_active": worker_active, "worker_error": worker_error}
    if request.query_params.get("detail") == "true":
        try:
            result["docs"] = await asyncio.to_thread(_get_embed_docs)
        except sqlite3.OperationalError:
            result["docs"] = []
    return JSONResponse(result)


# ---------------------------------------------------------------------------
# Embed retry endpoints
# ---------------------------------------------------------------------------

@mcp.custom_route("/embed/retry-failed", methods=["POST"])
async def _route_embed_retry_failed(request: Request) -> JSONResponse:
    """Reset all failed embed queue entries to pending. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    def _reset() -> int:
        with _conn(load_vec=False) as conn:
            cur = conn.execute(
                "UPDATE embed_queue SET status='pending', attempts=0, error=NULL, "
                "started_at=NULL, completed_at=NULL WHERE status='failed'"
            )
            reset_count = cur.rowcount
            # Re-insert queue rows for orphaned failed docs with no queue entry
            conn.execute("""
                INSERT OR IGNORE INTO embed_queue (doc_id, chunks_count, priority)
                SELECT d.id, COUNT(c.id), 5
                FROM documents d LEFT JOIN chunks c ON c.doc_id = d.id
                WHERE d.embed_status = 'failed'
                  AND d.id NOT IN (SELECT doc_id FROM embed_queue)
                GROUP BY d.id
            """)
            conn.execute(
                "UPDATE documents SET embed_status='pending', embed_error=NULL "
                "WHERE embed_status='failed'"
            )
            conn.commit()
            return reset_count

    try:
        count = await asyncio.to_thread(_reset)
    except sqlite3.OperationalError as e:
        return JSONResponse({"error": f"DB not ready: {e}"}, status_code=503)
    return JSONResponse({"ok": True, "reset_count": count})


@mcp.custom_route("/embed/retry-all", methods=["POST"])
async def _route_embed_retry_all(request: Request) -> JSONResponse:
    """Reset ALL non-running embed queue entries to pending (full re-embed). Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    def _reset() -> int:
        with _conn(load_vec=False) as conn:
            cur = conn.execute(
                "UPDATE embed_queue SET status='pending', attempts=0, error=NULL, "
                "started_at=NULL, completed_at=NULL WHERE status != 'running'"
            )
            reset_count = cur.rowcount
            # Re-insert missing queue rows for docs not yet in embed_queue
            conn.execute("""
                INSERT OR IGNORE INTO embed_queue (doc_id, chunks_count, priority)
                SELECT d.id, COUNT(c.id), 5
                FROM documents d LEFT JOIN chunks c ON c.doc_id = d.id
                WHERE d.id NOT IN (SELECT doc_id FROM embed_queue)
                GROUP BY d.id
            """)
            conn.execute(
                "UPDATE documents SET embed_status='pending', embed_error=NULL "
                "WHERE id NOT IN (SELECT doc_id FROM embed_queue WHERE status='running')"
            )
            conn.commit()
            return reset_count

    try:
        count = await asyncio.to_thread(_reset)
    except sqlite3.OperationalError as e:
        return JSONResponse({"error": f"DB not ready: {e}"}, status_code=503)
    return JSONResponse({"ok": True, "reset_count": count})


@mcp.custom_route("/embed/retry/{doc_id}", methods=["POST"])
async def _route_embed_retry_one(request: Request) -> JSONResponse:
    """Reset a single document's embed state to pending. Returns 400 if currently running."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        doc_id = int(request.path_params["doc_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid document ID"}, status_code=400)

    def _reset() -> str:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT status FROM embed_queue WHERE doc_id = ?", (doc_id,)
            ).fetchone()
            if row and row["status"] == "running":
                return "running"
            doc = conn.execute(
                "SELECT id FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
            if doc is None:
                return "not_found"
            if row:
                cur2 = conn.execute(
                    "UPDATE embed_queue SET status='pending', attempts=0, error=NULL, "
                    "started_at=NULL, completed_at=NULL WHERE doc_id=? AND status != 'running'",
                    (doc_id,)
                )
                if cur2.rowcount == 0:
                    return "running"
            else:
                count_row = conn.execute(
                    "SELECT COUNT(*) AS n FROM chunks WHERE doc_id=?", (doc_id,)
                ).fetchone()
                conn.execute(
                    "INSERT OR IGNORE INTO embed_queue (doc_id, chunks_count, priority) "
                    "VALUES (?,?,5)", (doc_id, count_row["n"])
                )
            conn.execute(
                "UPDATE documents SET embed_status='pending', embed_error=NULL WHERE id=?",
                (doc_id,)
            )
            conn.commit()
            return "ok"

    try:
        result = await asyncio.to_thread(_reset)
    except sqlite3.OperationalError as e:
        return JSONResponse({"error": f"DB not ready: {e}"}, status_code=503)

    if result == "running":
        return JSONResponse({"error": "Document is currently being embedded"}, status_code=400)
    if result == "not_found":
        return JSONResponse({"error": "Document not found"}, status_code=404)
    return JSONResponse({"ok": True, "doc_id": doc_id})


# ---------------------------------------------------------------------------
# Quality API routes
# ---------------------------------------------------------------------------

@mcp.custom_route("/quality-summary", methods=["GET"])
async def _route_quality_summary(request: Request) -> JSONResponse:
    """Return quality score summary: threshold, counts, avg_score, scan state."""
    try:
        return JSONResponse(await asyncio.to_thread(_get_quality_summary))
    except sqlite3.OperationalError:
        return JSONResponse({
            "threshold": 70, "below_count": 0, "total_docs": 0,
            "avg_score": None, "unscanned_count": 0, "scanning": False,
        })


@mcp.custom_route("/quality-articles", methods=["GET"])
async def _route_quality_articles(request: Request) -> JSONResponse:
    """Return documents with quality scores. ?status=below|all|unscanned&issue_code=X"""
    status = request.query_params.get("status", "below")
    issue_code = request.query_params.get("issue_code", "").strip()
    try:
        def _fetch():
            from format_checker import score_to_grade
            with _conn(load_vec=False) as conn:
                threshold_row = conn.execute(
                    "SELECT value FROM meta WHERE key='quality_threshold'"
                ).fetchone()
                threshold = int(threshold_row["value"]) if threshold_row else 70

                if status == "unscanned":
                    where = "WHERE d.quality_score IS NULL"
                elif status == "all":
                    where = ""
                else:  # "below"
                    where = f"WHERE d.quality_score IS NOT NULL AND d.quality_score < {threshold}"

                params = []
                if issue_code:
                    connector = "AND" if where else "WHERE"
                    where += (
                        f" {connector} EXISTS ("
                        "SELECT 1 FROM format_issues fi2 "
                        "WHERE fi2.doc_id = d.id AND fi2.issue_code = ? AND fi2.dismissed = 0)"
                    )
                    params.append(issue_code)

                rows = conn.execute(f"""
                    SELECT d.id, d.filepath, d.filename, d.title, d.doc_type,
                           d.quality_score,
                           COUNT(CASE WHEN fi.severity='error'   AND fi.dismissed=0 THEN 1 END) AS errors,
                           COUNT(CASE WHEN fi.severity='warning' AND fi.dismissed=0 THEN 1 END) AS warnings,
                           COUNT(CASE WHEN fi.severity='info'    AND fi.dismissed=0 THEN 1 END) AS infos
                    FROM documents d
                    LEFT JOIN format_issues fi ON fi.doc_id = d.id
                    {where}
                    GROUP BY d.id
                    ORDER BY d.quality_score ASC NULLS LAST, d.filename
                """, params).fetchall()

            result = []
            for r in rows:
                score = r["quality_score"]
                result.append({
                    "doc_id": r["id"],
                    "filename": r["filename"],
                    "title": r["title"],
                    "doc_type": r["doc_type"],
                    "quality_score": score,
                    "grade": score_to_grade(score) if score is not None else None,
                    "errors": r["errors"],
                    "warnings": r["warnings"],
                    "infos": r["infos"],
                })
            return {"articles": result, "threshold": threshold}

        return JSONResponse(await asyncio.to_thread(_fetch))
    except sqlite3.OperationalError:
        return JSONResponse({"articles": [], "threshold": 70})


@mcp.custom_route("/quality-issue-codes", methods=["GET"])
async def _route_quality_issue_codes(request: Request) -> JSONResponse:
    """Return distinct active issue codes present in the DB."""
    def _fetch():
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT DISTINCT issue_code FROM format_issues WHERE dismissed=0 ORDER BY issue_code"
            ).fetchall()
            return [r["issue_code"] for r in rows]
    try:
        return JSONResponse({"codes": await asyncio.to_thread(_fetch)})
    except sqlite3.OperationalError:
        return JSONResponse({"codes": []})


@mcp.custom_route("/format-issues", methods=["GET"])
async def _route_format_issues(request: Request) -> JSONResponse:
    """Return format issues for a document. ?doc_id=X&dismissed=false"""
    doc_id_str = request.query_params.get("doc_id", "")
    show_dismissed = request.query_params.get("dismissed", "false").lower() == "true"
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)

    def _fetch():
        with _conn(load_vec=False) as conn:
            dismissed_clause = "" if show_dismissed else "AND dismissed = 0"
            rows = conn.execute(
                f"""SELECT id, check_type, severity, issue_code, line_no,
                           description, ollama_suggestion, suggestion_applied, dismissed,
                           context_text
                    FROM format_issues
                    WHERE doc_id = ? {dismissed_clause}
                    ORDER BY
                        CASE severity WHEN 'error' THEN 1 WHEN 'warning' THEN 2 ELSE 3 END,
                        CASE WHEN line_no IS NULL THEN 9999999 ELSE line_no END""",
                (doc_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    try:
        return JSONResponse({"issues": await asyncio.to_thread(_fetch)})
    except sqlite3.OperationalError:
        return JSONResponse({"issues": []})


@mcp.custom_route("/quality-threshold", methods=["POST"])
async def _route_quality_threshold(request: Request) -> JSONResponse:
    """Save quality threshold to meta table. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    threshold = body.get("threshold")
    if not isinstance(threshold, int) or not (0 <= threshold <= 100):
        return JSONResponse({"error": "threshold must be an integer 0–100"}, status_code=400)
    with _conn(load_vec=False) as conn:
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('quality_threshold', ?)", (str(threshold),))
        conn.commit()
    return JSONResponse({"ok": True, "threshold": threshold})


@mcp.custom_route("/staleness-config", methods=["GET"])
async def _route_staleness_config_get(request: Request) -> JSONResponse:
    """Return current staleness_days setting."""
    with _conn(load_vec=False) as conn:
        row = conn.execute("SELECT value FROM meta WHERE key='staleness_days'").fetchone()
    return JSONResponse({"staleness_days": int(row["value"]) if row else 180})


@mcp.custom_route("/staleness-config", methods=["POST"])
async def _route_staleness_config_set(request: Request) -> JSONResponse:
    """Save staleness_days to meta. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    days = body.get("staleness_days")
    if not isinstance(days, int) or days < 1:
        return JSONResponse({"error": "staleness_days must be a positive integer"}, status_code=400)
    with _conn(load_vec=False) as conn:
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('staleness_days', ?)", (str(days),))
        conn.commit()
    return JSONResponse({"ok": True, "staleness_days": days})


@mcp.custom_route("/quality-check", methods=["POST"])
async def _route_quality_check(request: Request) -> JSONResponse:
    """Check one article and store results. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)

    def _run():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT id, filepath, filename, title, content, doc_type, tags, date_added "
                "FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
        if row is None:
            return None
        return _check_and_save_quality(dict(row))

    result = await asyncio.to_thread(_run)
    if result is None:
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    return JSONResponse({"ok": True, "doc_id": doc_id, **result})


@mcp.custom_route("/quality-check-all", methods=["POST"])
async def _route_quality_check_all(request: Request) -> JSONResponse:
    """Queue background re-check of all documents. Requires admin token."""
    global _QUALITY_SCAN_RUNNING
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    with _quality_scan_lock:
        if _QUALITY_SCAN_RUNNING:
            return JSONResponse({"error": "Validation already running"}, status_code=409)
        _QUALITY_SCAN_RUNNING = True

    def _count():
        with _conn(load_vec=False) as conn:
            return conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]

    try:
        n = await asyncio.to_thread(_count)
    except Exception:
        with _quality_scan_lock:
            _QUALITY_SCAN_RUNNING = False
        return JSONResponse({"error": "DB not ready"}, status_code=503)

    threading.Thread(target=_quality_scan_all_worker, daemon=True, name="quality-scan-all").start()
    return JSONResponse({"queued": n, "status": "running"}, status_code=202)


@mcp.custom_route("/quality-check-below-threshold", methods=["POST"])
async def _route_quality_check_below_threshold(request: Request) -> JSONResponse:
    """Queue background re-check of documents below the quality threshold only. Requires admin token."""
    global _QUALITY_SCAN_RUNNING
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    with _quality_scan_lock:
        if _QUALITY_SCAN_RUNNING:
            return JSONResponse({"error": "Validation already running"}, status_code=409)
        _QUALITY_SCAN_RUNNING = True

    def _count_below():
        with _conn(load_vec=False) as conn:
            threshold_row = conn.execute(
                "SELECT value FROM meta WHERE key='quality_threshold'"
            ).fetchone()
            threshold = int(threshold_row["value"] if threshold_row else 70)
            return conn.execute(
                "SELECT COUNT(*) FROM documents WHERE quality_score IS NULL OR quality_score < ?",
                (threshold,)
            ).fetchone()[0]

    try:
        n = await asyncio.to_thread(_count_below)
    except Exception:
        with _quality_scan_lock:
            _QUALITY_SCAN_RUNNING = False
        return JSONResponse({"error": "DB not ready"}, status_code=503)

    threading.Thread(
        target=_quality_scan_all_worker, args=(True,),
        daemon=True, name="quality-scan-below"
    ).start()
    return JSONResponse({"queued": n, "status": "running"}, status_code=202)


@mcp.custom_route("/quality-check-one/{doc_id}", methods=["POST"])
async def _route_quality_check_one(request: Request) -> JSONResponse:
    """Re-run quality check for a single document. Returns updated quality result."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        doc_id = int(request.path_params["doc_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid doc_id"}, status_code=400)

    def _sync():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT * FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
            if row is None:
                return None
            return _check_and_save_quality(dict(row))

    result = await asyncio.to_thread(_sync)
    if result is None:
        return JSONResponse({"error": "Not found"}, status_code=404)
    return JSONResponse({"ok": True, **result})


@mcp.custom_route("/auto-format-config", methods=["GET"])
async def _route_auto_format_config_get(request: Request) -> JSONResponse:
    """Return current auto-format-on-upload setting."""
    return JSONResponse({"enabled": _AUTO_FORMAT_ON_UPLOAD})


@mcp.custom_route("/auto-format-config", methods=["POST"])
async def _route_auto_format_config_post(request: Request) -> JSONResponse:
    """Save auto-format-on-upload setting. Requires admin token."""
    global _AUTO_FORMAT_ON_UPLOAD
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    enabled = bool(body.get("enabled", False))
    _AUTO_FORMAT_ON_UPLOAD = enabled
    await asyncio.to_thread(_save_auto_format_on_upload, enabled)
    return JSONResponse({"ok": True, "enabled": enabled})


@mcp.custom_route("/auto-format-all", methods=["POST"])
async def _route_auto_format_all(request: Request) -> JSONResponse:
    """Apply mdformat to all .md documents in the KB. Requires admin token."""
    global _AUTO_FORMAT_RUNNING
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        import mdformat  # type: ignore[import]
    except ImportError:
        return JSONResponse(
            {"error": "mdformat not installed — run: pip install mdformat mdformat-gfm"},
            status_code=501,
        )
    with _auto_format_lock:
        if _AUTO_FORMAT_RUNNING:
            return JSONResponse({"error": "Auto-format already running"}, status_code=409)
        _AUTO_FORMAT_RUNNING = True

    def _count_below_threshold():
        with _conn(load_vec=False) as conn:
            threshold_row = conn.execute(
                "SELECT value FROM meta WHERE key='quality_threshold'"
            ).fetchone()
            threshold = int(threshold_row["value"] if threshold_row else 70)
            return conn.execute(
                "SELECT COUNT(*) FROM documents "
                "WHERE LOWER(filepath) LIKE '%.md' "
                "AND filepath NOT LIKE '_uploaded/%' "
                "AND (quality_score IS NULL OR quality_score < ?)",
                (threshold,)
            ).fetchone()[0]

    try:
        n = await asyncio.to_thread(_count_below_threshold)
    except Exception:
        with _auto_format_lock:
            _AUTO_FORMAT_RUNNING = False
        return JSONResponse({"error": "DB not ready"}, status_code=503)

    threading.Thread(target=_auto_format_all_worker, daemon=True, name="auto-format-all").start()
    return JSONResponse({"queued": n, "status": "running"}, status_code=202)


_SMART_REFORMAT_STRUCTURAL_PROMPT = (
    "You are a Structural Linter for Markdown documents. "
    "Fix ONLY the heading hierarchy (#, ##, ###) and bullet/numbered list nesting. "
    "You MUST preserve all original words, URLs, code blocks, and technical terms "
    "exactly as written. Do not add metadata, introductions, or conclusions. "
    "Do not rephrase, summarise, or improve any sentence. "
    "Output ONLY the corrected Markdown with no commentary.\n\n"
)


def _run_smart_reformat(doc_id: int) -> tuple[str, str] | None:
    """Single point of code for the smart-reformat pipeline.

    Runs synchronously — call via asyncio.to_thread from async routes or
    directly from background worker threads.

    Returns (original, reformatted) or None on unrecoverable failure.
    """
    import re

    try:
        import mdformat as _mdformat  # type: ignore[import]
    except ImportError:
        _logger.warning("smart-reformat: mdformat not installed")
        return None

    with _conn() as conn:
        row = conn.execute(
            "SELECT filepath, content FROM documents WHERE id = ?", (doc_id,)
        ).fetchone()
    if not row:
        return None

    filepath, db_content = row
    try:
        original = Path(filepath).read_text(encoding="utf-8")
    except OSError:
        original = db_content or ""

    # Step 1: mdformat pre-clean — handles 80% of mechanical issues in milliseconds
    try:
        pre_cleaned = _mdformat.text(original, extensions=["gfm"], options={"wrap": "keep"})
    except Exception:
        pre_cleaned = original

    # Step 2: split by H1/H2 boundaries (lookahead keeps delimiter on right side)
    parts = re.split(r"(?=^#{1,2}\s)", pre_cleaned, flags=re.MULTILINE)
    sections = [p for p in parts if p.strip()] or [pre_cleaned]

    # Step 3: Ollama structural pass per section
    reformatted_sections: list[str] = []
    for section in sections:
        result = _sync_ollama_generate(_SMART_REFORMAT_STRUCTURAL_PROMPT + section, 30.0)
        reformatted_sections.append(result if result else section)

    # Step 4: stitch + final mdformat pass
    stitched = "\n\n".join(reformatted_sections)
    try:
        reformatted = _mdformat.text(stitched, extensions=["gfm"], options={"wrap": "keep"})
    except Exception:
        reformatted = stitched

    return original, reformatted


def _smart_reformat_all_worker() -> None:
    """Background worker for /smart-reformat-all: run smart-reformat on below-threshold articles."""
    global _SMART_REFORMAT_RUNNING
    try:
        import mdformat  # type: ignore[import]  # noqa: F401 — bail early if missing
    except ImportError:
        _logger.warning("smart-reformat-all: mdformat not installed — worker exiting")
        with _smart_reformat_lock:
            _SMART_REFORMAT_RUNNING = False
        return

    try:
        with _conn(load_vec=False) as conn:
            threshold_row = conn.execute(
                "SELECT value FROM meta WHERE key='quality_threshold'"
            ).fetchone()
            threshold = int(threshold_row["value"] if threshold_row else 70)
            rows = conn.execute(
                """SELECT id, filepath FROM documents
                   WHERE filepath LIKE '%.md'
                     AND filepath NOT LIKE '%/_uploaded/%'
                     AND (quality_score IS NULL OR quality_score < ?)
                   ORDER BY id""",
                (threshold,),
            ).fetchall()

        total = len(rows)
        _SMART_REFORMAT_PROGRESS.update({"current": 0, "total": total})
        reformatted_count = 0

        for i, row in enumerate(rows):
            result = _run_smart_reformat(row["id"])
            if result is not None:
                original, reformatted = result
                if reformatted != original:
                    try:
                        Path(row["filepath"]).write_text(reformatted, encoding="utf-8")
                        with _conn(load_vec=False) as conn2:
                            conn2.execute(
                                "UPDATE documents SET content = ? WHERE id = ?",
                                (reformatted, row["id"]),
                            )
                            full_row = conn2.execute(
                                "SELECT * FROM documents WHERE id = ?", (row["id"],)
                            ).fetchone()
                        if full_row:
                            _check_and_save_quality(dict(full_row))
                        reformatted_count += 1
                    except Exception as exc:
                        _logger.warning(f"smart-reformat-all: write failed '{row['filepath']}': {exc}")
            _SMART_REFORMAT_PROGRESS["current"] = i + 1

        _SMART_REFORMAT_PROGRESS["changed"] = reformatted_count
        _logger.info(f"smart-reformat-all complete — {reformatted_count} article(s) changed")
    except Exception as exc:
        _logger.warning(f"smart-reformat-all failed: {exc}")
    finally:
        _SMART_REFORMAT_PROGRESS["current"] = 0
        # total and changed preserved so the completion poll can display accurate results;
        # both are reset at the start of the next run by the route handler and worker.
        with _smart_reformat_lock:
            _SMART_REFORMAT_RUNNING = False


@mcp.custom_route("/smart-reformat", methods=["POST"])
async def _route_smart_reformat(request: Request) -> JSONResponse:
    """Preview smart-reformat for a single article. Returns {original, reformatted}."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "Ollama not configured."}, status_code=400)

    try:
        import mdformat  # type: ignore[import]  # noqa: F401
    except ImportError:
        return JSONResponse(
            {"error": "mdformat not installed. Run: pip install mdformat mdformat-gfm"},
            status_code=501,
        )

    params = dict(request.query_params)
    try:
        doc_id = int(params.get("doc_id", 0))
    except ValueError:
        doc_id = 0
    if not doc_id:
        return JSONResponse({"error": "doc_id required."}, status_code=400)

    result = await asyncio.to_thread(_run_smart_reformat, doc_id)
    if result is None:
        return JSONResponse({"error": "Article not found or reformat failed."}, status_code=404)

    original, reformatted = result
    return JSONResponse({"original": original, "reformatted": reformatted})


@mcp.custom_route("/smart-reformat-all", methods=["POST"])
async def _route_smart_reformat_all(request: Request) -> JSONResponse:
    """Batch-run smart-reformat on all below-threshold .md articles."""
    global _SMART_REFORMAT_RUNNING
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "Ollama not configured."}, status_code=400)

    try:
        import mdformat  # type: ignore[import]  # noqa: F401
    except ImportError:
        return JSONResponse(
            {"error": "mdformat not installed. Run: pip install mdformat mdformat-gfm"},
            status_code=501,
        )

    with _smart_reformat_lock:
        if _SMART_REFORMAT_RUNNING:
            return JSONResponse({"error": "Already running."}, status_code=409)
        _SMART_REFORMAT_RUNNING = True

    try:
        with _conn(load_vec=False) as conn:
            threshold_row = conn.execute(
                "SELECT value FROM meta WHERE key='quality_threshold'"
            ).fetchone()
            threshold = int(threshold_row["value"] if threshold_row else 70)
            n = conn.execute(
                """SELECT COUNT(*) FROM documents
                   WHERE filepath LIKE '%.md'
                     AND filepath NOT LIKE '%/_uploaded/%'
                     AND (quality_score IS NULL OR quality_score < ?)""",
                (threshold,),
            ).fetchone()[0]
    except Exception as exc:
        _logger.error("smart-reformat-all: startup query failed — %s", exc, exc_info=True)
        with _smart_reformat_lock:
            _SMART_REFORMAT_RUNNING = False
        return JSONResponse({"error": f"DB error: {exc}"}, status_code=503)

    _SMART_REFORMAT_PROGRESS["changed"] = 0
    threading.Thread(
        target=_smart_reformat_all_worker, daemon=True, name="smart-reformat-all"
    ).start()
    return JSONResponse({"queued": n, "status": "running"}, status_code=202)


@mcp.custom_route("/smart-reformat-status", methods=["GET"])
async def _route_smart_reformat_status(request: Request) -> JSONResponse:
    """Return whether the smart-reformat-all batch is running, with progress counters."""
    return JSONResponse({
        "running": _SMART_REFORMAT_RUNNING,
        "current": _SMART_REFORMAT_PROGRESS["current"],
        "total": _SMART_REFORMAT_PROGRESS["total"],
        "changed": _SMART_REFORMAT_PROGRESS["changed"],
    })


@mcp.custom_route("/auto-format-status", methods=["GET"])
async def _route_auto_format_status(request: Request) -> JSONResponse:
    """Return whether the auto-format-all batch is running, with progress counters."""
    return JSONResponse({
        "running": _AUTO_FORMAT_RUNNING,
        "current": _AUTO_FORMAT_PROGRESS["current"],
        "total": _AUTO_FORMAT_PROGRESS["total"],
    })


@mcp.custom_route("/quality-scan-last-results", methods=["GET"])
async def _route_quality_scan_last_results(request: Request) -> JSONResponse:
    """Return results from the last completed quality scan run."""
    return JSONResponse({"results": _QUALITY_SCAN_LAST_RESULTS, "ran_at": _QUALITY_SCAN_RAN_AT})


@mcp.custom_route("/auto-format-last-results", methods=["GET"])
async def _route_auto_format_last_results(request: Request) -> JSONResponse:
    """Return results from the last completed auto-format run."""
    return JSONResponse({"results": _AUTO_FORMAT_LAST_RESULTS, "ran_at": _AUTO_FORMAT_RAN_AT})


@mcp.custom_route("/article-history", methods=["GET"])
async def _route_article_history_list(request: Request) -> JSONResponse:
    """Return last 10 history entries for a document. ?doc_id=X."""
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)

    def _fetch():
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT id, changed_at, content_before, content_after "
                "FROM article_history WHERE doc_id = ? ORDER BY id DESC LIMIT 10",
                (doc_id,)
            ).fetchall()
            result = []
            for row in rows:
                before_split = (row["content_before"] or "").splitlines()
                after_split  = (row["content_after"]  or "").splitlines()
                bc = collections.Counter(before_split)
                ac = collections.Counter(after_split)
                added   = sum(max(0, ac[l] - bc[l]) for l in ac)
                removed = sum(max(0, bc[l] - ac[l]) for l in bc)
                result.append({
                    "id": row["id"],
                    "changed_at": row["changed_at"],
                    "diff_lines_added": added,
                    "diff_lines_removed": removed,
                })
            return result

    entries = await asyncio.to_thread(_fetch)
    return JSONResponse(entries)


@mcp.custom_route("/article-history/{hid}", methods=["GET"])
async def _route_article_history_entry(request: Request) -> JSONResponse:
    """Return full before/after content for one history entry."""
    hid_str = request.path_params.get("hid", "")
    if not str(hid_str).isdigit():
        return JSONResponse({"error": "Invalid history id"}, status_code=400)
    hid = int(hid_str)

    def _fetch():
        with _conn(load_vec=False) as conn:
            return conn.execute(
                "SELECT id, changed_at, content_before, content_after "
                "FROM article_history WHERE id = ?",
                (hid,)
            ).fetchone()

    row = await asyncio.to_thread(_fetch)
    if row is None:
        return JSONResponse({"error": "History entry not found"}, status_code=404)
    return JSONResponse({
        "id": row["id"],
        "changed_at": row["changed_at"],
        "content_before": row["content_before"],
        "content_after": row["content_after"],
    })


@mcp.custom_route("/quality-generate-suggestions", methods=["POST"])
async def _route_quality_generate_suggestions(request: Request) -> JSONResponse:
    """Run Ollama on top WARNING/ERROR issues for one doc. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "Ollama not configured"}, status_code=503)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)

    def _fetch_content():
        with _conn(load_vec=False) as conn:
            return conn.execute(
                "SELECT content FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()

    row = await asyncio.to_thread(_fetch_content)
    if row is None:
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    content = row["content"]

    def _fetch_issues():
        with _conn(load_vec=False) as conn:
            return conn.execute(
                "SELECT id, issue_code, severity, description, line_no "
                "FROM format_issues "
                "WHERE doc_id = ? AND dismissed = 0 AND suggestion_applied = 0 "
                "  AND ollama_suggestion IS NULL "
                "  AND severity IN ('error','warning') "
                "ORDER BY CASE severity WHEN 'error' THEN 1 ELSE 2 END, "
                "         CASE WHEN line_no IS NULL THEN 9999999 ELSE line_no END "
                "LIMIT 3",
                (doc_id,)
            ).fetchall()

    candidates = await asyncio.to_thread(_fetch_issues)
    updated = 0
    for issue_row in candidates:
        suggestion = await _ollama_suggest_issue(
            issue_row["issue_code"], issue_row["severity"],
            issue_row["description"], issue_row["line_no"], content
        )
        if suggestion:
            def _save(iid=issue_row["id"], s=suggestion):
                with _conn(load_vec=False) as conn:
                    conn.execute(
                        "UPDATE format_issues SET ollama_suggestion = ? WHERE id = ?",
                        (s, iid)
                    )
                    conn.commit()
            await asyncio.to_thread(_save)
            updated += 1

    def _fetch_all():
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT id, check_type, severity, issue_code, line_no, "
                "description, ollama_suggestion, suggestion_applied, dismissed "
                "FROM format_issues WHERE doc_id = ? AND dismissed = 0 "
                "ORDER BY CASE severity WHEN 'error' THEN 1 WHEN 'warning' THEN 2 ELSE 3 END",
                (doc_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    issues = await asyncio.to_thread(_fetch_all)
    return JSONResponse({"ok": True, "suggestions_added": updated, "issues": issues})


async def _ollama_suggest_issue(
    issue_code: str, severity: str, description: str,
    line_no: int | None, content: str,
) -> str | None:
    """Call Ollama to produce a corrected full-file version fixing one issue. Returns None on failure."""
    try:
        import ollama as _ollama
        excerpt = _extract_excerpt(content, line_no)
        prompt = (
            f"You are correcting a developer knowledge base article written in Markdown.\n\n"
            f"Issue to fix: {issue_code} ({severity})\n"
            f"Description: {description}\n"
            f"Location: line {line_no or 'unknown'}\n\n"
            f"Relevant excerpt around the issue:\n---\n{excerpt}\n---\n\n"
            f"Full article:\n---\n{content}\n---\n\n"
            f"Return the COMPLETE corrected article with ONLY the above issue fixed. "
            f"Do not add, remove, or change any other content. "
            f"Return only the raw file content — no explanation, no code fences, no preamble."
        )
        client = _ollama.Client(host=_OLLAMA_HOST, timeout=60)
        resp = client.generate(model=_OLLAMA_MODEL, prompt=prompt)
        raw = resp.response if hasattr(resp, "response") else str(resp)
        return raw.strip() or None
    except Exception:
        return None


def _extract_excerpt(content: str, line_no: int | None, window: int = 10) -> str:
    """Return ±window lines around line_no from content."""
    lines = content.splitlines()
    if line_no is None or line_no < 1:
        return "\n".join(lines[:20])
    idx = line_no - 1
    start = max(0, idx - window)
    end = min(len(lines), idx + window + 1)
    return "\n".join(lines[start:end])


@mcp.custom_route("/format-issues/dismiss", methods=["POST"])
async def _route_format_issues_dismiss(request: Request) -> JSONResponse:
    """Mark one issue as dismissed. ?issue_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    issue_id_str = request.query_params.get("issue_id", "")
    if not issue_id_str or not issue_id_str.isdigit():
        return JSONResponse({"error": "issue_id query param required"}, status_code=400)
    issue_id = int(issue_id_str)

    def _dismiss():
        with _conn(load_vec=False) as conn:
            n = conn.execute(
                "UPDATE format_issues SET dismissed=1, dismissed_at=datetime('now','utc') WHERE id=?",
                (issue_id,)
            ).rowcount
            conn.commit()
            return n

    n = await asyncio.to_thread(_dismiss)
    if n == 0:
        return JSONResponse({"error": f"Issue {issue_id} not found"}, status_code=404)
    return JSONResponse({"ok": True, "issue_id": issue_id})


@mcp.custom_route("/format-issues/apply", methods=["POST"])
async def _route_format_issues_apply(request: Request) -> JSONResponse:
    """Apply Ollama suggestion to file. ?issue_id=X&confirm=true. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    issue_id_str = request.query_params.get("issue_id", "")
    if not issue_id_str or not issue_id_str.isdigit():
        return JSONResponse({"error": "issue_id query param required"}, status_code=400)
    issue_id = int(issue_id_str)
    confirm = request.query_params.get("confirm", "false").lower() == "true"

    def _load():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT fi.id, fi.issue_code, fi.doc_id, fi.ollama_suggestion, "
                "       d.filepath "
                "FROM format_issues fi JOIN documents d ON d.id = fi.doc_id "
                "WHERE fi.id = ?", (issue_id,)
            ).fetchone()
            return dict(row) if row else None

    issue = await asyncio.to_thread(_load)
    if issue is None:
        return JSONResponse({"error": f"Issue {issue_id} not found"}, status_code=404)
    if not issue["ollama_suggestion"]:
        return JSONResponse({"error": "No suggestion available for this issue"}, status_code=422)

    suggestion = issue["ollama_suggestion"]
    filepath = REPO_ROOT / issue["filepath"]
    if not filepath.exists():
        return JSONResponse({"error": f"Article file not found: {issue['filepath']}"}, status_code=404)

    original = filepath.read_text(encoding="utf-8")
    if len(suggestion) < 0.3 * len(original):
        return JSONResponse({"error": "Suggestion is less than 30% of the original — Ollama likely truncated the file. Regenerate or use the Fix Form instead."}, status_code=422)
    if len(suggestion) > 3 * len(original):
        return JSONResponse({"error": "Suggestion unexpectedly large. Manual review required."}, status_code=422)

    if not confirm:
        import difflib as _difflib
        diff = "\n".join(_difflib.unified_diff(
            original.splitlines(), suggestion.splitlines(),
            fromfile="original", tofile="suggested", lineterm=""
        ))
        return JSONResponse({"diff": diff})

    # Apply with safety guards
    bak_path = filepath.with_suffix(filepath.suffix + ".bak")
    bak_path.write_text(original, encoding="utf-8")
    try:
        filepath.write_text(suggestion, encoding="utf-8")
        # Re-validate — check the same issue_code is gone
        from format_checker import check_article, compute_score
        def _reload_row():
            with _conn(load_vec=False) as conn:
                return conn.execute(
                    "SELECT doc_type, tags, filepath, title, date_added FROM documents WHERE id=?",
                    (issue["doc_id"],)
                ).fetchone()
        doc_row = await asyncio.to_thread(_reload_row)
        new_issues = check_article(
            content=suggestion,
            doc_type=doc_row["doc_type"],
            tags=doc_row.get("tags"),
            filepath=doc_row["filepath"],
            title=doc_row.get("title", ""),
            date_added=doc_row.get("date_added", ""),
            repo_root=str(REPO_ROOT),
        )
        if any(i.issue_code == issue["issue_code"] for i in new_issues):
            filepath.write_text(original, encoding="utf-8")
            bak_path.unlink(missing_ok=True)
            return JSONResponse({
                "error": "Suggestion did not fix the issue — original restored automatically."
            }, status_code=422)

        def _mark_applied():
            with _conn(load_vec=False) as conn:
                conn.execute(
                    "UPDATE format_issues SET suggestion_applied=1, dismissed=1 WHERE id=?",
                    (issue_id,)
                )
                conn.commit()
        await asyncio.to_thread(_mark_applied)
        return JSONResponse({"applied": True, "backup": str(bak_path)})
    except Exception as exc:
        if filepath.exists() and bak_path.exists():
            filepath.write_text(bak_path.read_text(encoding="utf-8"), encoding="utf-8")
            bak_path.unlink(missing_ok=True)
        return JSONResponse({"error": f"Apply failed: {exc}"}, status_code=500)


@mcp.custom_route("/doc-format-preview", methods=["GET"])
async def _route_doc_format_preview(request: Request) -> JSONResponse:
    """Return unified diff of mdformat changes for a document. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)
    try:
        import mdformat  # type: ignore[import]
    except ImportError:
        return JSONResponse({"error": "mdformat not installed — run: pip install mdformat mdformat-gfm"}, status_code=501)

    def _read_doc() -> dict | None:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT content FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
        return dict(row) if row else None

    row = await asyncio.to_thread(_read_doc)
    if row is None:
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)

    content = row["content"] or ""
    try:
        formatted = mdformat.text(content, extensions=["gfm"], options={"wrap": "keep"})
    except Exception as exc:
        return JSONResponse({"error": f"mdformat failed: {exc}"}, status_code=500)

    if formatted == content:
        return JSONResponse({"doc_id": doc_id, "diff": "", "changed": False})

    import difflib
    diff_lines = list(difflib.unified_diff(
        content.splitlines(keepends=True),
        formatted.splitlines(keepends=True),
        fromfile="original",
        tofile="formatted",
        n=3,
    ))
    diff_text = "".join(diff_lines)
    _MAX_BEFORE_AFTER_CHARS = 200_000
    if len(content) > _MAX_BEFORE_AFTER_CHARS:
        return JSONResponse({"doc_id": doc_id, "diff": diff_text, "changed": True, "content_too_large": True})
    return JSONResponse({
        "doc_id": doc_id, "diff": diff_text, "changed": True,
        "original": content, "formatted": formatted,
    })


@mcp.custom_route("/doc-format-apply", methods=["POST"])
async def _route_doc_format_apply(request: Request) -> JSONResponse:
    """Apply mdformat to document, write to disk, re-run quality check. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)
    try:
        import mdformat  # type: ignore[import]
    except ImportError:
        return JSONResponse({"error": "mdformat not installed — run: pip install mdformat mdformat-gfm"}, status_code=501)

    def _write_formatted() -> tuple[dict | None, str | None]:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT id, filepath, filename, title, content, doc_type, tags, date_added "
                "FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
        if row is None:
            return None, "not_found"
        row_dict = dict(row)
        content = row_dict["content"] or ""
        try:
            formatted = mdformat.text(content, extensions=["gfm"], options={"wrap": "keep"})
        except Exception as exc:
            return None, f"mdformat_error:{exc}"
        if formatted == content:
            return row_dict, None
        resolved = (REPO_ROOT / row_dict["filepath"]).resolve()
        if not resolved.is_relative_to(REPO_ROOT.resolve()):
            return None, "invalid_path"
        try:
            resolved.write_text(formatted, encoding="utf-8")
        except Exception as exc:
            return None, f"write_error:{exc}"
        with _conn(load_vec=False) as conn:
            conn.execute("UPDATE documents SET content = ? WHERE id = ?", (formatted, doc_id))
            conn.commit()
        row_dict["content"] = formatted
        return row_dict, None

    row_dict, err = await asyncio.to_thread(_write_formatted)
    if err == "not_found":
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    if err == "invalid_path":
        return JSONResponse({"error": "Invalid document path"}, status_code=400)
    if err and err.startswith("mdformat_error:"):
        return JSONResponse({"error": err[len("mdformat_error:"):]}, status_code=500)
    if err and err.startswith("write_error:"):
        return JSONResponse({"error": err[len("write_error:"):]}, status_code=500)
    quality = _check_and_save_quality(row_dict)
    return JSONResponse({"ok": True, "doc_id": doc_id, "quality": quality})


@mcp.custom_route("/article-content", methods=["GET"])
async def _route_article_content_get(request: Request) -> JSONResponse:
    """Return the raw markdown content for a document. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)

    def _read():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT id, filepath, title, content FROM documents WHERE id = ?",
                (doc_id,)
            ).fetchone()
        return dict(row) if row else None

    doc = await asyncio.to_thread(_read)
    if doc is None:
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    return JSONResponse({"doc_id": doc_id, "filepath": doc["filepath"],
                         "title": doc["title"] or "", "content": doc["content"] or ""})


@mcp.custom_route("/article-content", methods=["POST"])
async def _route_article_content_post(request: Request) -> JSONResponse:
    """Write edited content to disk + update DB + re-run quality check. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    new_content = str(body.get("content", ""))
    if len(new_content.strip()) < 10:
        return JSONResponse({"error": "content too short"}, status_code=422)

    # Fetch filepath to check extension before applying auto-format
    def _get_filepath() -> str | None:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT filepath FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
        return row["filepath"] if row else None

    filepath = await asyncio.to_thread(_get_filepath)
    if filepath is None:
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)

    # Auto-format .md content if the setting is enabled
    if Path(filepath).suffix.lower() == ".md" and _AUTO_FORMAT_ON_UPLOAD:
        try:
            import mdformat  # type: ignore[import]
            new_content = mdformat.text(new_content, extensions=["gfm"], options={"wrap": "keep"})
        except Exception:
            pass  # mdformat not installed or failed — save as-is

    def _write_and_check():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT id, filepath, filename, title, doc_type, tags, date_added "
                "FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
        if row is None:
            return None, "not_found"
        row_dict = dict(row)
        resolved = (REPO_ROOT / row_dict["filepath"]).resolve()
        if not resolved.is_relative_to(REPO_ROOT.resolve()):
            return None, "invalid_path"
        # Read content_before BEFORE writing (needed for history record)
        with _conn(load_vec=False) as conn:
            current_row = conn.execute(
                "SELECT content FROM documents WHERE id = ?", (doc_id,)
            ).fetchone()
            content_before = current_row["content"] if current_row else ""
        # Write file first — if this fails, no history entry is recorded
        try:
            resolved.write_text(new_content, encoding="utf-8")
        except Exception as exc:
            return None, f"write_error:{exc}"
        # File write succeeded — update DB + write history atomically
        with _conn(load_vec=False) as conn:
            conn.execute("UPDATE documents SET content = ? WHERE id = ?", (new_content, doc_id))
            conn.execute(
                "INSERT INTO article_history (doc_id, content_before, content_after) VALUES (?, ?, ?)",
                (doc_id, content_before, new_content)
            )
            conn.execute(
                """DELETE FROM article_history WHERE doc_id = ?
                   AND id NOT IN (
                       SELECT id FROM article_history WHERE doc_id = ?
                       ORDER BY id DESC LIMIT 10
                   )""",
                (doc_id, doc_id)
            )
            conn.commit()
        row_dict["content"] = new_content  # must be keyed "content" for _check_and_save_quality
        quality = _check_and_save_quality(row_dict)
        return quality, None

    quality, err = await asyncio.to_thread(_write_and_check)
    if err == "not_found":
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    if err == "invalid_path":
        return JSONResponse({"error": "Invalid filepath"}, status_code=400)
    if err and err.startswith("write_error:"):
        return JSONResponse({"error": err[len("write_error:"):]}, status_code=500)
    resp: dict = {"ok": True, "doc_id": doc_id, "quality": quality}
    if quality is None:
        resp["quality_warning"] = "File saved but quality check failed — score not updated"
    return JSONResponse(resp)


_ALLOWED_META_FIELDS = {"tags", "date_added", "doc_type", "title"}


def _update_doc_and_recheck(doc_id: int, doc_type: str | None = None) -> None:
    """Apply doc_type to a document's DB row then re-run the quality checker.
    Extracted so both _route_doc_metadata and /organize/apply can share the logic."""
    with _conn(load_vec=False) as conn:
        if doc_type is not None:
            conn.execute("UPDATE documents SET doc_type=? WHERE id=?", (doc_type, doc_id))
            conn.commit()
        row = conn.execute(
            "SELECT id, filepath, filename, content, doc_type, tags, title, date_added "
            "FROM documents WHERE id = ?",
            (doc_id,),
        ).fetchone()
    if row:
        _check_and_save_quality(dict(row))


@mcp.custom_route("/doc-types", methods=["GET"])
async def _route_get_doc_types(request: Request) -> JSONResponse:
    """Return all distinct doc_type values from the documents table, merged with the fallback list."""
    try:
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT DISTINCT doc_type FROM documents ORDER BY doc_type"
            ).fetchall()
        db_types = [r["doc_type"] for r in rows if r["doc_type"]]
        merged = sorted(set(_FALLBACK_DOC_TYPES) | set(db_types))
        return JSONResponse({"doc_types": merged})
    except Exception as exc:
        _logger.warning(f"GET /doc-types failed: {exc}")
        return JSONResponse({"doc_types": _FALLBACK_DOC_TYPES})


@mcp.custom_route("/doc-metadata", methods=["POST"])
async def _route_doc_metadata(request: Request) -> JSONResponse:
    """Update metadata fields for a document + re-run quality check. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    # Filter to whitelisted keys only — column names are interpolated into SQL
    updates = {k: v for k, v in body.items() if k in _ALLOWED_META_FIELDS and isinstance(v, str)}
    if not updates:
        return JSONResponse({"error": "No valid fields to update"}, status_code=422)

    def _update_and_check():
        with _conn(load_vec=False) as conn:
            exists = conn.execute("SELECT 1 FROM documents WHERE id = ?", (doc_id,)).fetchone()
            if exists is None:
                return None, "not_found"
            set_clause = ", ".join(f"{col} = ?" for col in updates)
            values = list(updates.values()) + [doc_id]
            conn.execute(f"UPDATE documents SET {set_clause} WHERE id = ?", values)
            conn.commit()
            row = conn.execute(
                "SELECT id, filepath, filename, content, doc_type, tags, title, date_added "
                "FROM documents WHERE id = ?",
                (doc_id,),
            ).fetchone()
        quality = _check_and_save_quality(dict(row))
        return quality, None

    quality, err = await asyncio.to_thread(_update_and_check)
    if err == "not_found":
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    resp: dict = {"ok": True, "doc_id": doc_id, "quality": quality}
    if quality is None:
        resp["quality_warning"] = "Metadata saved but quality check failed — score not updated"
    return JSONResponse(resp)


@mcp.custom_route("/doc-fix-sections", methods=["POST"])
async def _route_doc_fix_sections(request: Request) -> JSONResponse:
    """Append missing sections to a document + re-run quality check. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    sections = body.get("sections", [])
    if not isinstance(sections, list) or not sections:
        return JSONResponse({"error": "sections must be a non-empty list"}, status_code=422)
    for s in sections:
        if not isinstance(s, dict) or not s.get("heading") or not isinstance(s.get("content"), str):
            return JSONResponse({"error": "Each section must have heading and content"}, status_code=422)
        if not s["heading"].startswith("## ") or len(s["heading"]) <= 3:
            return JSONResponse(
                {"error": f"heading must start with '## ' — got: {s['heading']!r}"},
                status_code=422,
            )
        if not s["content"].strip():
            return JSONResponse(
                {"error": f"Section '{s['heading']}' has empty content — provide body text"},
                status_code=422,
            )

    def _append_and_check():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT id, filepath, filename, content, doc_type, tags, title, date_added "
                "FROM documents WHERE id = ?",
                (doc_id,),
            ).fetchone()
        if row is None:
            return None, "not_found", 0
        row_dict = dict(row)

        # Path traversal guard — must run unconditionally, even when applied == 0
        resolved = (REPO_ROOT / row_dict["filepath"]).resolve()
        if not resolved.is_relative_to(REPO_ROOT.resolve()):
            return None, "invalid_path", 0

        current = row_dict["content"] or ""

        # Build set of existing H2 headings using line-start matching (mirrors _h2_headings in format_checker.py)
        existing_headings = set()
        for line in current.splitlines():
            if line.startswith("## "):
                existing_headings.add(line[3:].strip().lower())

        new_content = current.rstrip()
        applied = 0
        for s in sections:
            heading_text = s["heading"][3:].strip().lower()
            if heading_text in existing_headings:
                continue
            new_content += f"\n\n{s['heading']}\n\n{s['content'].strip()}\n"
            existing_headings.add(heading_text)
            applied += 1

        if applied == 0:
            return row_dict, None, 0  # all sections already present; re-check quality without writing

        try:
            resolved.write_text(new_content, encoding="utf-8")
        except Exception as exc:
            return None, f"write_error:{exc}", 0
        with _conn(load_vec=False) as conn:
            conn.execute("UPDATE documents SET content = ? WHERE id = ?", (new_content, doc_id))
            conn.commit()
        row_dict["content"] = new_content
        return row_dict, None, applied

    row_dict, err, applied = await asyncio.to_thread(_append_and_check)
    if err == "not_found":
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    if err == "invalid_path":
        return JSONResponse({"error": "Invalid filepath"}, status_code=400)
    if err and err.startswith("write_error:"):
        return JSONResponse({"error": err[len("write_error:"):]}, status_code=500)
    quality = _check_and_save_quality(row_dict)
    resp: dict = {"ok": True, "doc_id": doc_id, "sections_applied": applied, "quality": quality}
    if applied == 0:
        resp["note"] = "all sections already present"
    if quality is None:
        resp["quality_warning"] = "Sections saved but quality check failed — score not updated"
    return JSONResponse(resp)


_CODE_FENCE_LANG_SAFE = re.compile(r"^[a-zA-Z0-9+#\-]{1,20}$")


@mcp.custom_route("/doc-fix-code-fence", methods=["POST"])
async def _route_doc_fix_code_fence(request: Request) -> JSONResponse:
    """Add language tags to unlabeled code fences at specific lines. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id query param required"}, status_code=400)
    doc_id = int(doc_id_str)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    fences = body.get("fences", [])
    if not isinstance(fences, list) or not fences:
        return JSONResponse({"error": "fences must be a non-empty list"}, status_code=422)
    for f in fences:
        if not isinstance(f, dict) or not isinstance(f.get("line_no"), int) or not isinstance(f.get("language"), str):
            return JSONResponse({"error": "Each fence must have line_no (int) and language (str)"}, status_code=422)
        if not _CODE_FENCE_LANG_SAFE.match(f["language"].strip()):
            return JSONResponse({"error": f"Invalid language tag: {f['language']!r} — use alphanumeric only"}, status_code=422)

    def _patch_and_check():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT id, filepath, filename, content, doc_type, tags, title, date_added "
                "FROM documents WHERE id = ?",
                (doc_id,),
            ).fetchone()
        if row is None:
            return None, "not_found", 0
        row_dict = dict(row)
        resolved = (REPO_ROOT / row_dict["filepath"]).resolve()
        if not resolved.is_relative_to(REPO_ROOT.resolve()):
            return None, "invalid_path", 0

        lines = (row_dict["content"] or "").splitlines(keepends=True)
        applied = 0
        for f in fences:
            ln = f["line_no"] - 1  # convert to 0-based
            lang = f["language"].strip()
            if 0 <= ln < len(lines):
                stripped = lines[ln].rstrip("\r\n")
                if stripped == "```":  # only patch bare fences
                    newline_char = lines[ln][len(stripped):]
                    lines[ln] = f"```{lang}{newline_char}"
                    applied += 1

        if applied == 0:
            return row_dict, None, 0

        new_content = "".join(lines)
        try:
            resolved.write_text(new_content, encoding="utf-8")
        except Exception as exc:
            return None, f"write_error:{exc}", 0
        with _conn(load_vec=False) as conn:
            conn.execute("UPDATE documents SET content = ? WHERE id = ?", (new_content, doc_id))
            conn.commit()
        row_dict["content"] = new_content
        return row_dict, None, applied

    row_dict, err, applied = await asyncio.to_thread(_patch_and_check)
    if err == "not_found":
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
    if err == "invalid_path":
        return JSONResponse({"error": "Invalid filepath"}, status_code=400)
    if err and err.startswith("write_error:"):
        return JSONResponse({"error": err[len("write_error:"):]}, status_code=500)
    quality = _check_and_save_quality(row_dict)
    resp: dict = {"ok": True, "doc_id": doc_id, "fences_applied": applied, "quality": quality}
    if applied == 0:
        resp["note"] = "no bare ``` fences found at the specified lines"
    if quality is None:
        resp["quality_warning"] = "Fences patched but quality check failed — score not updated"
    return JSONResponse(resp)


# ---------------------------------------------------------------------------
# Suggest helpers (Ollama-powered, all sync → called via asyncio.to_thread)
# ---------------------------------------------------------------------------

def _find_example_sections(conn, heading_keyword: str, doc_type: str, exclude_doc_id: int, limit: int = 3) -> list:
    """Find chunks from same doc_type articles whose heading_path contains the keyword."""
    try:
        return conn.execute(
            """SELECT c.id AS chunk_id, c.heading_path, c.chunk_text,
                      d.title, d.filepath
               FROM chunks c
               JOIN documents d ON c.doc_id = d.id
               WHERE c.heading_path LIKE ?
                 AND d.doc_type = ?
                 AND c.doc_id != ?
               ORDER BY c.id
               LIMIT ?""",
            (f"%{heading_keyword}%", doc_type, exclude_doc_id, limit),
        ).fetchall()
    except Exception:
        return []


def _sync_ollama_generate(prompt: str, timeout_s: float = 20.0) -> str | None:
    """Shared sync Ollama call. Returns stripped response or None."""
    if not _OLLAMA_MODEL:
        return None
    try:
        import ollama as _ollama
        client = _ollama.Client(host=_OLLAMA_HOST, timeout=timeout_s)
        resp = client.generate(model=_OLLAMA_MODEL, prompt=prompt)
        raw = resp.response if hasattr(resp, "response") else str(resp)
        return raw.strip() or None
    except Exception:
        return None


async def _suggest_section(heading: str, doc_type: str, article_content: str,
                            example_chunks: list, timeout_s: float = 20.0) -> str | None:
    examples_block = ""
    if example_chunks:
        parts = [f"--- From '{r['title']}' ---\n{r['chunk_text']}" for r in example_chunks[:3]]
        examples_block = (
            f"\n\nExamples of existing `{heading}` sections from similar articles:\n\n"
            + "\n\n".join(parts)
        )
    prompt = (
        f"You are writing content for a developer knowledge base article of type '{doc_type}'.\n\n"
        f"The article currently contains:\n---\n{article_content[:3000]}\n---\n"
        f"{examples_block}\n\n"
        f"Write the body text for the missing `{heading}` section. "
        f"Return ONLY the section body (no heading line, no markdown heading markers). "
        f"Match the style and length of the existing content. 2–5 sentences is typical."
    )
    return await asyncio.to_thread(_sync_ollama_generate, prompt, timeout_s)


async def _suggest_tags(article_content: str, doc_type: str, timeout_s: float = 15.0) -> str | None:
    prompt = (
        f"You are tagging a developer knowledge base article of type '{doc_type}'.\n\n"
        f"Article content (first 2000 chars):\n---\n{article_content[:2000]}\n---\n\n"
        f"Generate 3–6 concise, lowercase tags relevant to this article. "
        f"Return ONLY the tags as a comma-separated list, nothing else. "
        f"Example: windows, powershell, environment-variables"
    )
    return await asyncio.to_thread(_sync_ollama_generate, prompt, timeout_s)


async def _suggest_fence_language(code_preview: str, timeout_s: float = 10.0) -> str | None:
    prompt = (
        f"Identify the programming language of this code snippet. "
        f"Return ONLY the markdown code fence language tag (e.g. python, bash, csharp, al, json, sql, yaml, xml, typescript). "
        f"Return a single word, nothing else.\n\nCode:\n```\n{code_preview[:500]}\n```"
    )
    result = await asyncio.to_thread(_sync_ollama_generate, prompt, timeout_s)
    if result:
        # Sanitise — keep only the first word, alphanumeric
        word = result.split()[0] if result.split() else ""
        if _CODE_FENCE_LANG_SAFE.match(word):
            return word
    return None


@mcp.custom_route("/doc-suggest-section", methods=["POST"])
async def _route_doc_suggest_section(request: Request) -> JSONResponse:
    """Suggest content for a missing section using RAG + Ollama. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "Ollama not configured"}, status_code=503)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id required"}, status_code=400)
    doc_id = int(doc_id_str)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    heading = str(body.get("heading", "")).strip()
    if not heading.startswith("## "):
        return JSONResponse({"error": "heading must start with '## '"}, status_code=422)

    with _conn(load_vec=False) as conn:
        row = conn.execute(
            "SELECT id, content, doc_type, title FROM documents WHERE id = ?", (doc_id,)
        ).fetchone()
        if row is None:
            return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)
        keyword = heading[3:].strip()
        examples = _find_example_sections(conn, keyword, row["doc_type"], doc_id, limit=3)

    suggestion = await _suggest_section(heading, row["doc_type"], row["content"] or "", examples)
    if suggestion is None:
        return JSONResponse({"error": "Ollama returned no content"}, status_code=502)
    return JSONResponse({
        "suggestion": suggestion,
        "examples_used": len(examples),
        "examples": [{"title": r["title"], "heading_path": r["heading_path"],
                      "preview": r["chunk_text"][:200]} for r in examples],
    })


@mcp.custom_route("/doc-suggest-tags", methods=["POST"])
async def _route_doc_suggest_tags(request: Request) -> JSONResponse:
    """Suggest tags for an article using Ollama. ?doc_id=X. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "Ollama not configured"}, status_code=503)
    doc_id_str = request.query_params.get("doc_id", "")
    if not doc_id_str or not doc_id_str.isdigit():
        return JSONResponse({"error": "doc_id required"}, status_code=400)
    doc_id = int(doc_id_str)

    with _conn(load_vec=False) as conn:
        row = conn.execute(
            "SELECT content, doc_type FROM documents WHERE id = ?", (doc_id,)
        ).fetchone()
    if row is None:
        return JSONResponse({"error": f"Document {doc_id} not found"}, status_code=404)

    suggestion = await _suggest_tags(row["content"] or "", row["doc_type"])
    if suggestion is None:
        return JSONResponse({"error": "Ollama returned no content"}, status_code=502)
    return JSONResponse({"suggestion": suggestion})


@mcp.custom_route("/doc-suggest-fence-language", methods=["POST"])
async def _route_doc_suggest_fence_language(request: Request) -> JSONResponse:
    """Suggest language tag for an unlabeled code fence using Ollama. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "Ollama not configured"}, status_code=503)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    preview = str(body.get("preview", "")).strip()
    if not preview:
        return JSONResponse({"error": "preview is required"}, status_code=422)

    suggestion = await _suggest_fence_language(preview)
    if suggestion is None:
        return JSONResponse({"error": "Ollama could not identify the language"}, status_code=502)
    return JSONResponse({"suggestion": suggestion})


@mcp.custom_route("/scan-paths", methods=["GET"])
async def _route_scan_paths_get(request: Request) -> JSONResponse:
    """Return the current configured scan paths."""
    return JSONResponse(_load_scan_paths())


@mcp.custom_route("/scan-paths", methods=["POST"])
async def _route_scan_paths_post(request: Request) -> JSONResponse:
    """Save new scan paths and trigger an immediate re-index."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    if not isinstance(body, list):
        return JSONResponse({"error": "Body must be a JSON array"}, status_code=400)

    validated: list[dict] = []
    for entry in body:
        if not isinstance(entry, dict) or "path" not in entry:
            return JSONResponse({"error": "Each entry must have a 'path' key"}, status_code=400)
        validated.append({
            "path": str(entry["path"]).strip().replace("\\", "/"),
            "type": entry.get("type") or None,
            "recursive": bool(entry.get("recursive", True)),
        })

    try:
        _save_scan_paths(validated)
    except Exception as exc:
        _logger.error(f"Failed to save scan paths: {exc}")
        return JSONResponse({"error": "Index not ready yet — try again in a moment"}, status_code=503)

    _logger.info(f"Scan paths updated ({len(validated)} entries) — triggering re-index")

    def _do_reindex():
        global _last_build_time, _reindex_count, _error_count
        if not _index_lock.acquire(blocking=False):
            # Paths are already saved to DB; the watchdog's next re-index will pick
            # them up via _load_scan_paths(). We do NOT set _index_pending here —
            # that flag is only drained inside _rebuild_and_unload and would be a
            # dead signal from this code path.
            _logger.info("Scan-path reindex deferred — index lock busy; new paths apply on next reindex")
            return
        try:
            from indexer import build_index
            build_index(REPO_ROOT, DB_PATH, progress_cb=_set_progress, **_build_index_kwargs())
            _last_build_time = datetime.datetime.now()
            _reindex_count += 1
        except Exception as exc:
            _error_count += 1
            _logger.error(f"Re-index after scan-path update failed: {exc}")
        finally:
            _set_progress("", 0, 0, "")
            _index_lock.release()
            import embedder as _emb
            _emb.unload_model()

    threading.Thread(target=_do_reindex, daemon=True, name="scan-path-reindex").start()
    return JSONResponse({"ok": True, "paths": len(validated)})


@mcp.custom_route("/index-config", methods=["GET"])
async def _route_index_config_get(request: Request) -> JSONResponse:
    """Return the current index filter and chunk configuration."""
    return JSONResponse(_load_index_config())


@mcp.custom_route("/index-config", methods=["POST"])
async def _route_index_config_post(request: Request) -> JSONResponse:
    """Save index config (skip filenames, excluded dirs, chunk sizing) and trigger re-index."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    if not isinstance(body, dict):
        return JSONResponse({"error": "Body must be a JSON object"}, status_code=400)

    # skip_filenames
    raw_skip = body.get("skip_filenames", [])
    if not isinstance(raw_skip, list):
        return JSONResponse({"error": "'skip_filenames' must be a list"}, status_code=400)
    skip_filenames = sorted(set(
        s.strip().lower() for s in raw_skip if isinstance(s, str) and s.strip()
    ))

    # excluded_dirs
    raw_excl = body.get("excluded_dirs", [])
    if not isinstance(raw_excl, list):
        return JSONResponse({"error": "'excluded_dirs' must be a list"}, status_code=400)
    excluded_dirs = []
    for d in raw_excl:
        if not isinstance(d, str):
            continue
        d = d.strip()
        if not d:
            continue
        if "/" in d or "\\" in d:
            return JSONResponse(
                {"error": f"'excluded_dirs' entries must not contain path separators: {d!r}"},
                status_code=400,
            )
        excluded_dirs.append(d.lower())
    excluded_dirs = sorted(set(excluded_dirs))

    # chunk_max_chars
    try:
        chunk_max = max(500, min(8000, int(body.get("chunk_max_chars", 2000))))
    except (TypeError, ValueError):
        return JSONResponse({"error": "'chunk_max_chars' must be an integer"}, status_code=400)

    # chunk_overlap_chars
    try:
        chunk_overlap = max(0, min(500, int(body.get("chunk_overlap_chars", 200))))
    except (TypeError, ValueError):
        return JSONResponse({"error": "'chunk_overlap_chars' must be an integer"}, status_code=400)
    if chunk_overlap >= chunk_max:
        return JSONResponse(
            {"error": f"'chunk_overlap_chars' ({chunk_overlap}) must be less than 'chunk_max_chars' ({chunk_max})"},
            status_code=400,
        )

    validated_cfg = {
        "skip_filenames": skip_filenames,
        "excluded_dirs": excluded_dirs,
        "chunk_max_chars": chunk_max,
        "chunk_overlap_chars": chunk_overlap,
    }

    try:
        _save_index_config(validated_cfg)
    except Exception as exc:
        _logger.error(f"Failed to save index config: {exc}")
        return JSONResponse({"error": "Index not ready yet — try again in a moment"}, status_code=503)

    _logger.info("Index config updated — triggering re-index")

    def _do_cfg_reindex():
        global _last_build_time, _reindex_count, _error_count
        if not _index_lock.acquire(blocking=False):
            _logger.info("Index config reindex deferred — index lock busy; new config applies on next reindex")
            return
        try:
            from indexer import build_index
            build_index(REPO_ROOT, DB_PATH, progress_cb=_set_progress, **_build_index_kwargs())
            _last_build_time = datetime.datetime.now()
            _reindex_count += 1
        except Exception as exc:
            _error_count += 1
            _logger.error(f"Re-index after index config update failed: {exc}")
        finally:
            _set_progress("", 0, 0, "")
            _index_lock.release()
            import embedder as _emb
            _emb.unload_model()

    threading.Thread(target=_do_cfg_reindex, daemon=True, name="index-config-reindex").start()
    return JSONResponse({"ok": True})


@mcp.custom_route("/docs", methods=["GET"])
async def _route_docs(request: Request) -> JSONResponse:
    """Document list with optional type/category filters."""
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    doc_type = request.query_params.get("type")
    category = request.query_params.get("category")
    try:
        limit = min(int(request.query_params.get("limit", "50")), 2000)
    except ValueError:
        limit = 50

    clauses: list[str] = []
    params: list = []
    if doc_type:
        clauses.append("d.doc_type = ?")
        params.append(doc_type)
    if category:
        clauses.append("d.category = ?")
        params.append(category)

    where_clause = ("WHERE " + " AND ".join(clauses)) if clauses else ""

    with _conn(load_vec=False) as conn:
        rows = conn.execute(
            f"""SELECT d.id, d.title, d.filepath, d.doc_type, d.category, d.tags, d.date_added,
                       d.mtime, d.folder, d.folder_confidence, d.verified_date,
                       MAX(h.hit_at) AS last_hit
                FROM documents d
                LEFT JOIN doc_hits h ON h.doc_id = d.id
                {where_clause}
                GROUP BY d.id
                ORDER BY d.doc_type, d.title LIMIT ?""",
            params + [limit],
        ).fetchall()
        result = [dict(r) for r in rows]

    return JSONResponse(result)


@mcp.custom_route("/index-skipped", methods=["GET"])
async def _route_index_skipped(request: Request) -> JSONResponse:
    """Return recently skipped files (duplicate content) from the index_skipped table."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    with _conn(load_vec=False) as conn:
        try:
            rows = conn.execute(
                "SELECT filepath, skipped_at, reason, duplicate_of "
                "FROM index_skipped ORDER BY skipped_at DESC LIMIT 200"
            ).fetchall()
        except sqlite3.OperationalError:
            rows = []
    return JSONResponse([dict(r) for r in rows])


@mcp.custom_route("/doc/{doc_id}", methods=["GET"])
async def _route_doc(request: Request) -> JSONResponse:
    """Single document content by ID — used by the Documents tab expand-card."""
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    try:
        doc_id = int(request.path_params["doc_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid document ID"}, status_code=400)

    with _conn(load_vec=False) as conn:
        row = conn.execute(
            "SELECT id, title, filepath, doc_type, content FROM documents WHERE id = ?",
            (doc_id,),
        ).fetchone()
        if not row:
            return JSONResponse({"error": "Not found"}, status_code=404)
        result = dict(row)

    _record_hits([result["filepath"]], None, "dashboard_view")
    return JSONResponse(result)


@mcp.custom_route("/doc/{doc_id}/verify", methods=["POST"])
async def _route_doc_verify(request: Request) -> JSONResponse:
    """Mark an article as verified today — resets the staleness clock. Public endpoint (content action, localhost only)."""
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    try:
        doc_id = int(request.path_params["doc_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid document ID"}, status_code=400)

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        with _conn(load_vec=False) as conn:
            result = conn.execute(
                "UPDATE documents SET verified_date = ? WHERE id = ?",
                (now, doc_id),
            )
            if result.rowcount == 0:
                return JSONResponse({"error": "Not found"}, status_code=404)
    except sqlite3.OperationalError as e:
        return JSONResponse({"error": f"Schema not ready: {e}"}, status_code=503)

    return JSONResponse({"ok": True, "verified_date": now})


@mcp.custom_route("/verify-all", methods=["POST"])
async def _route_verify_all(request: Request) -> JSONResponse:
    """Mark ALL articles as verified today. Public endpoint (localhost only)."""
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        with _conn(load_vec=False) as conn:
            result = conn.execute("UPDATE documents SET verified_date = ?", (now,))
            count = result.rowcount
    except sqlite3.OperationalError as e:
        return JSONResponse({"error": f"Schema not ready: {e}"}, status_code=503)
    return JSONResponse({"ok": True, "count": count, "verified_date": now})


@mcp.custom_route("/export/{doc_id}", methods=["GET"])
async def _route_export(request: Request) -> Response:
    """Download an article as Markdown (format=md) or DOCX (format=docx).

    Intentionally public (no session token) — consistent with /doc/{doc_id}.
    The UI triggers this via <a href download> which cannot send custom headers.
    The server binds to 127.0.0.1 only, so the threat model accepts localhost read access.
    """
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    try:
        doc_id = int(request.path_params["doc_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid document ID"}, status_code=400)

    fmt = request.query_params.get("format", "md").lower()
    if fmt not in ("md", "docx"):
        return JSONResponse({"error": "format must be 'md' or 'docx'"}, status_code=400)

    with _conn(load_vec=False) as conn:
        row = conn.execute(
            "SELECT title, content FROM documents WHERE id = ?",
            (doc_id,),
        ).fetchone()
        if not row:
            return JSONResponse({"error": "Not found"}, status_code=404)

    title = row["title"] or f"article_{doc_id}"
    content = row["content"] or ""
    # Strip control characters first (prevents CRLF injection into Content-Disposition),
    # then keep only word chars, spaces, and hyphens for a safe ASCII filename.
    clean_title = re.sub(r"[\x00-\x1f\x7f]", "", title)
    safe_title = re.sub(r"[^\w\s-]", "", clean_title).strip()[:80] or f"article_{doc_id}"

    if fmt == "md":
        filename = f"{safe_title}.md"
        return Response(
            content=content.encode("utf-8"),
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    # DOCX export
    if not _DOCX_EXPORT_AVAILABLE:
        return JSONResponse(
            {"error": "DOCX export requires the 'upload' extras: pip install 'knowledge-mcp-server[upload]'"},
            status_code=501,
        )

    import io
    doc = _docx_module.Document()
    doc.add_heading(title, level=1)
    for line in content.splitlines():
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    filename = f"{safe_title}.docx"
    return Response(
        content=buf.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@mcp.custom_route("/analytics", methods=["GET"])
async def _route_analytics(request: Request) -> JSONResponse:
    """Article hit counts and zero-result queries for the Analytics dashboard tab."""
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    try:
        days = int(request.query_params.get("days", "14"))
    except ValueError:
        days = 14
    date_clause = f"AND h.hit_at >= DATE('now', '-{days} days')" if days > 0 else ""
    fq_date_clause = f"AND queried_at >= DATE('now', '-{days} days')" if days > 0 else ""
    dh_date_clause = f"AND hit_at >= DATE('now', '-{days} days')" if days > 0 else ""
    with _conn(load_vec=False) as conn:
        top_docs = conn.execute(f"""
            SELECT d.id, d.title, d.filepath, d.doc_type,
                   COUNT(*) AS hit_count, MAX(h.hit_at) AS last_hit,
                   GROUP_CONCAT(DISTINCT h.source) AS sources
            FROM doc_hits h
            JOIN documents d ON h.doc_id = d.id
            WHERE 1=1 {date_clause}
            GROUP BY h.doc_id
            ORDER BY hit_count DESC
            LIMIT 500
        """).fetchall()

        try:
            failed = conn.execute(f"""
                SELECT MIN(query) AS query,
                       COUNT(*) AS count,
                       quality,
                       MIN(queried_at) AS first_seen,
                       MAX(queried_at) AS last_seen,
                       MAX(source) AS source
                FROM failed_queries
                WHERE 1=1 {fq_date_clause}
                GROUP BY LOWER(TRIM(query)), quality
                ORDER BY count DESC
                LIMIT 500
            """).fetchall()
        except sqlite3.OperationalError:
            # Old DB without quality column — degrade gracefully
            failed = conn.execute(f"""
                SELECT MIN(query) AS query,
                       COUNT(*) AS count,
                       NULL AS quality,
                       MIN(queried_at) AS first_seen,
                       MAX(queried_at) AS last_seen,
                       MAX(source) AS source
                FROM failed_queries
                WHERE 1=1 {fq_date_clause}
                GROUP BY LOWER(TRIM(query))
                ORDER BY count DESC
                LIMIT 500
            """).fetchall()

        total_hits    = conn.execute("SELECT COUNT(*) FROM doc_hits").fetchone()[0]
        unique_docs   = conn.execute("SELECT COUNT(DISTINCT doc_id) FROM doc_hits").fetchone()[0]
        total_misses  = conn.execute("SELECT COUNT(*) FROM failed_queries").fetchone()[0]
        unique_misses = conn.execute(
            "SELECT COUNT(DISTINCT LOWER(TRIM(query))) FROM failed_queries"
        ).fetchone()[0]

        by_source = conn.execute("""
            SELECT source, COUNT(*) AS n FROM doc_hits GROUP BY source ORDER BY n DESC
        """).fetchall()

        _hits_day_where = f"WHERE hit_at >= DATE('now', '-{days} days')" if days > 0 else ""
        hits_by_day = conn.execute(f"""
            SELECT DATE(hit_at) AS day, COUNT(*) AS n
            FROM doc_hits {_hits_day_where}
            GROUP BY day ORDER BY day
        """).fetchall()

        _miss_day_where = f"WHERE queried_at >= DATE('now', '-{days} days')" if days > 0 else ""
        misses_by_day = conn.execute(f"""
            SELECT DATE(queried_at) AS day, COUNT(*) AS n
            FROM failed_queries {_miss_day_where}
            GROUP BY day ORDER BY day
        """).fetchall()

        try:
            exp_total   = conn.execute("SELECT COUNT(*) FROM query_expansions").fetchone()[0]
            exp_success = conn.execute(
                "SELECT COUNT(*) FROM query_expansions WHERE variants != '[]'"
            ).fetchone()[0]
            exp_avg_ms  = conn.execute(
                "SELECT AVG(latency_ms) FROM query_expansions WHERE variants != '[]'"
            ).fetchone()[0]
            exp_recent  = conn.execute(
                "SELECT query, variants, latency_ms, expanded_at FROM query_expansions "
                "ORDER BY expanded_at DESC LIMIT 20"
            ).fetchall()
            exp_by_day  = conn.execute(
                "SELECT SUBSTR(expanded_at,1,10) AS day, COUNT(*) AS n "
                "FROM query_expansions WHERE expanded_at >= DATE('now','-14 days') "
                "GROUP BY day ORDER BY day"
            ).fetchall()
            expansion_stats = {
                "total": exp_total,
                "success": exp_success,
                "failed": exp_total - exp_success,
                "avg_latency_ms": round(exp_avg_ms) if exp_avg_ms else 0,
                "recent": [
                    {
                        "query": r["query"],
                        "variants": json.loads(r["variants"]),
                        "latency_ms": r["latency_ms"],
                        "at": r["expanded_at"],
                    }
                    for r in exp_recent
                ],
                "by_day": [{"day": r["day"], "n": r["n"]} for r in exp_by_day],
            }
        except Exception:
            expansion_stats = None

        tool_hits = conn.execute(
            "SELECT tool_name, COUNT(*) AS hit_count FROM doc_hits "
            f"WHERE tool_name IS NOT NULL {dh_date_clause} GROUP BY tool_name ORDER BY hit_count DESC"
        ).fetchall()
        tool_misses = conn.execute(
            "SELECT tool_name, COUNT(*) AS miss_count FROM failed_queries "
            f"WHERE tool_name IS NOT NULL {fq_date_clause} GROUP BY tool_name ORDER BY miss_count DESC"
        ).fetchall()
        miss_map = {r["tool_name"]: r["miss_count"] for r in tool_misses}
        tool_stats = []
        for r in tool_hits:
            hits = r["hit_count"]
            misses = miss_map.get(r["tool_name"], 0)
            total = hits + misses
            tool_stats.append({
                "tool_name": r["tool_name"],
                "hits": hits,
                "misses": misses,
                "miss_rate": round(misses / total * 100) if total else 0,
            })
        # also add tools that only appear in misses
        hit_names = {r["tool_name"] for r in tool_hits}
        for r in tool_misses:
            if r["tool_name"] not in hit_names:
                tool_stats.append({"tool_name": r["tool_name"], "hits": 0,
                                   "misses": r["miss_count"], "miss_rate": 100})

        ctx_total = _read_meta_int(conn, 'ctx_expansion_total')
        ctx_hits_val = _read_meta_int(conn, 'ctx_expansion_hits')
        ctx_expansion_stats = {
            "total": ctx_total,
            "hits": ctx_hits_val,
            "rate": round(ctx_hits_val / ctx_total * 100) if ctx_total else 0,
        }

        dead_zone_rows = conn.execute("""
            SELECT d.id, d.title, d.filepath, d.doc_type, d.date_added
            FROM documents d
            LEFT JOIN doc_hits h ON h.doc_id = d.id
            WHERE h.id IS NULL
            ORDER BY d.date_added DESC LIMIT 20
        """).fetchall()
        dead_zone_articles = [dict(r) for r in dead_zone_rows]

        return JSONResponse({
            "top_docs": [dict(r) for r in top_docs],
            "failed_queries": [dict(r) for r in failed],
            "stats": {
                "total_hits": total_hits,
                "unique_docs_hit": unique_docs,
                "total_misses": total_misses,
                "unique_failed_queries": unique_misses,
            },
            "by_source": [dict(r) for r in by_source],
            "hits_by_day": [dict(r) for r in hits_by_day],
            "misses_by_day": [dict(r) for r in misses_by_day],
            "expansion_stats": expansion_stats,
            "tool_stats": tool_stats,
            "ctx_expansion_stats": ctx_expansion_stats,
            "dead_zone_articles": dead_zone_articles,
            "days": days,
        })


@mcp.custom_route("/analytics/coverage-gaps", methods=["GET"])
async def _route_coverage_gaps(request: Request) -> JSONResponse:
    """Cluster zero-result queries by shared keywords to surface KB coverage gaps."""
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    try:
        days = int(request.query_params.get("days", "0"))
    except ValueError:
        days = 0

    def _sync() -> list:
        STOPWORDS = {
            "the", "a", "an", "in", "of", "for", "to", "and", "or", "is", "are",
            "was", "how", "what", "why", "when", "with", "this", "that", "from", "into",
        }
        from collections import defaultdict
        date_clause = f"AND queried_at >= DATE('now', '-{days} days')" if days > 0 else ""
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                f"SELECT query FROM failed_queries WHERE quality='miss' {date_clause} LIMIT 2000"
            ).fetchall()
        word_queries: dict = defaultdict(list)
        for row in rows:
            q = row["query"].lower().strip()
            for word in q.split():
                w = word.strip(".,?!;:")
                if len(w) > 3 and w not in STOPWORDS:
                    word_queries[w].append(q)
        return sorted(
            [
                {
                    "keyword": w,
                    "count": len(qs),
                    "sample_queries": list(dict.fromkeys(qs))[:5],
                }
                for w, qs in word_queries.items()
                if len(qs) >= 3
            ],
            key=lambda x: -x["count"],
        )[:10]

    gaps = await asyncio.to_thread(_sync)
    return JSONResponse({"gaps": gaps})


@mcp.custom_route("/analytics/export", methods=["GET"])
async def _route_analytics_export(request: Request) -> Response:
    """Download analytics data as CSV. ?section=hits|misses|expansions"""
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)

    import io
    import csv as _csv_mod

    _raw_section = request.query_params.get("section", "hits")
    section = _raw_section if _raw_section in ("hits", "misses", "expansions") else "hits"

    def _sync() -> str:
        output = io.StringIO()
        writer = _csv_mod.writer(output)
        with _conn(load_vec=False) as conn:
            if section == "hits":
                writer.writerow(["title", "filepath", "doc_type", "hit_count", "last_hit", "tool_name"])
                for r in conn.execute(
                    "SELECT d.title, d.filepath, d.doc_type, COUNT(*) AS n, "
                    "MAX(h.hit_at) AS last_hit, h.tool_name "
                    "FROM doc_hits h JOIN documents d ON d.id = h.doc_id "
                    "GROUP BY h.doc_id ORDER BY n DESC"
                ).fetchall():
                    writer.writerow(list(r))
            elif section == "misses":
                writer.writerow(["query", "count", "quality", "tool_name", "last_seen"])
                for r in conn.execute(
                    "SELECT query, COUNT(*) AS n, quality, tool_name, MAX(queried_at) AS last_seen "
                    "FROM failed_queries GROUP BY query ORDER BY n DESC"
                ).fetchall():
                    writer.writerow(list(r))
            elif section == "expansions":
                writer.writerow(["query", "variants", "latency_ms", "expanded_at"])
                for r in conn.execute(
                    "SELECT query, variants, latency_ms, expanded_at "
                    "FROM query_expansions ORDER BY expanded_at DESC"
                ).fetchall():
                    writer.writerow(list(r))
        return output.getvalue()

    csv_data = await asyncio.to_thread(_sync)
    return Response(
        csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=analytics_{section}.csv"},
    )


@mcp.custom_route("/analytics/reset", methods=["POST"])
async def _route_analytics_reset(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        with _conn(load_vec=False) as conn:
            conn.execute("DELETE FROM doc_hits")
            conn.execute("DELETE FROM failed_queries")
            try:
                conn.execute("DELETE FROM query_expansions")
            except sqlite3.OperationalError:
                pass  # table absent on old DBs
        global _search_count
        with _stats_lock:
            _search_count = 0
    except Exception as exc:
        _logger.error(f"Analytics reset failed: {exc}")
        return JSONResponse({"error": "Reset failed — index may not be ready yet"}, status_code=503)
    return JSONResponse({"ok": True})


@mcp.custom_route("/logs", methods=["GET"])
async def _route_logs(request: Request) -> JSONResponse:
    """Return recent server log entries for the dashboard Logs tab."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        limit = min(int(request.query_params.get("limit", "100")), 300)
    except ValueError:
        limit = 100
    level_filter = request.query_params.get("level", "").upper()

    with _LOG_LOCK:
        entries = list(_LOG_BUFFER)

    if level_filter and level_filter != "ALL":
        entries = [e for e in entries if e["level"] == level_filter]

    return JSONResponse({"logs": entries[-limit:]})


@mcp.custom_route("/doc-queries/{doc_id}", methods=["GET"])
async def _route_doc_queries(request: Request) -> JSONResponse:
    """Return queries that surfaced a specific document — used by the Analytics tab expand row."""
    try:
        doc_id = int(request.path_params["doc_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid ID"}, status_code=400)
    with _conn(load_vec=False) as conn:
        rows = conn.execute("""
            SELECT MIN(query) AS query, source, COUNT(*) AS n, MAX(hit_at) AS last_seen
            FROM doc_hits
            WHERE doc_id = ? AND query IS NOT NULL
            GROUP BY LOWER(TRIM(query)), source
            ORDER BY last_seen DESC LIMIT 30
        """, (doc_id,)).fetchall()
        return JSONResponse([dict(r) for r in rows])


@mcp.custom_route("/doc-chunks/{doc_id}", methods=["GET"])
async def _route_doc_chunks(request: Request) -> JSONResponse:
    """Return chunk breakdown for a document — used by the Documents tab chunk inspector."""
    try:
        doc_id = int(request.path_params["doc_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid ID"}, status_code=400)
    with _conn(load_vec=False) as conn:
        rows = conn.execute("""
            SELECT id, ordinal, heading_path, LENGTH(chunk_text) AS chars
            FROM chunks WHERE doc_id = ? ORDER BY ordinal
        """, (doc_id,)).fetchall()
        return JSONResponse([dict(r) for r in rows])


@mcp.custom_route("/failed-query", methods=["DELETE"])
async def _route_dismiss_failed_query(request: Request) -> JSONResponse:
    """Dismiss (delete) a zero-result query from the failed_queries log."""
    query = request.query_params.get("q", "").strip()
    if not query:
        return JSONResponse({"error": "Missing q parameter"}, status_code=400)
    with _conn(load_vec=False) as conn:
        result = conn.execute(
            "DELETE FROM failed_queries WHERE LOWER(TRIM(query)) = LOWER(TRIM(?))",
            (query,)
        )
        return JSONResponse({"deleted": result.rowcount})


@mcp.custom_route("/search", methods=["GET"])
async def _route_search(request: Request) -> JSONResponse:
    """Hybrid search endpoint for the dashboard Search tab."""
    query = request.query_params.get("q", "").strip()
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    if not query:
        return JSONResponse({"error": "Missing query parameter 'q'"}, status_code=400)
    try:
        limit = min(int(request.query_params.get("limit", "10")), 50)
    except ValueError:
        limit = 10

    debug = request.query_params.get("debug", "0") == "1"

    global _search_count
    with _stats_lock:
        _search_count += 1

    safe_query = _sanitize_fts_query(query)
    timeout_s = _QUERY_EXPANSION_TIMEOUT  # snapshot to avoid mid-request race

    expand_task = None  # A7: initialise before try so finally guard is always safe
    t0 = time.monotonic()
    variants: list[str] = []
    _exp_ms = 0
    results: list = []
    try:
        expand_task = (  # A7: create inside try
            asyncio.create_task(_expand_query(query, timeout_s))
            if _QUERY_EXPANSION_ENABLED
            else None
        )
        with _conn() as conn:
            fts_base = _fts_search(safe_query, conn, limit=30)
            sem_rows = _semantic_search(query, conn, k=30)
            sparse_rows = _sparse_search(query, conn, k=30)

            # Wait for whatever expansion time remains after base searches finish.
            if expand_task is not None:
                elapsed = time.monotonic() - t0
                remaining = max(0.0, timeout_s - elapsed)
                try:
                    variants, _exp_ms = await asyncio.wait_for(expand_task, timeout=remaining)  # A4
                    expand_task = None  # claimed
                except Exception:
                    variants = []

            if variants:
                variant_queries = [_sanitize_fts_query(v) for v in variants]
                all_fts_results = [fts_base] + [_fts_search(q, conn, limit=30) for q in variant_queries]
                fts_rows = _multi_fts_rrf(all_fts_results)
            else:
                all_fts_results = [fts_base]
                fts_rows = fts_base

            # Build rank maps before fusing — debug rank is based on original query FTS results
            fts_rank_map: dict[int, int] = {row["chunk_id"]: rank for rank, row in enumerate(all_fts_results[0])}
            sem_rank_map: dict[int, int] = {row["chunk_id"]: rank for rank, row in enumerate(sem_rows)}

            # Over-fetch before dedup: a multi-section document can occupy several top-k slots,
            # so fuse more candidates than the requested limit and trim after dedup.
            fused = _rrf_fuse(fts_rows, sem_rows, sparse_rows, top_k=50)

            # Deduplicate by document — keep best-scoring chunk per filepath, then apply limit
            seen_fps: set[str] = set()
            deduped: list = []
            for _s, _r in fused:
                if _r["filepath"] not in seen_fps:
                    seen_fps.add(_r["filepath"])
                    deduped.append((_s, _r))
            fused = deduped[:limit]

            if not fused:
                fallback = _keyword_fallback(query, conn)
                results = [
                    {
                        "doc_id": r["doc_id"] if "doc_id" in r.keys() else None,
                        "title": r["title"],
                        "filepath": r["filepath"],
                        "doc_type": r["doc_type"],
                        "heading_path": None,
                        "excerpt": (r["excerpt"] or "")[:300],
                        "score": 0.0,
                    }
                    for r in fallback[:limit]
                ]
                _record_miss(query, "dashboard_search", quality="miss")
            else:
                # Detect semantic-only results: top result has no keyword overlap with any document
                if fts_rank_map.get(fused[0][1]["chunk_id"]) is None:
                    _record_miss(query, "dashboard_search", quality="semantic_only")
                results = []
                hit_fps = []
                for score, row in fused:
                    hit_fps.append(row["filepath"])
                    _excerpt = row["excerpt"] if "excerpt" in row.keys() else None
                    _chunk = row["chunk_text"] if "chunk_text" in row.keys() else ""
                    excerpt = (_excerpt or _chunk)[:300]
                    chunk_id = row["chunk_id"]
                    fts_rank = fts_rank_map.get(chunk_id)
                    sem_rank = sem_rank_map.get(chunk_id)
                    result: dict = {
                        "doc_id": row["doc_id"] if "doc_id" in row.keys() else None,
                        "title": row["title"],
                        "filepath": row["filepath"],
                        "doc_type": row["doc_type"],
                        "heading_path": row["heading_path"] if "heading_path" in row.keys() else None,
                        "excerpt": excerpt,
                        "score": round(score, 6),
                    }
                    if debug:
                        result["_debug"] = {
                            "chunk_id": chunk_id,
                            "fts_rank": fts_rank,
                            "sem_rank": sem_rank,
                            "fts_contrib": round(1 / (60 + fts_rank), 6) if fts_rank is not None else 0.0,
                            "sem_contrib": round(1 / (60 + sem_rank), 6) if sem_rank is not None else 0.0,
                        }
                    results.append(result)
                _record_hits(hit_fps, query, "dashboard_search")

    finally:
        if expand_task is not None and not expand_task.done():
            expand_task.cancel()

    if _QUERY_EXPANSION_ENABLED:
        _record_expansion(query, variants, _exp_ms)
    return JSONResponse({
        "query": query,
        "results": results,
        "expanded": bool(variants),
        "variants": variants,
        "expansion_ms": _exp_ms if variants else 0,
    })


@mcp.custom_route("/ui", methods=["GET"])
async def _route_ui(request: Request) -> HTMLResponse:
    """Serve the dashboard HTML."""
    ui_file = _HERE / "ui.html"
    if not ui_file.exists():
        return HTMLResponse(
            "<h1>Dashboard unavailable</h1><p><code>ui.html</code> not found in server directory.</p>",
            status_code=404,
        )
    return HTMLResponse(ui_file.read_text(encoding="utf-8"))


@mcp.custom_route("/logo", methods=["GET"])
async def _route_logo(request: Request) -> Response:
    """Serve the BE-terna logo PNG."""
    logo_path = _HERE / "logo" / "Logo.png"
    if not logo_path.exists():
        return Response(status_code=404)
    return Response(
        content=logo_path.read_bytes(),
        media_type="image/png",
        headers={"Cache-Control": "max-age=86400"},
    )


@mcp.custom_route("/server-description", methods=["GET"])
async def _route_server_desc_get(request: Request) -> JSONResponse:
    """Return the user-defined server description."""
    return JSONResponse({"description": _load_server_description()})


@mcp.custom_route("/auth/validate", methods=["GET"])
async def _route_auth_validate(request: Request) -> JSONResponse:
    """Return 200 if the X-Settings-Token header holds a live session, 401 otherwise."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    return JSONResponse({"ok": True})


@mcp.custom_route("/auth", methods=["POST"])
async def _route_auth(request: Request) -> JSONResponse:
    """Verify the settings password and return a session token."""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Body must be a JSON object"}, status_code=400)
    import hmac
    password = str(body.get("password", "")).strip()
    attempt_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    if not hmac.compare_digest(attempt_hash, _load_password_hash()):
        await asyncio.sleep(1)  # deter brute-force on LAN (non-blocking)
        return JSONResponse({"error": "Invalid password"}, status_code=401)
    token = _issue_token()
    return JSONResponse({"ok": True, "token": token})


@mcp.custom_route("/change-password", methods=["POST"])
async def _route_change_password(request: Request) -> JSONResponse:
    """Change the settings password (requires a valid session token)."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Body must be a JSON object"}, status_code=400)
    new_password = str(body.get("new_password", "")).strip()
    if len(new_password) < 4:
        return JSONResponse({"error": "Password must be at least 4 characters"}, status_code=400)
    new_hash = hashlib.sha256(new_password.encode("utf-8")).hexdigest()
    try:
        _save_password_hash(new_hash)
    except Exception as exc:
        _logger.error(f"Failed to save password hash: {exc}")
        return JSONResponse({"error": "Index not ready yet — try again in a moment"}, status_code=503)
    _invalidate_all_tokens()
    return JSONResponse({"ok": True})


@mcp.custom_route("/admin/deep-reset", methods=["POST"])
async def _route_admin_deep_reset(request: Request) -> JSONResponse:
    """Wipe indexed content and optionally all settings.

    scope='content' — deletes documents, chunks, analytics, topic_cards.
                      Keeps password, scan paths, and all other settings.
    scope='factory' — same + resets password to default, clears all saved
                      settings. Invalidates active sessions.
    In both cases a background re-index is triggered immediately after.
    """
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Request body must be a JSON object"}, status_code=400)
    scope = body.get("scope", "")
    if scope not in ("content", "factory"):
        return JSONResponse({"error": "'scope' must be 'content' or 'factory'"}, status_code=400)

    # Mark not-ready before touching the DB so concurrent search calls
    # return an empty-index error rather than querying a half-wiped DB.
    global _index_ready
    _index_ready = False

    try:
        with _conn(load_vec=True) as conn:
            # Analytics
            conn.execute("DELETE FROM doc_hits")
            conn.execute("DELETE FROM failed_queries")
            conn.execute("DELETE FROM query_expansions")
            # Topic cards
            conn.execute("DELETE FROM topic_cards")
            # Vector embeddings
            try:
                conn.execute("DELETE FROM chunks_vec")
            except Exception as exc:
                _logger.warning("chunks_vec delete failed during reset: %s", exc)
            # FTS index (external content table — must be reset explicitly)
            try:
                conn.execute("INSERT INTO chunks_fts(chunks_fts) VALUES ('delete-all')")
            except Exception as exc:
                _logger.warning("chunks_fts reset failed: %s", exc)
            # Documents cascade-deletes chunks
            conn.execute("DELETE FROM documents")
            # Allow default cards to be re-seeded
            conn.execute("DELETE FROM meta WHERE key = 'cards_seeded'")
            if scope == "factory":
                # Wipe all settings; preserve embed_model/embed_dim so vec
                # table dimension stays consistent without a full rebuild.
                conn.execute(
                    "DELETE FROM meta WHERE key NOT IN ('embed_model', 'embed_dim')"
                )
    except Exception as exc:
        _logger.error(f"deep-reset ({scope}) failed: {exc}")
        return JSONResponse({"error": f"Reset failed: {exc}"}, status_code=500)

    _seed_default_cards()
    _migrate_card_filters()
    _migrate_language_card_filters()
    _migrate_folder_suggestions_doctype()
    _migrate_structured_description_v1()
    _migrate_dev_tools_path_v1()

    if scope == "factory":
        _invalidate_all_tokens()

    def _reindex_after_reset() -> None:
        global _last_build_time, _index_ready, _error_count
        with _index_lock:
            _logger.info(f"Re-indexing after {scope} reset…")
            try:
                build_index(REPO_ROOT, DB_PATH, progress_cb=_set_progress, **_build_index_kwargs())
                _last_build_time = datetime.datetime.now()
                _logger.info(f"Post-reset index complete at {_last_build_time.strftime('%H:%M:%S')}")
                _ensure_analytics_tables()
                _ensure_topic_cards_table()
                _seed_default_cards()
                _migrate_card_filters()
                _migrate_language_card_filters()
                _migrate_folder_suggestions_doctype()
                _migrate_structured_description_v1()
                _migrate_dev_tools_path_v1()
                import embedder as _embedder
                _embedder.unload_model()
                _schedule_model_unload()
            except Exception as exc:
                _error_count += 1
                _logger.error(f"Post-reset index failed: {exc}")
            finally:
                _set_progress("", 0, 0, "")
                _index_ready = True
                _logger.info("Index ready after reset")

    threading.Thread(
        target=_reindex_after_reset,
        daemon=True,
        name=f"reset-index-{scope}",
    ).start()

    msg = (
        "Factory reset complete. All content and settings cleared. "
        "Default password restored. Re-indexing started."
        if scope == "factory"
        else "Content reset complete. All documents and analytics cleared. Re-indexing started."
    )
    return JSONResponse({"ok": True, "message": msg, "scope": scope})


@mcp.custom_route("/server-description", methods=["POST"])
async def _route_server_desc_post(request: Request) -> JSONResponse:
    """Save the user-defined server description."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Body must be a JSON object"}, status_code=400)
    desc = str(body.get("description", "")).strip()[:500]
    try:
        _save_server_description(desc)
    except Exception as exc:
        _logger.error(f"Failed to save server description: {exc}")
        return JSONResponse({"error": "Index not ready yet — try again in a moment"}, status_code=503)
    return JSONResponse({"ok": True})


@mcp.custom_route("/changelog", methods=["GET"])
async def _route_changelog(request: Request) -> JSONResponse:
    """Return CHANGELOG.md content for the Changelog dashboard tab."""
    path = _HERE / "CHANGELOG.md"
    return JSONResponse({"content": path.read_text(encoding="utf-8") if path.exists() else ""})


@mcp.custom_route("/readme", methods=["GET"])
async def _route_readme(request: Request) -> JSONResponse:
    """Return README.md content for the Readme dashboard tab."""
    path = _HERE / "README.md"
    return JSONResponse({"content": path.read_text(encoding="utf-8") if path.exists() else ""})


@mcp.custom_route("/overview", methods=["GET"])
async def _route_overview(_request: Request) -> JSONResponse:
    """Return OVERVIEW.md content for the Overview dashboard tab."""
    path = _HERE / "OVERVIEW.md"
    try:
        content = path.read_text(encoding="utf-8") if path.exists() else ""
    except OSError:
        content = ""
    return JSONResponse({"content": content})


@mcp.custom_route("/benefits", methods=["GET"])
async def _route_benefits(_request: Request) -> JSONResponse:
    """Return BENEFITS.md content for the Benefits dashboard tab."""
    path = _HERE / "BENEFITS.md"
    try:
        content = path.read_text(encoding="utf-8") if path.exists() else ""
    except OSError:
        content = ""
    return JSONResponse({"content": content})


@mcp.custom_route("/manual", methods=["GET"])
async def _route_manual(_request: Request) -> JSONResponse:
    """Return user manual content for the Manual dashboard tab."""
    path = REPO_ROOT / "docs" / "manuals" / "KNOWLEDGE_MCP_SERVER_MANUAL.md"
    try:
        if path.exists():
            return JSONResponse({"content": path.read_text(encoding="utf-8")})
    except OSError as exc:
        _logger.info("manual file unreadable: %s", exc)
    return JSONResponse({
        "content": (
            "# Manual Not Available\n\n"
            "The user manual (`docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md`) was not found "
            "in this installation.\n\n"
            "This typically happens when the server is used as a **standalone install** "
            "outside the full New-Project-Template repository.\n\n"
            "**Resources:**\n"
            "- See `README.md` (the Readme tab) for setup and configuration reference.\n"
            "- See `STANDALONE_SETUP.md` for extraction and setup guidance.\n"
        )
    })


# ---------------------------------------------------------------------------
# Doc Types — distinct values in the documents table
# ---------------------------------------------------------------------------

@mcp.custom_route("/doc-types", methods=["GET"])
async def _route_doc_types(request: Request) -> JSONResponse:
    """Return the distinct doc_type values present in the documents table."""
    try:
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                "SELECT DISTINCT doc_type FROM documents ORDER BY doc_type"
            ).fetchall()
        return JSONResponse([r["doc_type"] for r in rows])
    except Exception:
        return JSONResponse([])


_TAGS_LINE_RE = re.compile(r"^\*\*Tags\*\*:\s*(.+)$", re.MULTILINE)


@mcp.custom_route("/tags", methods=["GET"])
async def _route_tags(request: Request) -> JSONResponse:
    """Return all distinct individual tags from the documents table.
    Tags come from the 'tags' column (INDEX.md metadata) and, for rows with
    no tags column value, from the **Tags**: frontmatter line in content."""
    try:
        with _conn(load_vec=False) as conn:
            rows_tagged = conn.execute(
                "SELECT tags FROM documents WHERE tags IS NOT NULL AND tags != ''"
            ).fetchall()
            rows_untagged = conn.execute(
                "SELECT content FROM documents WHERE (tags IS NULL OR tags = '') AND content IS NOT NULL"
            ).fetchall()
        all_tags: set[str] = set()
        for row in rows_tagged:
            for t in row["tags"].split(","):
                t = t.strip()
                if t:
                    all_tags.add(t)
        for row in rows_untagged:
            m = _TAGS_LINE_RE.search(row["content"] or "")
            if m:
                for t in m.group(1).split(","):
                    t = t.strip()
                    if t:
                        all_tags.add(t)
        return JSONResponse(sorted(all_tags, key=str.lower))
    except Exception:
        return JSONResponse([])


# ---------------------------------------------------------------------------
# Server Info — configurable branding (title + logo URL)
# ---------------------------------------------------------------------------

@mcp.custom_route("/server-info", methods=["GET"])
async def _route_server_info_get(_request: Request) -> JSONResponse:
    """Return configurable server branding info (public)."""
    return JSONResponse({
        "title": _load_server_title(),
        "description": _load_server_description(),
        "logo_url": _load_server_logo_url(),
        "docx_export_available": _DOCX_EXPORT_AVAILABLE,
    })


@mcp.custom_route("/server-info", methods=["POST"])
async def _route_server_info_post(request: Request) -> JSONResponse:
    """Save server branding info (title, description, logo_url). Requires auth."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Body must be a JSON object"}, status_code=400)
    try:
        if "title" in body:
            _save_server_title(str(body["title"]).strip())
        if "description" in body:
            _save_server_description(str(body["description"]).strip()[:500])
        if "logo_url" in body:
            _save_server_logo_url(str(body["logo_url"]).strip())
    except Exception as exc:
        _logger.error(f"Failed to save server info: {exc}")
        return JSONResponse({"error": "Index not ready yet — try again in a moment"}, status_code=503)
    return JSONResponse({"ok": True})


# ---------------------------------------------------------------------------
# About — version and metadata (public)
# ---------------------------------------------------------------------------

@mcp.custom_route("/about", methods=["GET"])
async def _route_about(_request: Request) -> JSONResponse:
    """Return server version, license, and metadata (public)."""
    return JSONResponse({
        "name": _load_server_title(),
        "version": _get_version(),
        "description": _load_server_description() or "A semantic knowledge base and MCP server.",
        "license": "MIT",
        "github": "https://github.com/fmoricchatgpt/New-Project-Template",
    })


# ---------------------------------------------------------------------------
# Admin Status — whether a non-default password has been configured
# ---------------------------------------------------------------------------

@mcp.custom_route("/admin-status", methods=["GET"])
async def _route_admin_status(_request: Request) -> JSONResponse:
    """Return whether a custom admin password is configured (public, no sensitive data)."""
    stored_hash = _load_password_hash()
    configured = stored_hash != _DEFAULT_PASSWORD_HASH
    return JSONResponse({"password_configured": configured})


# ---------------------------------------------------------------------------
# Recent Docs — article feed (public, read-only)
# ---------------------------------------------------------------------------

@mcp.custom_route("/recent-docs", methods=["GET"])
async def _route_recent_docs(request: Request) -> JSONResponse:
    """Return recently added documents ordered by creation date (public)."""
    if not _index_ready:
        return JSONResponse([], status_code=200)  # return empty list gracefully while building
    try:
        limit_str = request.query_params.get("limit", "50")
        limit = max(1, min(200, int(limit_str)))
    except (ValueError, TypeError):
        limit = 50
    try:
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                """
                SELECT id, title, doc_type, tags,
                       COALESCE(date_added, '') AS created_at
                FROM documents
                ORDER BY COALESCE(date_added, '') DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return JSONResponse([
            {
                "id": r["id"],
                "title": r["title"],
                "doc_type": r["doc_type"],
                "tags": r["tags"] or "",
                "created_at": r["created_at"],
            }
            for r in rows
        ])
    except Exception as exc:
        _logger.error(f"recent-docs failed: {exc}")
        return JSONResponse([])

# ---------------------------------------------------------------------------
# Upload Article — POST /upload
# ---------------------------------------------------------------------------

_UPLOAD_MAX_BYTES = 10 * 1024 * 1024  # 10 MB
_UPLOAD_CHUNK_CAP = 50


try:
    from markitdown import MarkItDown as _MarkItDown  # type: ignore[import]
    _MARKITDOWN: _MarkItDown | None = _MarkItDown()
except ImportError:
    _MARKITDOWN = None

try:
    import docx as _docx_module  # python-docx — optional dep (upload extras)
    _DOCX_EXPORT_AVAILABLE = True
except ImportError:
    _DOCX_EXPORT_AVAILABLE = False


def _extract_text_from_bytes(filename: str, content: bytes) -> str:
    """Extract plain text from file content. Supports .md, .pdf, .docx.

    Prefers markitdown for PDF/DOCX (produces structured Markdown).
    Falls back to pdfplumber/python-docx if markitdown is not installed.
    """
    import os
    import tempfile

    ext = Path(filename).suffix.lower()
    if ext == ".md":
        return content.decode("utf-8", errors="replace")
    if _MARKITDOWN is not None and ext in (".pdf", ".docx"):
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        try:
            result = _MARKITDOWN.convert(tmp_path)
            return result.text_content or ""
        finally:
            os.unlink(tmp_path)
    if ext == ".pdf":
        import io
        import pdfplumber  # optional dep: pip install pdfplumber
        pages = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages[:200]:  # hard cap at 200 pages
                text = page.extract_text()
                if text:
                    pages.append(text)
        return "\n\n".join(pages)
    if ext == ".docx":
        import io
        import docx  # python-docx: pip install python-docx
        doc = docx.Document(io.BytesIO(content))
        return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
    raise ValueError(f"Unsupported file type: {ext!r}. Use .md, .pdf, or .docx.")


def _chunk_and_index_sync(
    filename: str,
    title: str,
    doc_type: str,
    tags: str,
    raw_text: str,
) -> tuple[int, str | None, dict | None]:
    """
    Insert document + chunks into DB, enqueue for background embedding,
    and run synchronous quality check (Tiers A+B+C).
    Returns (chunk_count, optional_warning, quality_info_or_None).
    Runs in a thread (blocking I/O). Embedding is handled by _embedding_worker.
    """
    from indexer import _chunk_document

    # Auto-format .md content before indexing if the setting is enabled
    if Path(filename).suffix.lower() == ".md" and _AUTO_FORMAT_ON_UPLOAD:
        try:
            import mdformat  # type: ignore[import]
            raw_text = mdformat.text(raw_text, extensions=["gfm"], options={"wrap": "keep"})
        except Exception:
            pass  # mdformat not installed or failed — index as-is

    filepath = f"_uploaded/{filename}"
    chunks = _chunk_document(raw_text, doc_type)

    cap_warning: str | None = None
    if len(chunks) > _UPLOAD_CHUNK_CAP:
        cap_warning = (
            f"Chunk cap ({_UPLOAD_CHUNK_CAP}) reached — "
            f"content beyond chunk {_UPLOAD_CHUNK_CAP} was not indexed"
        )
        chunks = chunks[:_UPLOAD_CHUNK_CAP]

    with _conn() as conn:
        conn.execute(
            """INSERT OR IGNORE INTO documents
               (filepath, filename, title, content, doc_type, tags,
                category, tm_number, topic_keywords, date_added, mtime, sha256)
               VALUES (?,?,?,?,?,?,?,?,?,datetime('now'),0,'')""",
            (filepath, filename, title, raw_text, doc_type, tags, "", None, ""),
        )
        if conn.execute("SELECT changes()").fetchone()[0] == 0:
            raise FileExistsError(f"Filename '{filename}' already exists in the knowledge base.")

        doc_id = conn.execute(
            "SELECT id FROM documents WHERE filepath = ?", (filepath,)
        ).fetchone()["id"]

        chunk_ids: list[int] = []
        for chunk in chunks:
            cur = conn.execute(
                "INSERT INTO chunks (doc_id, ordinal, heading_path, chunk_text) VALUES (?,?,?,?)",
                (doc_id, chunk.ordinal, chunk.heading_path, chunk.chunk_text),
            )
            cid = cur.lastrowid
            conn.execute(
                "INSERT INTO chunks_fts(rowid, heading_path, chunk_text) VALUES (?,?,?)",
                (cid, chunk.heading_path, chunk.chunk_text),
            )
            chunk_ids.append(cid)
        conn.commit()

    # Enqueue for background embedding (priority=1: user is waiting on dashboard)
    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT INTO embed_queue (doc_id, chunks_count, priority) VALUES (?, ?, 1)",
                (doc_id, len(chunk_ids))
            )
            conn.commit()
    except sqlite3.OperationalError as _e:
        if "no such table" in str(_e).lower():
            _logger.warning("embed_queue not ready — upload will be re-queued on next startup")
        else:
            raise

    # Auto quality check (Tiers A+B+C — no Ollama)
    quality_info: dict | None = None
    try:
        quality_info = _check_and_save_quality({
            "id": doc_id, "filepath": f"_uploaded/{filename}",
            "filename": filename, "title": title,
            "content": raw_text, "doc_type": doc_type,
            "tags": tags, "date_added": "",
        })
    except Exception as _qe:
        _logger.warning(f"Quality auto-check skipped for '{filename}': {_qe}")

    return len(chunk_ids), cap_warning, quality_info


@mcp.custom_route("/upload", methods=["POST"])
async def _route_upload(request: Request) -> JSONResponse:
    """Accept a .md / .pdf / .docx file and index it into the knowledge base."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    content_type = request.headers.get("content-type", "")
    if "multipart/form-data" not in content_type:
        return JSONResponse({"error": "Expected multipart/form-data"}, status_code=400)

    try:
        form = await request.form()
    except Exception as exc:
        return JSONResponse({"error": f"Could not parse form: {exc}"}, status_code=400)

    file_obj = form.get("file")
    if file_obj is None:
        return JSONResponse({"error": "Missing 'file' field in form data"}, status_code=400)

    filename = getattr(file_obj, "filename", None) or "upload.md"
    content = await file_obj.read()

    if len(content) > _UPLOAD_MAX_BYTES:
        return JSONResponse({"error": "File exceeds 10 MB limit"}, status_code=413)

    ext = Path(filename).suffix.lower()
    if ext not in {".md", ".pdf", ".docx"}:
        return JSONResponse({"error": f"Unsupported file type: {ext!r}. Use .md, .pdf, or .docx."}, status_code=400)

    title = str(form.get("title", "")).strip() or Path(filename).stem.replace("_", " ").title()
    doc_type = str(form.get("doc_type", "knowledge")).strip() or "knowledge"
    tags = str(form.get("tags", "")).strip()

    try:
        raw_text = await asyncio.to_thread(_extract_text_from_bytes, filename, content)
    except ImportError as exc:
        return JSONResponse(
            {"error": f"Optional dependency missing for {ext} files: {exc}. "
             f"Install with: pip install knowledge-mcp-server[upload]"},
            status_code=422,
        )
    except Exception as exc:
        return JSONResponse({"error": f"Could not extract text: {exc}"}, status_code=422)

    label = _DOCTYPE_TO_LABEL_SRV.get(doc_type, "Knowledge")
    raw_text = _inject_doc_type_field(raw_text, label)

    try:
        chunk_count, cap_warning, quality_info = await asyncio.to_thread(
            _chunk_and_index_sync, filename, title, doc_type, tags, raw_text
        )
    except FileExistsError as exc:
        return JSONResponse({"error": str(exc)}, status_code=409)
    except Exception as exc:
        _logger.error(f"Upload indexing failed: {exc}")
        return JSONResponse({"error": f"Indexing failed: {exc}"}, status_code=500)

    resp: dict = {"ok": True, "chunks": chunk_count}
    if cap_warning:
        resp["chunk_warning"] = cap_warning
    if quality_info:
        resp["quality"] = quality_info
    return JSONResponse(resp)


@mcp.custom_route("/api/classify-preview", methods=["POST"])
async def _route_classify_preview(request: Request) -> JSONResponse:
    """Return an Ollama doc-type suggestion for a not-yet-uploaded article.

    Body: {"title": "...", "tags": "...", "excerpt": "..."}  (excerpt = first ~200 chars)
    Returns: {"label": "Dev Tools & MCP", "doc_type": "dev_tool", "confidence": 0.87}
    Falls back to {"label": "Knowledge", "doc_type": "knowledge", "confidence": 0.0} on error.
    """
    _FALLBACK = {"label": "Knowledge", "doc_type": "knowledge", "confidence": 0.0}
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(_FALLBACK)

    doc = {
        "id": "preview",
        "title": str(body.get("title", "")).strip(),
        "tags": str(body.get("tags", "")).strip(),
        "content": str(body.get("excerpt", ""))[:200],
    }

    try:
        from folders import _classify_by_ollama, _parse_ollama_classify
        result = await asyncio.to_thread(_classify_by_ollama, doc, _sync_ollama_generate, _logger)
        if result is None:
            return JSONResponse(_FALLBACK)
        _folder_slug, doc_type, confidence, _reason = result
        label = _DOCTYPE_TO_LABEL_SRV.get(doc_type or "knowledge", "Knowledge")
        return JSONResponse({
            "label": label,
            "doc_type": doc_type or "knowledge",
            "confidence": round(confidence, 2),
        })
    except Exception as exc:
        _logger.warning(f"classify-preview failed: {exc}")
        return JSONResponse(_FALLBACK)


# ---------------------------------------------------------------------------
# Built-in Tools REST API
# ---------------------------------------------------------------------------
@mcp.custom_route("/builtin-tools", methods=["GET"])
async def _route_builtin_tools_get(request: Request) -> JSONResponse:
    cfg = _load_builtin_tools_config()
    return JSONResponse({
        "tools": [
            {"name": name, "enabled": cfg.get(name, True), "description": desc}
            for name, desc in _BUILTIN_TOOL_DEFAULTS.items()
        ]
    })


@mcp.custom_route("/builtin-tools", methods=["POST"])
async def _route_builtin_tools_set(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Request body must be a JSON object"}, status_code=400)
    tool_name = body.get("tool_name")
    enabled   = body.get("enabled")
    if tool_name not in _BUILTIN_TOOL_DEFAULTS:
        return JSONResponse({"error": f"Unknown built-in tool: {tool_name!r}"}, status_code=400)
    if not isinstance(enabled, bool):
        return JSONResponse({"error": "'enabled' must be a boolean"}, status_code=400)
    try:
        cfg = _load_builtin_tools_config()
        cfg[tool_name] = enabled
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta VALUES ('builtin_tools_config', ?)",
                (json.dumps(cfg),),
            )
    except Exception as exc:
        return JSONResponse({"error": f"DB error: {exc}"}, status_code=503)
    _logger.info(f"Built-in tool '{tool_name}' {'enabled' if enabled else 'disabled'}")
    _trigger_restart()
    return JSONResponse({"ok": True, "tool_name": tool_name, "enabled": enabled, "restarting": True})


# ---------------------------------------------------------------------------
# Topic Cards REST API
# ---------------------------------------------------------------------------

def _trigger_restart() -> None:
    """Terminate the process after a short delay so the HTTP response can flush.
    NSSM (or the process manager) sees the exit and relaunches the service.
    os._exit() is used instead of sys.exit() because sys.exit() in a non-main
    thread only raises SystemExit in that thread — it does not kill the process.
    """
    def _do() -> None:
        time.sleep(0.5)
        _logger.info("Restarting server (tool configuration changed)…")
        os._exit(0)
    threading.Thread(target=_do, daemon=True).start()


@mcp.custom_route("/cards", methods=["GET"])
async def _route_cards_list(request: Request) -> JSONResponse:
    """List all topic cards."""
    try:
        return JSONResponse(_db_get_cards())
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)


@mcp.custom_route("/cards", methods=["POST"])
async def _route_cards_create(request: Request) -> JSONResponse:
    """Create a new topic card and trigger a server restart."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    display_name  = (body.get("display_name") or "").strip()
    tool_name     = (body.get("tool_name") or "").strip()
    when_to_use   = (body.get("when_to_use") or "").strip()
    when_not_to_use = (body.get("when_not_to_use") or "").strip() or None
    filter_types  = body.get("filter_types")
    filter_tags   = (body.get("filter_tags") or "").strip() or None
    filter_path   = (body.get("filter_path") or "").strip() or None

    if not display_name or not tool_name or not when_to_use:
        return JSONResponse({"error": "display_name, tool_name, and when_to_use are required"}, status_code=400)
    if not _TOOL_NAME_RE.match(tool_name):
        return JSONResponse({"error": "tool_name must be lowercase snake_case, 2–40 chars"}, status_code=400)
    if f"search_{tool_name}" in _STATIC_TOOL_NAMES:
        return JSONResponse({"error": f"'search_{tool_name}' conflicts with a built-in tool"}, status_code=409)

    # Double-write: description column stays non-NULL (existing constraint); when_to_use is the source of truth
    description = when_to_use
    ft_json = json.dumps(filter_types) if isinstance(filter_types, list) else None

    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT INTO topic_cards "
                "(display_name, tool_name, description, when_to_use, when_not_to_use, filter_types, filter_tags, filter_path)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (display_name, tool_name, description, when_to_use, when_not_to_use, ft_json, filter_tags, filter_path),
            )
    except sqlite3.IntegrityError:
        return JSONResponse({"error": f"tool_name '{tool_name}' already exists"}, status_code=409)
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)

    _logger.info(f"Card created: search_{tool_name}")
    return JSONResponse({"ok": True, "tool_name": f"search_{tool_name}"})


@mcp.custom_route("/cards/{card_id}", methods=["PUT"])
async def _route_cards_update(request: Request) -> JSONResponse:
    """Update a topic card and trigger a server restart."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        card_id = int(request.path_params["card_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid card ID"}, status_code=400)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    display_name    = (body.get("display_name") or "").strip()
    tool_name       = (body.get("tool_name") or "").strip()
    when_to_use     = (body.get("when_to_use") or "").strip()
    when_not_to_use = (body.get("when_not_to_use") or "").strip() or None
    filter_types    = body.get("filter_types")
    filter_tags     = (body.get("filter_tags") or "").strip() or None
    filter_path     = (body.get("filter_path") or "").strip() or None

    if not display_name or not tool_name or not when_to_use:
        return JSONResponse({"error": "display_name, tool_name, and when_to_use are required"}, status_code=400)
    if not _TOOL_NAME_RE.match(tool_name):
        return JSONResponse({"error": "tool_name must be lowercase snake_case, 2–40 chars"}, status_code=400)
    if f"search_{tool_name}" in _STATIC_TOOL_NAMES:
        return JSONResponse({"error": f"'search_{tool_name}' conflicts with a built-in tool"}, status_code=409)

    # Double-write: description column stays non-NULL; when_to_use is the source of truth
    description = when_to_use
    ft_json = json.dumps(filter_types) if isinstance(filter_types, list) else None

    try:
        with _conn(load_vec=False) as conn:
            result = conn.execute(
                "UPDATE topic_cards SET display_name=?, tool_name=?, description=?,"
                " when_to_use=?, when_not_to_use=?, filter_types=?, filter_tags=?, filter_path=?, updated_at=datetime('now')"
                " WHERE id=?",
                (display_name, tool_name, description, when_to_use, when_not_to_use, ft_json, filter_tags, filter_path, card_id),
            )
            if result.rowcount == 0:
                return JSONResponse({"error": "Card not found"}, status_code=404)
    except sqlite3.IntegrityError:
        return JSONResponse({"error": f"tool_name '{tool_name}' already exists"}, status_code=409)
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)

    _logger.info(f"Card {card_id} updated")
    return JSONResponse({"ok": True})


@mcp.custom_route("/cards/{card_id}", methods=["DELETE"])
async def _route_cards_delete(request: Request) -> JSONResponse:
    """Delete a topic card and trigger a server restart."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        card_id = int(request.path_params["card_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid card ID"}, status_code=400)
    try:
        with _conn(load_vec=False) as conn:
            result = conn.execute("DELETE FROM topic_cards WHERE id=?", (card_id,))
            if result.rowcount == 0:
                return JSONResponse({"error": "Card not found"}, status_code=404)
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)

    _logger.info(f"Card {card_id} deleted")
    return JSONResponse({"ok": True})


@mcp.custom_route("/cards/restart", methods=["POST"])
async def _route_cards_restart(request: Request) -> JSONResponse:
    """Trigger a server restart to apply pending topic card changes. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    _logger.info("Restart requested via /cards/restart")
    _trigger_restart()
    return JSONResponse({"ok": True, "restarting": True})


# ---------------------------------------------------------------------------
# Ollama AI Suggest — description generation for card form
# ---------------------------------------------------------------------------

def _suggest_is_disabled_in_meta() -> bool:
    """Return True if the user has manually disabled Ollama suggest via the UI."""
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'ollama_suggest_enabled'"
            ).fetchone()
            return row is not None and row["value"] == "0"
    except Exception:
        return False


@mcp.custom_route("/cards/suggest-config", methods=["GET"])
async def _route_suggest_config(request: Request) -> JSONResponse:
    """Return whether the Ollama suggest feature is enabled and usable."""
    _expansion_enabled = _QUERY_EXPANSION_ENABLED
    _expansion_timeout = _QUERY_EXPANSION_TIMEOUT
    _mcp_expansion_timeout = _MCP_EXPANSION_TIMEOUT
    if not _OLLAMA_MODEL:
        return JSONResponse({
            "enabled": False,
            "reason": "OLLAMA_MODEL not configured",
            "expansion_enabled": _expansion_enabled,
            "expansion_timeout": _expansion_timeout,
            "mcp_expansion_timeout": _mcp_expansion_timeout,
            "ollama_available": False,
        })
    try:
        import ollama as _ollama
    except ImportError:
        return JSONResponse({
            "enabled": False,
            "reason": "ollama package not installed",
            "expansion_enabled": _expansion_enabled,
            "expansion_timeout": _expansion_timeout,
            "mcp_expansion_timeout": _mcp_expansion_timeout,
            "ollama_available": False,
        })
    try:
        client = _ollama.Client(host=_OLLAMA_HOST, timeout=10)
        models_resp = client.list()
        model_names = [m.model for m in models_resp.models]
        # Allow partial match: "llama3.2" matches "llama3.2:latest"
        if not any(_OLLAMA_MODEL in n or n.startswith(_OLLAMA_MODEL) for n in model_names):
            return JSONResponse({
                "enabled": False,
                "reason": f"Model '{_OLLAMA_MODEL}' not found in Ollama (available: {', '.join(model_names[:5])})",
                "expansion_enabled": _expansion_enabled,
                "expansion_timeout": _expansion_timeout,
                "mcp_expansion_timeout": _mcp_expansion_timeout,
                "ollama_available": False,
            })
    except Exception as exc:
        return JSONResponse({
            "enabled": False,
            "reason": f"Ollama not reachable: {exc}",
            "expansion_enabled": _expansion_enabled,
            "expansion_timeout": _expansion_timeout,
            "mcp_expansion_timeout": _mcp_expansion_timeout,
            "ollama_available": False,
        })
    # Ollama is up and model is present. Now check the user's AI Suggest toggle.
    if _suggest_is_disabled_in_meta():
        return JSONResponse({
            "enabled": False,
            "reason": "Disabled in settings",
            "expansion_enabled": _expansion_enabled,
            "expansion_timeout": _expansion_timeout,
            "mcp_expansion_timeout": _mcp_expansion_timeout,
            "ollama_available": True,
        })
    return JSONResponse({
        "enabled": True,
        "model": _OLLAMA_MODEL,
        "host": _OLLAMA_HOST,
        "expansion_enabled": _expansion_enabled,
        "expansion_timeout": _expansion_timeout,
        "mcp_expansion_timeout": _mcp_expansion_timeout,
        "ollama_available": True,
    })


def _get_sample_titles(filter_types: list, limit: int = 10) -> list[str]:
    """Fetch representative article titles for suggest context."""
    conditions: list[str] = []
    params: list = []
    if filter_types:
        placeholders = ",".join("?" * len(filter_types))
        conditions.append(f"doc_type IN ({placeholders})")
        params.extend(filter_types)
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    try:
        with _conn(load_vec=False) as conn:
            rows = conn.execute(
                f"SELECT title FROM documents {where} ORDER BY RANDOM() LIMIT {limit}", params
            ).fetchall()
        return [r["title"] for r in rows]
    except Exception:
        return []


@mcp.custom_route("/cards/suggest", methods=["POST"])
async def _route_cards_suggest(request: Request) -> JSONResponse:
    """Generate a topic card description via Ollama. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "Ollama not configured"}, status_code=503)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    display_name = str(body.get("display_name", "")).strip()
    if not display_name:
        return JSONResponse({"error": "'display_name' required"}, status_code=400)
    tool_name = str(body.get("tool_name", "")).strip()
    context = f" (MCP tool name: {tool_name})" if tool_name else ""
    filter_types  = body.get("filter_types") or []
    sample_titles = _get_sample_titles(filter_types)
    context_block = (
        f"\n\nSample articles in this topic: {'; '.join(sample_titles[:10])}."
        if sample_titles else ""
    )
    prompt = (
        f"You are generating routing guidance for an MCP tool description.\n"
        f"Topic: '{display_name}'{context}\n"
        f"Knowledge base context:{context_block}\n\n"
        f"Return a JSON object with exactly two keys:\n"
        f"  \"when_to_use\": 1–3 sentences describing what this topic covers and when to use this tool.\n"
        f"  \"when_not_to_use\": 1 sentence describing what this topic does NOT cover and which tool to use instead.\n"
        f"Be specific and useful. Return only the JSON object, no intro or framing."
    )
    try:
        import ollama as _ollama
        import re as _re
        client = _ollama.Client(host=_OLLAMA_HOST, timeout=15)
        resp = await asyncio.to_thread(
            lambda: client.generate(model=_OLLAMA_MODEL, prompt=prompt, stream=False)
        )
        raw = (resp.response or "").strip()
        if not raw:
            return JSONResponse({"error": "Ollama returned empty response"}, status_code=502)
        # Extract JSON object from the response (model may wrap it in markdown code fences)
        when_to_use = when_not_to_use = ""
        json_match = _re.search(r'\{[^{}]*"when_to_use"[^{}]*\}', raw, _re.DOTALL)
        if json_match:
            try:
                parsed          = json.loads(json_match.group())
                when_to_use     = (parsed.get("when_to_use") or "").strip()
                when_not_to_use = (parsed.get("when_not_to_use") or "").strip()
            except json.JSONDecodeError:
                pass  # fall through to plain-text fallback below
        if not when_to_use:
            # Fallback: treat the whole response as when_to_use
            when_to_use     = raw
            when_not_to_use = ""
        if not when_to_use:
            return JSONResponse({"error": "Ollama returned empty when_to_use"}, status_code=502)
        return JSONResponse({"when_to_use": when_to_use, "when_not_to_use": when_not_to_use})
    except Exception as exc:
        _logger.warning(f"cards/suggest Ollama call failed: {exc}")
        return JSONResponse({"error": f"Ollama error: {exc}"}, status_code=502)


@mcp.custom_route("/search/expansion-enabled", methods=["POST"])
async def _route_search_expansion_enabled(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Request body must be a JSON object"}, status_code=400)
    enabled = body.get("enabled")
    if not isinstance(enabled, bool):
        return JSONResponse({"error": "'enabled' must be a boolean"}, status_code=400)
    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta VALUES ('query_expansion_enabled', ?)",
                ("1" if enabled else "0",),
            )
    except Exception as exc:
        return JSONResponse({"error": f"DB error: {exc}"}, status_code=503)
    global _QUERY_EXPANSION_ENABLED
    _QUERY_EXPANSION_ENABLED = enabled
    return JSONResponse({"enabled": enabled})


@mcp.custom_route("/search/expansion-timeout", methods=["POST"])
async def _route_search_expansion_timeout(request: Request) -> JSONResponse:
    """Set the Ollama query-expansion timeout for the dashboard (seconds, 0.5–180.0)."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Request body must be a JSON object"}, status_code=400)
    timeout = body.get("timeout")
    # Reject bool (subclass of int in Python), NaN, Infinity
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        return JSONResponse({"error": "'timeout' must be a number"}, status_code=400)
    if math.isnan(timeout) or math.isinf(timeout):
        return JSONResponse({"error": "'timeout' must be a finite number"}, status_code=400)
    timeout = max(0.5, min(180.0, float(timeout)))
    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta VALUES ('query_expansion_timeout', ?)",
                (str(timeout),),
            )
    except Exception as exc:
        return JSONResponse({"error": f"DB error: {exc}"}, status_code=503)
    global _QUERY_EXPANSION_TIMEOUT
    _QUERY_EXPANSION_TIMEOUT = timeout
    return JSONResponse({"timeout": timeout})


@mcp.custom_route("/search/mcp-expansion-timeout", methods=["POST"])
async def _route_search_mcp_expansion_timeout(request: Request) -> JSONResponse:
    """Set the Ollama query-expansion timeout for MCP tool calls (seconds, 0.5–10.0)."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Request body must be a JSON object"}, status_code=400)
    timeout = body.get("timeout")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        return JSONResponse({"error": "'timeout' must be a number"}, status_code=400)
    if math.isnan(timeout) or math.isinf(timeout):
        return JSONResponse({"error": "'timeout' must be a finite number"}, status_code=400)
    timeout = max(0.5, min(10.0, float(timeout)))
    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta VALUES ('mcp_expansion_timeout', ?)",
                (str(timeout),),
            )
    except Exception as exc:
        return JSONResponse({"error": f"DB error: {exc}"}, status_code=503)
    global _MCP_EXPANSION_TIMEOUT
    _MCP_EXPANSION_TIMEOUT = timeout
    return JSONResponse({"timeout": timeout})


@mcp.custom_route("/search/stream", methods=["POST"])
async def _route_search_stream(request: Request):
    """2-phase streaming search: base results immediately, then expansion merge.

    Yields NDJSON lines:
      {"phase": 1, "query": "...", "results": [...], "expanded": false}
      {"keepalive": true}          (every ~15 s while awaiting expansion)
      {"phase": 2, "query": "...", "results": [...], "expanded": true,
       "variants": [...], "expansion_ms": N}   (only if expansion improved results)
    """
    if not _index_ready:
        return JSONResponse({"error": "Index not ready"}, status_code=503)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    query = (body.get("query") or "").strip()
    if not query:
        return JSONResponse({"error": "query is required"}, status_code=400)
    debug = body.get("debug", False)

    from starlette.responses import StreamingResponse as _StreamingResponse

    timeout_s = _QUERY_EXPANSION_TIMEOUT  # snapshot

    async def _stream():
        safe_query = _sanitize_fts_query(query)
        expand_task = None
        t0 = time.monotonic()
        variants: list[str] = []
        _exp_ms = 0
        phase1_results: list[dict] = []
        hit_fps: list[str] = []

        try:
            expand_task = (
                asyncio.create_task(_expand_query(query, timeout_s))
                if _QUERY_EXPANSION_ENABLED
                else None
            )
            # Phase 1 — base search; materialise rows to plain dicts before conn closes.
            seen_fps1: set[str] = set()
            with _conn() as conn:
                fts_base = _fts_search(safe_query, conn, limit=30)
                sem_rows = _semantic_search(query, conn, k=30)
                fused = _rrf_fuse(fts_base, sem_rows)
                rank = 0
                for score, row in fused:
                    fp = row["filepath"]
                    if fp in seen_fps1:
                        continue
                    seen_fps1.add(fp)
                    rank += 1
                    hit_fps.append(fp)
                    section = (row["heading_path"] or "—")
                    _exc = row["excerpt"] if "excerpt" in row.keys() else None
                    excerpt = (_exc or row["chunk_text"][:200] or "")
                    result: dict = {
                        "rank": rank,
                        "doc_id": row["doc_id"],
                        "title": row["title"],
                        "filepath": fp,
                        "section": section,
                        "doc_type": row["doc_type"],
                        "category": row["category"] or "",
                        "excerpt": excerpt,
                        "score": round(score, 6),
                    }
                    if debug:
                        result["_debug"] = {"chunk_id": row["chunk_id"]}
                    phase1_results.append(result)
                _record_hits(hit_fps, query, "dashboard_search")

            yield (json.dumps({
                "phase": 1,
                "query": query,
                "results": phase1_results,
                "expanded": False,
            }) + "\n").encode()

            if expand_task is None:
                return

            # Keepalive loop while waiting for expansion.
            while not expand_task.done():
                try:
                    variants, _exp_ms = await asyncio.wait_for(
                        asyncio.shield(expand_task), timeout=15.0
                    )
                    break
                except asyncio.TimeoutError:
                    yield (json.dumps({"keepalive": True}) + "\n").encode()
                except Exception:
                    break

            # Guard against a race where the task completed at the exact tick the
            # 15s wait_for fired — TimeoutError raised but task.done() is True by
            # the time the while condition re-evaluates, leaving variants=[].
            if not variants and expand_task is not None and expand_task.done():
                try:
                    variants, _exp_ms = expand_task.result()
                except Exception:
                    variants = []

            if not variants:
                return

            # Phase 2 — re-search with expanded queries; materialise to plain dicts.
            phase2_results: list[dict] = []
            hit_fps2: list[str] = []
            seen_fps2: set[str] = set()
            with _conn() as conn:
                variant_queries = [_sanitize_fts_query(v) for v in variants]
                all_fts = [_fts_search(safe_query, conn, limit=30)] + [
                    _fts_search(q, conn, limit=30) for q in variant_queries
                ]
                fts_rows = _multi_fts_rrf(all_fts)
                sem_rows2 = _semantic_search(query, conn, k=30)
                sparse_rows2 = _sparse_search(query, conn, k=30)
                fused2 = _rrf_fuse(fts_rows, sem_rows2, sparse_rows2)
                rank2 = 0
                for score, row in fused2:
                    fp = row["filepath"]
                    if fp in seen_fps2:
                        continue
                    seen_fps2.add(fp)
                    rank2 += 1
                    hit_fps2.append(fp)
                    section = (row["heading_path"] or "—")
                    _exc = row["excerpt"] if "excerpt" in row.keys() else None
                    excerpt = (_exc or row["chunk_text"][:200] or "")
                    result2: dict = {
                        "rank": rank2,
                        "doc_id": row["doc_id"],
                        "title": row["title"],
                        "filepath": fp,
                        "section": section,
                        "doc_type": row["doc_type"],
                        "category": row["category"] or "",
                        "excerpt": excerpt,
                        "score": round(score, 6),
                    }
                    if debug:
                        result2["_debug"] = {"chunk_id": row["chunk_id"]}
                    phase2_results.append(result2)
                _record_hits(hit_fps2, query, "dashboard_search")

            yield (json.dumps({
                "phase": 2,
                "query": query,
                "results": phase2_results,
                "expanded": True,
                "variants": variants,
                "expansion_ms": _exp_ms,
            }) + "\n").encode()

        finally:
            if expand_task is not None and not expand_task.done():
                expand_task.cancel()
            if _QUERY_EXPANSION_ENABLED:
                _record_expansion(query, variants, _exp_ms)

    return _StreamingResponse(_stream(), media_type="application/x-ndjson")



async def _route_suggest(request: Request) -> JSONResponse:
    """Generate a card description using the local Ollama model."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    if not _OLLAMA_MODEL:
        return JSONResponse({"error": "OLLAMA_MODEL not configured"}, status_code=503)
    try:
        import ollama as _ollama
    except ImportError:
        return JSONResponse({"error": "ollama package not installed"}, status_code=503)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    display_name = (body.get("display_name") or "").strip()
    tool_name    = (body.get("tool_name") or "").strip()
    if not display_name:
        return JSONResponse({"error": "display_name is required"}, status_code=400)

    # Search KB for context
    context_lines: list[str] = []
    try:
        safe_q = _sanitize_fts_query(display_name)
        with _conn() as conn:
            fts_rows = _fts_search(safe_q, conn, limit=5)
            sem_rows = _semantic_search(display_name, conn, k=5)
            fused    = _rrf_fuse(fts_rows, sem_rows, top_k=5)
        for i, (_, row) in enumerate(fused, 1):
            tags_str    = (row["tags"] or "—")
            excerpt_str = (row["excerpt"] if "excerpt" in row.keys() else row["chunk_text"])[:120]
            context_lines.append(
                f'{i}. "{row["title"]}" ({row["doc_type"]}) — tags: {tags_str} — {excerpt_str}'
            )
    except Exception:
        pass  # generate without KB context if index not ready

    tool_label = f"search_{tool_name}" if tool_name else f"search_{display_name.lower().replace(' ', '_')}"
    context_block = "\n".join(context_lines) if context_lines else "(index not ready — no context available)"

    prompt = (
        f"You are writing a tool description for an MCP (Model Context Protocol) search tool "
        f"used by an AI coding assistant.\n\n"
        f"Tool name: {tool_label}\n"
        f"Topic: {display_name}\n\n"
        f"Top matching documents in the knowledge base:\n{context_block}\n\n"
        f"Write a 1-2 sentence description that explains:\n"
        f"- What domain or topic this tool covers\n"
        f"- When an AI assistant should call THIS tool specifically instead of a generic search\n\n"
        f"Return ONLY the description text. No quotes, no preamble, no explanation."
    )

    import asyncio
    try:
        response = await asyncio.to_thread(
            _ollama.Client(host=_OLLAMA_HOST, timeout=30).generate,
            model=_OLLAMA_MODEL,
            prompt=prompt,
            stream=False,
        )
        description = response.response.strip()
        if not description:
            return JSONResponse({"error": "Model returned empty response"}, status_code=503)
        return JSONResponse({"description": description})
    except Exception as exc:
        _logger.warning(f"Ollama suggest failed: {exc}")
        return JSONResponse({"error": f"Suggest failed: {exc}"}, status_code=503)


@mcp.custom_route("/cards/suggest-enabled", methods=["POST"])
async def _route_suggest_toggle(request: Request) -> JSONResponse:
    """Enable or disable the Ollama suggest feature without editing .env."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    enabled = body.get("enabled")
    if not isinstance(enabled, bool):
        return JSONResponse({"error": "'enabled' must be a boolean"}, status_code=400)
    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta VALUES ('ollama_suggest_enabled', ?)",
                ("1" if enabled else "0",),
            )
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)
    _logger.info(f"Ollama suggest {'enabled' if enabled else 'disabled'} via settings")
    return JSONResponse({"ok": True, "enabled": enabled})


# ---------------------------------------------------------------------------
# Ollama management — model listing, config, pull, stop
# ---------------------------------------------------------------------------

@mcp.custom_route("/ollama/models", methods=["GET"])
async def _route_ollama_models(request: Request) -> JSONResponse:
    """Return installed Ollama models sorted heaviest first (largest on-disk size)."""
    try:
        import ollama as _ollama
    except ImportError:
        return JSONResponse({"error": "ollama package not installed"}, status_code=503)
    try:
        client = _ollama.Client(host=_OLLAMA_HOST, timeout=10)
        resp = client.list()
        models = sorted(resp.models, key=lambda m: m.size or 0, reverse=True)
        return JSONResponse([
            {
                "model": m.model,
                "parameter_size": (m.details.parameter_size if m.details else None) or "",
                "size_gb": round((m.size or 0) / 1e9, 1),
            }
            for m in models
        ])
    except Exception as exc:
        return JSONResponse({"error": f"Ollama not reachable: {exc}"}, status_code=503)


@mcp.custom_route("/ollama/config", methods=["POST"])
async def _route_ollama_config(request: Request) -> JSONResponse:
    """Save Ollama host, model, and/or exe_path to the meta table and apply immediately."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    host_in_body = "host" in body
    model_in_body = "model" in body
    exe_path_in_body = "exe_path" in body
    host     = (body.get("host")     or "").strip()
    model    = (body.get("model")    or "").strip()
    exe_path = (body.get("exe_path") or "").strip()

    if not host_in_body and not model_in_body and not exe_path_in_body:
        return JSONResponse({"error": "Nothing to update — provide host/model or exe_path"}, status_code=400)

    # Validate host format when host is explicitly provided
    if host_in_body:
        if not (host.startswith("http://") or host.startswith("https://")):
            return JSONResponse({"error": "host must start with http:// or https://"}, status_code=400)
        # Verify model exists in Ollama before saving (uses the submitted host)
        if model:
            try:
                import ollama as _ollama
                client = _ollama.Client(host=host, timeout=10)
                resp = client.list()
                model_names = [m.model for m in resp.models]
                if not any(model in n or n.startswith(model) for n in model_names):
                    available = ", ".join(model_names[:5]) or "none"
                    return JSONResponse(
                        {"error": f"Model '{model}' not found in Ollama (available: {available})"},
                        status_code=422,
                    )
            except ImportError:
                pass  # package missing — skip validation, save anyway
            except Exception as exc:
                return JSONResponse({"error": f"Could not verify model — Ollama not reachable: {exc}"}, status_code=503)

    global _OLLAMA_HOST, _OLLAMA_MODEL, _OLLAMA_EXE_PATH
    if host_in_body:
        _OLLAMA_HOST = host
    if model_in_body:
        _OLLAMA_MODEL = model
    if exe_path_in_body:
        _OLLAMA_EXE_PATH = exe_path
    _save_ollama_config(_OLLAMA_HOST, _OLLAMA_MODEL, _OLLAMA_EXE_PATH)
    _logger.info(f"Ollama config updated via UI: host={_OLLAMA_HOST!r} model={_OLLAMA_MODEL!r} exe_path={_OLLAMA_EXE_PATH!r}")
    return JSONResponse({"ok": True})


@mcp.custom_route("/ollama/pull", methods=["POST"])
async def _route_ollama_pull(request: Request):
    """Pull an Ollama model and stream progress as NDJSON."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        import ollama as _ollama
    except ImportError:
        return JSONResponse({"error": "ollama package not installed"}, status_code=503)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    model = (body.get("model") or "").strip()
    if not model:
        return JSONResponse({"error": "model is required"}, status_code=400)

    import asyncio
    from starlette.responses import StreamingResponse as _StreamingResponse

    aqueue: asyncio.Queue = asyncio.Queue()
    loop = asyncio.get_event_loop()

    def _pull_worker() -> None:
        try:
            client = _ollama.Client(host=_OLLAMA_HOST, timeout=600)
            for chunk in client.pull(model, stream=True):
                item = (json.dumps({
                    "status": chunk.status,
                    "total": chunk.total,
                    "completed": chunk.completed,
                }) + "\n").encode()
                loop.call_soon_threadsafe(aqueue.put_nowait, item)
        except Exception as exc:
            _logger.error(f"Ollama pull failed for {model!r}: {exc}")
            loop.call_soon_threadsafe(
                aqueue.put_nowait,
                (json.dumps({"status": "error", "error": str(exc)}) + "\n").encode(),
            )
        finally:
            loop.call_soon_threadsafe(aqueue.put_nowait, None)

    loop.run_in_executor(None, _pull_worker)

    async def _stream():
        while True:
            item = await aqueue.get()
            if item is None:
                break
            yield item

    _logger.info(f"Ollama pull started for model {model!r}")
    return _StreamingResponse(_stream(), media_type="application/x-ndjson")


@mcp.custom_route("/ollama/delete", methods=["POST"])
async def _route_ollama_delete(request: Request) -> JSONResponse:
    """Delete an installed Ollama model. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        import ollama as _ollama
    except ImportError:
        return JSONResponse({"error": "ollama package not installed"}, status_code=503)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    model = (body.get("model") or "").strip()
    if not model:
        return JSONResponse({"error": "model is required"}, status_code=400)
    try:
        client = _ollama.Client(host=_OLLAMA_HOST, timeout=30)
        client.delete(model)
        _logger.info(f"Ollama model deleted: {model!r}")
        return JSONResponse({"status": "deleted", "model": model})
    except Exception as exc:
        return JSONResponse({"error": f"Delete failed: {exc}"}, status_code=503)


def _find_ollama_exe() -> str:
    """Return the path to the ollama executable, checking stored path, PATH, then known locations."""
    import shutil
    if _OLLAMA_EXE_PATH and Path(_OLLAMA_EXE_PATH).exists():
        return _OLLAMA_EXE_PATH
    found = shutil.which("ollama")
    if found:
        return found
    if sys.platform == "win32":
        candidates = [
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe",
            Path(os.environ.get("PROGRAMFILES", "")) / "Ollama" / "ollama.exe",
            Path("C:/ProgramData/ollama/ollama.exe"),
        ]
        for p in candidates:
            if p.exists():
                return str(p)
    raise FileNotFoundError("ollama executable not found in PATH or known install locations")


@mcp.custom_route("/ollama/exe", methods=["GET"])
async def _route_ollama_exe(request: Request) -> JSONResponse:
    """Return the resolved Ollama exe path and default source dir for the copy-to-shared UI."""
    try:
        exe = _find_ollama_exe()
        source_dir = str(Path(exe).parent)
    except FileNotFoundError:
        exe = ""
        if sys.platform == "win32":
            source_dir = str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama")
        else:
            source_dir = ""
    default_target = "C:\\ProgramData\\ollama" if sys.platform == "win32" else "/opt/ollama"
    shared_exe = Path(_OLLAMA_EXE_PATH) if _OLLAMA_EXE_PATH else None
    return JSONResponse({
        "exe": exe,
        "stored_exe": _OLLAMA_EXE_PATH,
        "default_source": source_dir,
        "default_target": default_target,
        "shared_exists": bool(shared_exe and shared_exe.exists()),
    })


@mcp.custom_route("/ollama/start", methods=["POST"])
async def _route_ollama_start(request: Request) -> JSONResponse:
    """Start the local Ollama server process."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    import subprocess
    try:
        exe = _find_ollama_exe()
        env = dict(os.environ)
        # When using a stored (shared) exe path, redirect model storage to {exe_dir}/models/
        if _OLLAMA_EXE_PATH:
            shared_models = Path(_OLLAMA_EXE_PATH).parent / "models"
            if shared_models.exists():
                env["OLLAMA_MODELS"] = str(shared_models)
        kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "env": env}
        if sys.platform == "win32":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        subprocess.Popen([exe, "serve"], **kwargs)
        _logger.info(f"Ollama start requested via Settings UI (exe: {exe})")
        return JSONResponse({"ok": True})
    except FileNotFoundError as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)


@mcp.custom_route("/ollama/copy-to-shared", methods=["POST"])
async def _route_ollama_copy_to_shared(request: Request):
    """Copy Ollama binary (and optionally models) to a shared location, streaming NDJSON progress."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    import asyncio
    import shutil as _shutil
    from starlette.responses import StreamingResponse as _StreamingResponse

    try:
        default_src = str(Path(_find_ollama_exe()).parent)
    except FileNotFoundError:
        default_src = ""
    source_dir = (body.get("source_dir") or default_src).strip()
    target_dir = (body.get("target_dir") or "C:/ProgramData/ollama").strip()
    copy_models: bool = bool(body.get("copy_models", False))

    if not source_dir:
        return JSONResponse({"error": "source_dir is required (Ollama exe not found)"}, status_code=400)
    if not Path(source_dir).exists():
        return JSONResponse({"error": f"source_dir does not exist: {source_dir}"}, status_code=400)

    aqueue: asyncio.Queue = asyncio.Queue()
    loop = asyncio.get_event_loop()

    def _copy_worker() -> None:
        try:
            target = Path(target_dir)
            if Path(source_dir).resolve() == target.resolve():
                raise ValueError("Source and target are the same directory — nothing to copy.")
            loop.call_soon_threadsafe(aqueue.put_nowait,
                (json.dumps({"status": "copying", "step": "exe",
                             "msg": f"Copying Ollama binary from {source_dir}…"}) + "\n").encode())
            _shutil.copytree(source_dir, str(target), dirs_exist_ok=True)
            new_exe = target / "ollama.exe"
            loop.call_soon_threadsafe(aqueue.put_nowait,
                (json.dumps({"status": "copying", "step": "exe",
                             "msg": f"Binary copied to {target}"}) + "\n").encode())

            if copy_models:
                models_src = Path(os.environ.get("USERPROFILE", "")) / ".ollama" / "models"
                if not models_src.exists():
                    loop.call_soon_threadsafe(aqueue.put_nowait,
                        (json.dumps({"status": "error",
                                     "error": f"Models source not found: {models_src} — USERPROFILE may be unset (running as SYSTEM?)"}) + "\n").encode())
                    loop.call_soon_threadsafe(aqueue.put_nowait, None)
                    return
                models_dst = target / "models"
                files_only = [f for f in models_src.rglob("*") if f.is_file()]
                total = len(files_only)
                for i, f in enumerate(files_only):
                    rel = f.relative_to(models_src)
                    dst_f = models_dst / rel
                    dst_f.parent.mkdir(parents=True, exist_ok=True)
                    _shutil.copy2(str(f), str(dst_f))
                    if i % 10 == 0 or i == total - 1:
                        loop.call_soon_threadsafe(aqueue.put_nowait,
                            (json.dumps({"status": "copying", "step": "models",
                                         "n": i + 1, "total": total}) + "\n").encode())

            global _OLLAMA_EXE_PATH
            _OLLAMA_EXE_PATH = str(new_exe)
            _save_ollama_config(_OLLAMA_HOST, _OLLAMA_MODEL, _OLLAMA_EXE_PATH)
            _logger.info(f"Ollama copied to shared location: {new_exe}")
            loop.call_soon_threadsafe(aqueue.put_nowait,
                (json.dumps({"status": "done", "exe": str(new_exe)}) + "\n").encode())
        except Exception as exc:
            _logger.error(f"Ollama copy-to-shared failed: {exc}")
            loop.call_soon_threadsafe(aqueue.put_nowait,
                (json.dumps({"status": "error", "error": str(exc)}) + "\n").encode())
        finally:
            loop.call_soon_threadsafe(aqueue.put_nowait, None)

    loop.run_in_executor(None, _copy_worker)

    async def _stream():
        while True:
            item = await aqueue.get()
            if item is None:
                break
            yield item

    return _StreamingResponse(_stream(), media_type="application/x-ndjson")


@mcp.custom_route("/ollama/stop", methods=["POST"])
async def _route_ollama_stop(request: Request) -> JSONResponse:
    """Kill the local Ollama process."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    import subprocess
    _logger.warning("Ollama stop requested via Settings UI")
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/IM", "ollama.exe"], capture_output=True)
        subprocess.run(["taskkill", "/F", "/IM", "ollama app.exe"], capture_output=True)
    else:
        subprocess.run(["pkill", "-f", "ollama"], capture_output=True)
    return JSONResponse({"ok": True})


# ---------------------------------------------------------------------------
# Similarity config routes
# ---------------------------------------------------------------------------

@mcp.custom_route("/similarity-config", methods=["GET"])
async def _route_similarity_config_get(_request: Request) -> JSONResponse:
    """Return current similarity thresholds."""
    with _conn(load_vec=False) as conn:
        sim, dup = _get_sim_thresholds(conn)
    return JSONResponse({"sim_similar": sim, "sim_likely_duplicate": dup})


@mcp.custom_route("/similarity-config", methods=["POST"])
async def _route_similarity_config_post(request: Request) -> JSONResponse:
    """Save similarity thresholds to meta. Requires admin token."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    sim = body.get("sim_similar")
    dup = body.get("sim_likely_duplicate")
    if not isinstance(sim, (int, float)) or not (0.0 <= sim <= 1.0):
        return JSONResponse({"error": "sim_similar must be a float 0.0–1.0"}, status_code=400)
    if not isinstance(dup, (int, float)) or not (0.0 <= dup <= 1.0):
        return JSONResponse({"error": "sim_likely_duplicate must be a float 0.0–1.0"}, status_code=400)
    if sim >= dup:
        return JSONResponse({"error": "sim_similar must be less than sim_likely_duplicate"}, status_code=400)
    with _conn(load_vec=False) as conn:
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('sim_similar_threshold', ?)", (str(sim),))
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('sim_likely_duplicate_threshold', ?)", (str(dup),))
        conn.commit()
    return JSONResponse({"ok": True, "sim_similar": sim, "sim_likely_duplicate": dup})


# ---------------------------------------------------------------------------
# Similarity detection routes (Part 1)
# ---------------------------------------------------------------------------

def _sim_pair_to_dict(row, conn, dup_threshold: float) -> dict:
    """Convert a doc_similarities row to the API response shape."""
    def _doc_info(doc_id: int) -> dict:
        r = conn.execute(
            "SELECT id, title, doc_type, tags, date_added FROM documents WHERE id = ?", (doc_id,)
        ).fetchone()
        if r is None:
            return {"id": doc_id, "title": "(deleted)", "doc_type": None, "tags": "", "date_added": None}
        return {
            "id": r["id"],
            "title": r["title"],
            "doc_type": r["doc_type"],
            "tags": r["tags"] or "",
            "date_added": r["date_added"],
        }

    similarity = row["similarity"]
    label = "likely_duplicate" if similarity >= dup_threshold else "similar"
    return {
        "id": row["id"],
        "source_doc": _doc_info(row["source_doc_id"]),
        "similar_doc": _doc_info(row["similar_doc_id"]),
        "similarity": similarity,
        "label": label,
        "dismissed": bool(row["dismissed"]),
        "detected_at": row["detected_at"],
    }


@mcp.custom_route("/similarities", methods=["GET"])
async def _route_similarities_list(request: Request) -> JSONResponse:
    """List similarity pairs. Query params: min_similarity, dismissed."""
    params = dict(request.query_params)
    show_dismissed_str = params.get("dismissed", "false").lower()
    show_dismissed = show_dismissed_str == "true"

    def _sync():
        with _conn(load_vec=False) as conn:
            sim, dup = _get_sim_thresholds(conn)
            min_sim = float(params.get("min_similarity", sim))
            if show_dismissed:
                rows = conn.execute(
                    "SELECT * FROM doc_similarities WHERE similarity >= ? ORDER BY similarity DESC",
                    (min_sim,)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM doc_similarities WHERE similarity >= ? AND dismissed = 0 "
                    "ORDER BY similarity DESC",
                    (min_sim,)
                ).fetchall()
            return [_sim_pair_to_dict(r, conn, dup_threshold=dup) for r in rows]

    result = await asyncio.to_thread(_sync)
    return JSONResponse(result)


@mcp.custom_route("/similarities/summary", methods=["GET"])
async def _route_similarities_summary(_request: Request) -> JSONResponse:
    """Return counts: likely_duplicates, similar, total_pairs, dismissed_total."""
    def _sync():
        with _conn(load_vec=False) as conn:
            try:
                sim, dup = _get_sim_thresholds(conn)
                likely = conn.execute(
                    "SELECT COUNT(*) as n FROM doc_similarities WHERE similarity >= ? AND dismissed = 0",
                    (dup,)
                ).fetchone()["n"]
                similar = conn.execute(
                    "SELECT COUNT(*) as n FROM doc_similarities WHERE similarity >= ? AND similarity < ? AND dismissed = 0",
                    (sim, dup)
                ).fetchone()["n"]
                dismissed = conn.execute(
                    "SELECT COUNT(*) as n FROM doc_similarities WHERE dismissed = 1"
                ).fetchone()["n"]
            except sqlite3.OperationalError:
                return {"likely_duplicates": 0, "similar": 0, "total_pairs": 0, "dismissed_total": 0,
                        "scanning": False, "scan_current": 0, "scan_total": 0}
            return {
                "likely_duplicates": likely,
                "similar": similar,
                "total_pairs": likely + similar,
                "dismissed_total": dismissed,
                "sim_similar": sim,
                "sim_likely_duplicate": dup,
                "scanning": _SIM_SCAN_RUNNING,
                "scan_current": _SIM_SCAN_PROGRESS["current"],  # dict reads are individually GIL-safe; not under lock
                "scan_total": _SIM_SCAN_PROGRESS["total"],
            }

    return JSONResponse(await asyncio.to_thread(_sync))


@mcp.custom_route("/detect-similarities", methods=["POST"])
async def _route_detect_similarities(request: Request) -> JSONResponse:
    """Trigger full corpus KNN rescan as a background task. Returns 202."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    global _SIM_SCAN_RUNNING
    with _sim_scan_lock:
        if _SIM_SCAN_RUNNING:
            return JSONResponse({"error": "Scan already running"}, status_code=409)
        _SIM_SCAN_RUNNING = True

    # Check for not-yet-embedded docs (warning only — scan proceeds regardless)
    def _check_pending():
        with _conn(load_vec=False) as conn:
            try:
                n = conn.execute(
                    "SELECT COUNT(*) as n FROM documents WHERE embed_status != 'done'"
                ).fetchone()["n"]
                return n
            except sqlite3.OperationalError:
                return 0

    pending_count = await asyncio.to_thread(_check_pending)
    warning = (
        f"{pending_count} document(s) do not have embeddings yet — "
        "similarity results may be incomplete until embedding is done."
        if pending_count > 0 else None
    )

    # Read threshold and prune pairs stored below the current threshold (leftover from a lower threshold).
    def _prune_and_get_threshold():
        with _conn(load_vec=False) as conn:
            sim, _ = _get_sim_thresholds(conn)
            conn.execute("DELETE FROM doc_similarities WHERE similarity < ?", (sim,))
            conn.commit()
        return sim

    sim_threshold = await asyncio.to_thread(_prune_and_get_threshold)

    with _sim_scan_lock:
        _SIM_SCAN_PROGRESS["current"] = 0
        _SIM_SCAN_PROGRESS["total"] = 0

    def _sim_progress(current: int, total: int) -> None:
        with _sim_scan_lock:
            _SIM_SCAN_PROGRESS["current"] = current
            _SIM_SCAN_PROGRESS["total"] = total

    def _done():
        global _SIM_SCAN_RUNNING
        with _sim_scan_lock:
            _SIM_SCAN_RUNNING = False
            _SIM_SCAN_PROGRESS["current"] = 0
            _SIM_SCAN_PROGRESS["total"] = 0

    from similarity import run_full_similarity_scan
    threading.Thread(
        target=run_full_similarity_scan,
        args=(_conn, _logger, _done, sim_threshold, _sim_progress),
        daemon=True
    ).start()

    resp: dict = {"status": "started", "message": "Full similarity scan started in background"}
    if warning:
        resp["warning"] = warning
    return JSONResponse(resp, status_code=202)


@mcp.custom_route("/similarities/{sim_id}/dismiss", methods=["POST"])
async def _route_similarity_dismiss(request: Request) -> JSONResponse:
    """Dismiss a similarity pair."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    try:
        sim_id = int(request.path_params["sim_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid id"}, status_code=400)

    def _sync():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT * FROM doc_similarities WHERE id = ?", (sim_id,)
            ).fetchone()
            if row is None:
                return None
            conn.execute(
                "UPDATE doc_similarities SET dismissed = 1, dismissed_at = datetime('now','utc') WHERE id = ?",
                (sim_id,)
            )
            conn.commit()
            return conn.execute(
                "SELECT * FROM doc_similarities WHERE id = ?", (sim_id,)
            ).fetchone()

    row = await asyncio.to_thread(_sync)
    if row is None:
        return JSONResponse({"error": "Not found"}, status_code=404)

    def _build_response():
        with _conn(load_vec=False) as conn:
            _, dup = _get_sim_thresholds(conn)
            return _sim_pair_to_dict(row, conn, dup_threshold=dup)

    return JSONResponse(await asyncio.to_thread(_build_response))


@mcp.custom_route("/similarities/dismiss-all", methods=["POST"])
async def _route_similarity_dismiss_all(request: Request) -> JSONResponse:
    """Dismiss all non-dismissed similarity pairs."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    def _sync():
        with _conn(load_vec=False) as conn:
            cur = conn.execute(
                "UPDATE doc_similarities SET dismissed = 1, dismissed_at = datetime('now','utc') "
                "WHERE dismissed = 0"
            )
            conn.commit()
            return cur.rowcount

    count = await asyncio.to_thread(_sync)
    return JSONResponse({"ok": True, "dismissed": count})


@mcp.custom_route("/similarities/{sim_id}/delete-one", methods=["DELETE"])
async def _route_similarity_delete_one(request: Request) -> JSONResponse:
    """Delete one document from a similarity pair. keep=source|similar."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    try:
        sim_id = int(request.path_params["sim_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid id"}, status_code=400)
    keep = request.query_params.get("keep")
    if keep not in ("source", "similar"):
        return JSONResponse({"error": "keep must be source or similar"}, status_code=400)

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Request body must be JSON"}, status_code=400)

    if not body.get("confirm"):
        return JSONResponse({"error": "confirm: true required"}, status_code=400)

    def _sync():
        # Use load_vec=True so we can delete from doc_embeddings atomically with the document.
        # vec0 virtual table ignores FK cascade — explicit delete required before documents delete.
        with _conn(load_vec=True) as conn:
            pair = conn.execute(
                "SELECT * FROM doc_similarities WHERE id = ?", (sim_id,)
            ).fetchone()
            if pair is None:
                return "not_found", None, None
            delete_doc_id = pair["similar_doc_id"] if keep == "source" else pair["source_doc_id"]
            doc = conn.execute(
                "SELECT filepath FROM documents WHERE id = ?", (delete_doc_id,)
            ).fetchone()
            filepath = doc["filepath"] if doc else None
            # Delete embedding first (vec0 ignores FK cascade from documents delete)
            conn.execute("DELETE FROM doc_embeddings WHERE doc_id = ?", (delete_doc_id,))
            # Delete the document (FK cascade removes doc_similarities + folder_suggestions rows)
            conn.execute("DELETE FROM documents WHERE id = ?", (delete_doc_id,))
            conn.commit()
        # File deletion happens outside the _conn block to avoid nested connection calls.
        # Validate path is under a configured scan root before deleting.
        file_deleted = False
        if filepath:
            # Resolve relative paths against the repo root (parent of knowledge-mcp-server/)
            if not os.path.isabs(filepath):
                abs_filepath = os.path.normpath(os.path.join(REPO_ROOT, filepath))
            else:
                abs_filepath = filepath
            raw_roots = [p["path"] for p in _load_scan_paths()]
            abs_roots = [
                r if os.path.isabs(r) else os.path.normpath(os.path.join(REPO_ROOT, r))
                for r in raw_roots
            ]
            norm_filepath = os.path.normcase(os.path.realpath(abs_filepath))
            if any(norm_filepath.startswith(os.path.normcase(os.path.realpath(r)) + os.sep) or
                   norm_filepath == os.path.normcase(os.path.realpath(r))
                   for r in abs_roots):
                try:
                    os.remove(abs_filepath)
                    file_deleted = True
                    _logger.info("delete-one: removed file %s", abs_filepath)
                except OSError as exc:
                    _logger.warning("delete-one: could not remove file %s: %s", abs_filepath, exc)
            else:
                _logger.warning(
                    "delete-one: filepath %s is outside scan roots %s — not deleted",
                    abs_filepath, abs_roots
                )
        return "ok", delete_doc_id, file_deleted

    try:
        result, delete_doc_id, file_deleted = await asyncio.to_thread(_sync)
    except sqlite3.OperationalError as exc:
        if "locked" in str(exc).lower():
            return JSONResponse({"error": "Database is busy — try again in a moment"}, status_code=503)
        _logger.exception("delete-one: db error: %s", exc)
        return JSONResponse({"error": "Database error"}, status_code=500)
    except Exception as exc:
        _logger.exception("delete-one: unexpected error: %s", exc)
        return JSONResponse({"error": "Internal error"}, status_code=500)
    if result == "not_found":
        return JSONResponse({"error": "Not found"}, status_code=404)
    return JSONResponse({"ok": True, "deleted_doc_id": delete_doc_id, "file_deleted": file_deleted})


# ---------------------------------------------------------------------------
# Folder/organization routes (Part 2)
# ---------------------------------------------------------------------------

@mcp.custom_route("/folders", methods=["GET"])
async def _route_folders_list(_request: Request) -> JSONResponse:
    """List folder slugs with assigned document counts."""
    def _sync():
        with _conn(load_vec=False) as conn:
            try:
                rows = conn.execute(
                    "SELECT folder, COUNT(*) as count FROM documents "
                    "WHERE folder IS NOT NULL GROUP BY folder ORDER BY count DESC"
                ).fetchall()
                total = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            except sqlite3.OperationalError:
                return {"total": 0, "folders": []}
            label_map = {
                'patterns': 'Patterns',
                'instructions': 'Instructions',
                'teachable-moments': 'Teachable Moments',
                'guides': 'Guides',
                'knowledge': 'Knowledge',
            }
            return {
                "total": total,
                "folders": [
                    {"slug": r["folder"], "label": label_map.get(r["folder"], r["folder"]), "count": r["count"]}
                    for r in rows
                ],
            }

    return JSONResponse(await asyncio.to_thread(_sync))


@mcp.custom_route("/folders/suggestions", methods=["GET"])
async def _route_folders_suggestions(request: Request) -> JSONResponse:
    """List unresolved (not applied) folder suggestions."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    min_conf = float(request.query_params.get("min_confidence", 0.0))

    def _sync():
        with _conn(load_vec=False) as conn:
            try:
                rows = conn.execute(
                    "SELECT fs.*, d.title, d.filename, d.doc_type FROM folder_suggestions fs "
                    "JOIN documents d ON d.id = fs.doc_id "
                    "WHERE fs.applied = 0 AND fs.confidence >= ? "
                    "ORDER BY fs.confidence DESC",
                    (min_conf,)
                ).fetchall()
            except sqlite3.OperationalError:
                return []
            return [
                {
                    "id": r["id"],
                    "doc": {
                        "id": r["doc_id"],
                        "title": r["title"],
                        "filename": r["filename"],
                        "doc_type": r["doc_type"],
                    },
                    "suggested_folder": r["suggested_folder"],
                    "doc_type_suggestion": r["doc_type_suggestion"] if "doc_type_suggestion" in r.keys() else None,
                    "confidence": r["confidence"],
                    "needs_review": r["confidence"] < CLASSIFY_NEEDS_REVIEW_THRESHOLD,
                    "reason": r["reason"],
                    "created_at": r["created_at"],
                }
                for r in rows
            ]

    return JSONResponse(await asyncio.to_thread(_sync))


@mcp.custom_route("/folders/suggestions/{suggestion_id}", methods=["DELETE"])
async def _route_folders_suggestion_dismiss(request: Request) -> JSONResponse:
    """Dismiss a folder suggestion without applying it."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    try:
        suggestion_id = int(request.path_params["suggestion_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid id"}, status_code=400)

    def _sync():
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT id FROM folder_suggestions WHERE id = ?", (suggestion_id,)
            ).fetchone()
            if row is None:
                return False
            conn.execute("DELETE FROM folder_suggestions WHERE id = ?", (suggestion_id,))
            conn.commit()
            return True

    found = await asyncio.to_thread(_sync)
    if not found:
        return JSONResponse({"error": "Not found"}, status_code=404)
    return JSONResponse({"ok": True})


@mcp.custom_route("/organize/classify", methods=["POST"])
async def _route_organize_classify(request: Request) -> JSONResponse:
    """Run full classification scan for all docs where folder IS NULL. Background task."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    global _CLASSIFY_RUNNING
    with _classify_lock:
        if _CLASSIFY_RUNNING:
            return JSONResponse({"error": "Classification already running"}, status_code=409)
        _CLASSIFY_RUNNING = True

    def _count_unclassified():
        with _conn(load_vec=False) as conn:
            try:
                return conn.execute(
                    "SELECT COUNT(*) as n FROM documents WHERE folder IS NULL"
                ).fetchone()["n"]
            except sqlite3.OperationalError:
                return 0

    queued = await asyncio.to_thread(_count_unclassified)

    def _run_classify():
        global _CLASSIFY_RUNNING
        try:
            from folders import classify_document
            with _conn(load_vec=False) as conn:
                docs = conn.execute(
                    "SELECT id, title, filename, doc_type, tags, content FROM documents WHERE folder IS NULL"
                ).fetchall()

            for doc in docs:
                doc_dict = dict(doc)
                result = classify_document(doc_dict, _sync_ollama_generate, _logger)
                if result is None:
                    continue
                folder, doc_type_sug, confidence, reason = result
                with _conn(load_vec=False) as conn:
                    # Replace pattern: DELETE all prior rows (applied or not) then INSERT
                    conn.execute("DELETE FROM folder_suggestions WHERE doc_id = ?", (doc["id"],))
                    conn.execute(
                        "INSERT INTO folder_suggestions "
                        "(doc_id, suggested_folder, doc_type_suggestion, confidence, reason) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (doc["id"], folder, doc_type_sug, confidence, reason)
                    )
                    conn.commit()
            _logger.info("Classification scan complete: %d documents processed", len(docs))
        except Exception as exc:
            _logger.error("Classification scan failed: %s", exc)
        finally:
            with _classify_lock:
                _CLASSIFY_RUNNING = False

    threading.Thread(target=_run_classify, daemon=True).start()
    return JSONResponse({"status": "started", "queued": queued}, status_code=202)


@mcp.custom_route("/organize/apply/{suggestion_id}", methods=["POST"])
async def _route_organize_apply_one(request: Request) -> JSONResponse:
    """Apply one folder suggestion."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    try:
        suggestion_id = int(request.path_params["suggestion_id"])
    except (KeyError, ValueError):
        return JSONResponse({"error": "Invalid id"}, status_code=400)

    def _sync():
        with _conn(load_vec=False) as conn:
            sug = conn.execute(
                "SELECT * FROM folder_suggestions WHERE id = ?", (suggestion_id,)
            ).fetchone()
            if sug is None:
                return "not_found"
            if sug["applied"]:
                return "already_applied"
            conn.execute(
                "UPDATE documents SET folder = ?, folder_confidence = ? WHERE id = ?",
                (sug["suggested_folder"], sug["confidence"], sug["doc_id"])
            )
            conn.execute(
                "UPDATE folder_suggestions SET applied = 1, applied_at = datetime('now','utc') WHERE id = ?",
                (suggestion_id,)
            )
            conn.commit()
            doc_type_sug = sug["doc_type_suggestion"] if "doc_type_suggestion" in sug.keys() else None
            if doc_type_sug:
                _update_doc_and_recheck(sug["doc_id"], doc_type=doc_type_sug)
            doc = conn.execute(
                "SELECT id, title, filename, doc_type, folder, folder_confidence FROM documents WHERE id = ?",
                (sug["doc_id"],)
            ).fetchone()
            return dict(doc)

    result = await asyncio.to_thread(_sync)
    if result == "not_found":
        return JSONResponse({"error": "Not found"}, status_code=404)
    if result == "already_applied":
        return JSONResponse({"error": "Already applied"}, status_code=409)
    return JSONResponse(result)


@mcp.custom_route("/organize/apply-batch", methods=["POST"])
async def _route_organize_apply_batch(request: Request) -> JSONResponse:
    """Apply all unapplied suggestions at or above min_confidence threshold."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    min_conf = float(request.query_params.get("min_confidence", 0.80))

    def _sync():
        with _conn(load_vec=False) as conn:
            try:
                sugs = conn.execute(
                    "SELECT * FROM folder_suggestions WHERE applied = 0 AND confidence >= ?",
                    (min_conf,)
                ).fetchall()
                applied = 0
                for sug in sugs:
                    doc_type_sug = sug["doc_type_suggestion"]
                    if doc_type_sug:
                        conn.execute(
                            "UPDATE documents SET folder = ?, folder_confidence = ?, doc_type = ? WHERE id = ?",
                            (sug["suggested_folder"], sug["confidence"], doc_type_sug, sug["doc_id"])
                        )
                    else:
                        conn.execute(
                            "UPDATE documents SET folder = ?, folder_confidence = ? WHERE id = ?",
                            (sug["suggested_folder"], sug["confidence"], sug["doc_id"])
                        )
                    conn.execute(
                        "UPDATE folder_suggestions SET applied = 1, applied_at = datetime('now','utc') WHERE id = ?",
                        (sug["id"],)
                    )
                    applied += 1
                conn.commit()
                return {"applied": applied, "skipped": 0}
            except Exception as exc:
                conn.rollback()
                raise exc

    try:
        result = await asyncio.to_thread(_sync)
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)
    return JSONResponse(result)


# ---------------------------------------------------------------------------
# Physical folder organization — organize root config + move-to-folders
# ---------------------------------------------------------------------------

@mcp.custom_route("/organize/root", methods=["GET"])
async def _route_organize_root_get(_request: Request) -> JSONResponse:
    with _conn(load_vec=False) as conn:
        row = conn.execute("SELECT value FROM meta WHERE key = 'organize_root'").fetchone()
    return JSONResponse({"root": row["value"] if row else ""})


@mcp.custom_route("/organize/browse", methods=["GET"])
async def _route_organize_browse(request: Request) -> JSONResponse:
    rel = request.query_params.get("path", "").strip().replace("\\", "/").strip("/")
    base = Path(REPO_ROOT).resolve()
    target = (base / rel).resolve() if rel else base
    try:
        target.relative_to(base)
    except ValueError:
        return JSONResponse({"error": "Path outside repository root"}, status_code=400)
    if not target.is_dir():
        return JSONResponse({"error": "Not a directory"}, status_code=400)

    current_rel = str(target.relative_to(base)).replace("\\", "/") if target != base else ""
    if target != base:
        parent_path = target.parent
        parent_rel = str(parent_path.relative_to(base)).replace("\\", "/") if parent_path != base else ""
    else:
        parent_rel = None

    dirs = []
    try:
        for entry in sorted(target.iterdir(), key=lambda e: e.name.lower()):
            if entry.is_dir(follow_symlinks=False) and not entry.name.startswith("."):
                dirs.append({
                    "name": entry.name,
                    "path": str(entry.relative_to(base)).replace("\\", "/"),
                })
    except PermissionError as exc:
        _logger.debug("dir listing permission denied: %s", exc)

    return JSONResponse({"current": current_rel, "parent": parent_rel, "dirs": dirs})


@mcp.custom_route("/organize/root", methods=["POST"])
async def _route_organize_root_post(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    root = (body.get("root") or "").strip().strip("/\\")
    if root and ".." in Path(root).parts:
        return JSONResponse({"error": "Path must not contain '..' components"}, status_code=400)
    with _conn(load_vec=False) as conn:
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('organize_root', ?)", (root,))
    return JSONResponse({"ok": True})


@mcp.custom_route("/organize/move-to-folders", methods=["POST"])
async def _route_organize_move(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    with _conn(load_vec=False) as conn:
        row = conn.execute("SELECT value FROM meta WHERE key = 'organize_root'").fetchone()
    if not row or not row["value"].strip():
        return JSONResponse({"error": "organize_root not configured"}, status_code=400)

    root = row["value"].strip()
    root_path = (Path(REPO_ROOT) / root).resolve() if not Path(root).is_absolute() else Path(root).resolve()

    # Hard validation: root must be under a configured scan path so that moved
    # files remain visible to build_index and are not deleted on next re-index.
    scan_paths = _load_scan_paths()
    scan_roots = [(Path(REPO_ROOT) / p["path"]).resolve() for p in scan_paths]
    if not any(root_path == sp or root_path.is_relative_to(sp) for sp in scan_roots):
        return JSONResponse({
            "error": (
                f"organize_root '{root}' is not under any scan path. "
                "Files moved here would be deleted from the index on the next re-index. "
                "Add it to Scan Paths in Settings first."
            )
        }, status_code=400)

    with _conn(load_vec=False) as conn:
        docs = conn.execute(
            "SELECT id, filepath, folder FROM documents WHERE folder IS NOT NULL AND folder != ''"
        ).fetchall()

    moved, skipped, errors = 0, 0, []

    for doc in docs:
        slug = doc["folder"]
        if "/" in slug or "\\" in slug or ".." in slug:
            errors.append({"file": doc["filepath"], "error": f"Unsafe slug: {slug!r}"})
            continue

        src = (Path(REPO_ROOT) / doc["filepath"]).resolve()
        dest_dir = root_path / slug
        dest = dest_dir / src.name

        if not src.exists():
            skipped += 1
            continue
        if src.resolve() == dest.resolve():
            skipped += 1
            continue

        if dest.exists():
            stem, suffix = src.stem, src.suffix
            for i in range(1, 100):
                candidate = dest_dir / f"{stem}_{i}{suffix}"
                if not candidate.exists():
                    dest = candidate
                    break
            else:
                errors.append({"file": src.name, "error": "Too many name collisions"})
                continue

        try:
            new_rel = str(dest.relative_to(Path(REPO_ROOT))).replace("\\", "/")
        except ValueError:
            errors.append({"file": src.name, "error": "Destination is outside REPO_ROOT"})
            continue

        # Update DB before moving the file so watchdog sees the old path as gone
        # from the index and does not phantom-delete it on the next scan.
        try:
            with _conn(load_vec=False) as conn:
                conn.execute(
                    "UPDATE documents SET filepath = ? WHERE id = ?",
                    (new_rel, doc["id"])
                )
        except Exception as e:
            errors.append({"file": src.name, "error": f"DB update failed: {e}"})
            continue

        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            moved += 1
        except Exception as e:
            revert_failed = False
            try:
                with _conn(load_vec=False) as conn:
                    conn.execute(
                        "UPDATE documents SET filepath = ? WHERE id = ?",
                        (doc["filepath"], doc["id"])
                    )
            except Exception:
                revert_failed = True
            if revert_failed:
                errors.append({"file": src.name, "error": f"Move failed and DB revert also failed — DB may be inconsistent. Move error: {e}"})
            else:
                errors.append({"file": src.name, "error": str(e)})

    return JSONResponse({"moved": moved, "skipped": skipped, "errors": errors})


# ---------------------------------------------------------------------------
# Staging — propose-article workflow (staging folder config + review/confirm)
# ---------------------------------------------------------------------------

_staging_confirm_lock = threading.Lock()  # serializes /staging/confirm's exists-check + move


def _get_staging_folder() -> str:
    with _conn(load_vec=False) as conn:
        row = conn.execute("SELECT value FROM meta WHERE key = 'staging_folder'").fetchone()
    return row["value"].strip() if row else ""


def _scan_path_covers(target: Path) -> bool:
    """True if `target` is walked by build_index() under the current scan_paths
    config — i.e. it either IS a scan-path root, or is a descendant of one whose
    `recursive` flag is True (indexer.py:704 uses .rglob only when recursive,
    else .glob — a descendant of a non-recursive entry is NOT covered), AND no
    path component relative to that scan-path root is in the live `excluded_dirs`
    config (indexer.py's `_iter_included_paths` skips any such component the same
    way — server.py:719 equivalent). A directory named e.g. `archive` inside a
    recursive scan path is walked by .rglob but its contents are still filtered
    out of the actual index, so it must NOT count as covered here either.

    This is the actual condition that determines whether a file becomes a
    searchable `documents` row — NOT whether it sits under a watchdog-watched
    root (docs/, .github/). Those are two different mechanisms: the watchdog
    just triggers a rebuild on any .md change under its roots; scan_paths (and
    excluded_dirs within it) is what that rebuild actually indexes. Both
    /staging/folder (must NOT be covered) and /staging/confirm (destination
    MUST be covered) share this single check rather than duplicating the walk
    logic. Filename-level exclusions (skip_filenames, TEMPLATE_ prefix) are NOT
    checked here — this function only ever receives a directory, never a
    filename — see the separate check at the /staging/confirm call site.

    Accepted tradeoff: /staging/confirm used to ALSO require the destination be
    under a watched root (docs/, .github/), on top of this check — that hardcoded
    concept was removed (this function is now the sole gate). Nothing stops an
    admin from configuring a scan_paths entry outside docs/.github (POST
    /scan-paths has no such restriction), in which case a confirmed article there
    is indexed once via the explicit post-confirm reindex call, but the watchdog
    will never fire on future hand-edits to that file — it goes silently stale
    until the next full rebuild. Same exposure class as /organize/move-to-folders
    (server.py:8156-8167), which has always relied on scan-path coverage alone.
    """
    base = Path(REPO_ROOT).resolve()
    excluded_dirs = {d.lower() for d in _load_index_config()["excluded_dirs"]}
    for sp in _load_scan_paths():
        sp_root = (base / sp["path"]).resolve()
        if target == sp_root:
            return True
        if sp.get("recursive", True) and target.is_relative_to(sp_root):
            if any(part.lower() in excluded_dirs for part in target.relative_to(sp_root).parts):
                continue
            return True
    return False


@mcp.custom_route("/staging/folder", methods=["GET"])
async def _route_staging_folder_get(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    return JSONResponse({"folder": _get_staging_folder()})


@mcp.custom_route("/staging/folder", methods=["POST"])
async def _route_staging_folder_post(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    folder = (body.get("folder") or "").strip().strip("/\\")
    if folder and ".." in Path(folder).parts:
        return JSONResponse({"error": "Path must not contain '..' components"}, status_code=400)
    # staging_folder must NOT be covered by any scan path — the opposite invariant
    # of organize_root, which must be covered by one. A folder merely sitting under
    # docs/ or .github/ but outside every scan path (e.g. docs/staging, when
    # scan_paths only lists docs/articles etc.) is fine: build_index() never walks
    # it, so nothing there ever becomes a searchable document. Don't let a future
    # refactor swap this for a watched-root check — that would reject valid paths
    # (see the scan-path-vs-watchdog distinction in _scan_path_covers's docstring).
    if folder:
        # Repo-containment check — `Path(REPO_ROOT) / folder` silently discards
        # REPO_ROOT if `folder` is itself an absolute path (e.g. "C:/Windows" or
        # "C:\Temp\evil" — a Windows drive-letter path has no leading slash for
        # .strip("/\\") to catch). Without this, an admin typo/paste turns the
        # no-auth propose_article tool into an arbitrary-file-write primitive
        # anywhere on disk, since _scan_path_covers() correctly (but insufficiently
        # on its own) reports an out-of-repo path as "not covered" — exactly the
        # condition this validation otherwise treats as fine.
        target = (Path(REPO_ROOT) / folder).resolve()
        if not target.is_relative_to(Path(REPO_ROOT).resolve()):
            return JSONResponse({
                "error": f"'{folder}' resolves outside the repository — staging_folder must be inside the repo."
            }, status_code=400)
        if _scan_path_covers(target):
            return JSONResponse({
                "error": (
                    f"'{folder}' is covered by a configured scan path — proposed files here "
                    "would be indexed and searchable immediately, defeating the staging review "
                    "gate. Choose a folder that isn't covered by any scan path (Settings → "
                    "Knowledge Scan Paths)."
                )
            }, status_code=400)
    with _conn(load_vec=False) as conn:
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('staging_folder', ?)", (folder,))
    return JSONResponse({"ok": True})


@mcp.custom_route("/staging/files", methods=["GET"])
async def _route_staging_files(request: Request) -> JSONResponse:
    """List .md files sitting in the configured staging folder (admin-gated)."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    folder = _get_staging_folder()
    if not folder:
        return JSONResponse({"error": "staging_folder not configured"}, status_code=400)
    staging_dir = (Path(REPO_ROOT) / folder).resolve()

    def _list():
        if not staging_dir.is_dir():
            return []
        out = []
        for p in sorted(staging_dir.glob("*.md")):
            out.append({"filename": p.name, "size": p.stat().st_size, "mtime": p.stat().st_mtime})
        return out

    return JSONResponse({"folder": folder, "files": await asyncio.to_thread(_list)})


@mcp.custom_route("/staging/content", methods=["GET"])
async def _route_staging_content_get(request: Request) -> JSONResponse:
    """?filename=X — raw content + a read-only quality preview (admin-gated)."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    filename = Path(request.query_params.get("filename", "")).name
    if not filename:
        return JSONResponse({"error": "filename query param required"}, status_code=400)
    folder = _get_staging_folder()
    if not folder:
        return JSONResponse({"error": "staging_folder not configured"}, status_code=400)
    staging_dir = (Path(REPO_ROOT) / folder).resolve()

    def _read():
        path = staging_dir / filename
        return path.read_text(encoding="utf-8") if path.is_file() else None

    content = await asyncio.to_thread(_read)
    if content is None:
        return JSONResponse({"error": f"'{filename}' not found in staging folder"}, status_code=404)

    # Reuse the exact same pure grading functions _check_and_save_quality (server.py)
    # calls — no DB writes, no doc_id required, since this file isn't indexed yet.
    # index_md_content must be passed through (via the shared _read_index_md_content
    # helper) or the ERROR-severity not_in_index check silently never fires
    # (format_checker.py:268 gates it on index_md_content being non-empty) — a staged
    # article that genuinely isn't in INDEX.md would otherwise score falsely high.
    from indexer import _read_doc_type_from_content, _read_tags_from_content
    from format_checker import check_article, compute_score, score_to_grade
    doc_type = _read_doc_type_from_content(content) or "knowledge"
    tags = _read_tags_from_content(content)
    issues = check_article(content=content, doc_type=doc_type, tags=tags,
                            filepath=f"{folder}/{filename}", repo_root=str(REPO_ROOT),
                            index_md_content=_read_index_md_content())
    score = compute_score(issues)
    return JSONResponse({
        "filename": filename, "content": content, "doc_type": doc_type, "tags": tags,
        "quality": {
            "score": score, "grade": score_to_grade(score),
            "errors": sum(1 for i in issues if i.severity == "error"),
            "warnings": sum(1 for i in issues if i.severity == "warning"),
            "infos": sum(1 for i in issues if i.severity == "info"),
        },
        "issues": [
            {"severity": i.severity, "issue_code": i.issue_code, "line_no": i.line_no,
             "description": i.description}
            for i in issues
        ],
    })


@mcp.custom_route("/staging/content", methods=["POST"])
async def _route_staging_content_post(request: Request) -> JSONResponse:
    """?filename=X — overwrite the staged file with admin-edited content (admin-gated)."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    filename = Path(request.query_params.get("filename", "")).name
    if not filename:
        return JSONResponse({"error": "filename query param required"}, status_code=400)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    new_content = body.get("content")
    if not isinstance(new_content, str):
        return JSONResponse({"error": "'content' must be a string"}, status_code=400)
    folder = _get_staging_folder()
    if not folder:
        return JSONResponse({"error": "staging_folder not configured"}, status_code=400)
    staging_dir = (Path(REPO_ROOT) / folder).resolve()

    def _write():
        path = staging_dir / filename
        if not path.is_file():
            raise FileNotFoundError(filename)
        path.write_text(new_content, encoding="utf-8")

    try:
        await asyncio.to_thread(_write)
    except FileNotFoundError:
        return JSONResponse({"error": f"'{filename}' not found in staging folder"}, status_code=404)
    return JSONResponse({"ok": True})


@mcp.custom_route("/staging/destinations", methods=["GET"])
async def _route_staging_destinations(request: Request) -> JSONResponse:
    """List only folders that /staging/confirm would actually accept as a destination.

    Filtered live by _scan_path_covers — the single source of truth for "where the
    watchdog/indexer setup actually looks" — rather than showing every real
    subdirectory and letting the user hit an error after picking one. This is NOT
    the same as trusting a hardcoded list like folders.VALID_FOLDERS: the filter is
    a live read of the current scan_paths config, so it can't go stale the way a
    fixed name list would.

    Top level lists the scan-path roots themselves. Descending into one only lists
    further subdirectories if that scan-path entry is recursive — a non-recursive
    entry (e.g. .github, docs/domains) has no valid descendants at all, since
    build_index() only globs its own top level for those (indexer.py:704).
    """
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    rel = request.query_params.get("path", "").strip().replace("\\", "/").strip("/")
    base = Path(REPO_ROOT).resolve()
    scan_paths = _load_scan_paths()

    if not rel:
        dirs = []
        for sp in scan_paths:
            sp_root = (base / sp["path"]).resolve()
            if sp_root.is_dir():
                dirs.append({"name": sp["path"], "path": sp["path"]})
        return JSONResponse({"current": "", "parent": None, "dirs": dirs})

    target = (base / rel).resolve()
    if not _scan_path_covers(target):
        return JSONResponse({"error": "Path is not covered by any scan path"}, status_code=400)
    if not target.is_dir():
        return JSONResponse({"error": "Not a directory"}, status_code=400)

    current_rel = str(target.relative_to(base)).replace("\\", "/")
    is_scan_root = any((base / sp["path"]).resolve() == target for sp in scan_paths)
    parent_rel = None if is_scan_root else str(target.parent.relative_to(base)).replace("\\", "/")

    # Only list subdirectories if `target` sits under a RECURSIVE scan-path entry —
    # a non-recursive entry's own root is a valid destination, but it has no valid
    # descendants to browse into (they'd fail the same _scan_path_covers check).
    recursive_ok = any(
        sp.get("recursive", True) and (target == (base / sp["path"]).resolve()
                                        or target.is_relative_to((base / sp["path"]).resolve()))
        for sp in scan_paths
    )

    dirs = []
    if recursive_ok:
        try:
            for entry in sorted(target.iterdir(), key=lambda e: e.name.lower()):
                if entry.is_dir(follow_symlinks=False) and not entry.name.startswith("."):
                    dirs.append({
                        "name": entry.name,
                        "path": str(entry.relative_to(base)).replace("\\", "/"),
                    })
        except PermissionError as exc:
            _logger.debug("staging destination listing permission denied: %s", exc)

    return JSONResponse({"current": current_rel, "parent": parent_rel, "dirs": dirs})


def _reindex_now_sync() -> bool:
    """Run build_index() synchronously if the index lock is free.

    Returns True if it ran, False if deferred because a rebuild was already in
    progress (another admin action or the watchdog) — non-blocking acquire,
    consistent with every other reindex trigger in this file (_trigger_reindex,
    /scan-paths, /index-config). In the False case the in-flight rebuild or the
    watchdog's own detection of the moved file will index it shortly after —
    the confirm request does not block on a full corpus rebuild.
    """
    global _last_build_time, _reindex_count, _error_count
    if not _index_lock.acquire(blocking=False):
        _logger.info("Post-confirm reindex deferred — index lock busy")
        return False
    try:
        from indexer import build_index
        build_index(REPO_ROOT, DB_PATH, progress_cb=_set_progress, **_build_index_kwargs())
        _last_build_time = datetime.datetime.now()
        _reindex_count += 1
        return True
    except Exception as exc:
        _error_count += 1
        _logger.error(f"Post-confirm reindex failed: {exc}")
        return False
    finally:
        _set_progress("", 0, 0, "")
        _index_lock.release()
        import embedder as _emb
        _emb.unload_model()


@mcp.custom_route("/staging/confirm", methods=["POST"])
async def _route_staging_confirm(request: Request) -> JSONResponse:
    """Move a staged file into a chosen scan-path-covered destination and reindex immediately."""
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    filename = Path(str(body.get("filename", ""))).name
    dest_rel = str(body.get("destination", "")).strip().replace("\\", "/").strip("/")
    if not filename or not dest_rel:
        return JSONResponse({"error": "filename and destination are required"}, status_code=400)
    if ".." in Path(dest_rel).parts:
        return JSONResponse({"error": "destination must not contain '..' components"}, status_code=400)

    folder = _get_staging_folder()
    if not folder:
        return JSONResponse({"error": "staging_folder not configured"}, status_code=400)
    src = (Path(REPO_ROOT) / folder / filename).resolve()
    if not src.is_file():
        return JSONResponse({"error": f"'{filename}' not found in staging folder"}, status_code=404)

    base = Path(REPO_ROOT).resolve()
    dest_dir = (base / dest_rel).resolve()

    # Scan-path coverage check (shared with /staging/folder's inverse check via
    # _scan_path_covers) — the single source of truth for "where the setup
    # actually looks." Without this, confirming into e.g. .github/workflows/
    # (a real directory, but under the non-recursive .github scan-path entry)
    # would report success while the file is never actually indexed — the
    # same class of bug _route_organize_move's scan-path guard already prevents
    # one level up (server.py:8156-8167), extended to respect `recursive` and
    # excluded_dirs.
    if not _scan_path_covers(dest_dir):
        return JSONResponse({
            "error": (
                f"'{dest_rel}' is not covered by any configured scan path (or is inside a "
                "non-recursive scan path's subtree, or an excluded directory) — the file "
                "would be watched but never actually indexed. Choose a different "
                "destination, or add it to Scan Paths in Settings first."
            )
        }, status_code=400)

    # Filename-level exclusions — _scan_path_covers only ever sees a directory,
    # so skip_filenames / the TEMPLATE_ prefix (both filename-level, indexer.py's
    # _iter_included_paths) have to be checked separately here, where the actual
    # filename is known. Without this, confirming a file named e.g. "index.md"
    # would move successfully and report indexed:true, but never actually appear
    # as a searchable document.
    skip_filenames = {n.lower() for n in _load_index_config()["skip_filenames"]}
    if filename.lower() in skip_filenames or Path(filename).stem.upper().startswith("TEMPLATE_"):
        return JSONResponse({
            "error": (
                f"'{filename}' matches a filename the indexer always skips (skip_filenames "
                "or a TEMPLATE_ prefix) — it would move successfully but never become "
                "searchable. Rename it before confirming."
            )
        }, status_code=400)

    dest = dest_dir / filename

    # Lock the exists-check + move together — checking dest.exists() in this
    # async function and moving later in a separate to_thread call left a window
    # where two concurrent confirms (or a double-click) could both pass the
    # check before either move landed, silently defeating the 409 anti-overwrite
    # policy via shutil.move's copy+remove fallback path.
    def _check_and_move():
        with _staging_confirm_lock:
            if dest.exists():
                raise FileExistsError(str(dest))
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))

    try:
        await asyncio.to_thread(_check_and_move)
    except FileExistsError:
        return JSONResponse({
            "error": f"A file named '{filename}' already exists at '{dest_rel}'."
        }, status_code=409)
    except Exception as exc:
        return JSONResponse({"error": f"Move failed: {exc}"}, status_code=500)

    indexed = await asyncio.to_thread(_reindex_now_sync)
    return JSONResponse({"ok": True, "moved_to": f"{dest_rel}/{filename}", "indexed": indexed})


# ---------------------------------------------------------------------------
# Tool 10 — propose a new article for admin review (no auth — anyone can call)
# ---------------------------------------------------------------------------

async def propose_article(filename: str, content_base64: str) -> str:
    """Propose a new markdown article for admin review before it enters the knowledge base.

    Anyone can call this — it does NOT require admin authentication. The file is
    written to a staging folder (configured by an admin in the dashboard Settings
    tab) and does NOT get indexed or become searchable until an admin reviews and
    confirms it via the Staging tab in the dashboard.

    Args:
        filename:       Desired filename, must end in .md (case-insensitive). Only
                        the basename is used — path separators or '..' are rejected.
        content_base64: Full markdown content, base64-encoded, UTF-8 text.
    """
    if not filename.lower().endswith(".md"):
        return "Rejected: filename must end in .md — this tool only accepts Markdown."
    if "/" in filename or "\\" in filename or ".." in Path(filename).parts:
        return "Rejected: filename must not contain path separators or '..'."
    safe_name = Path(filename).name
    if not safe_name:
        return "Rejected: filename is empty after sanitization."

    # Reject oversized input by encoded length BEFORE decoding — this tool has no
    # admin auth, so an unbounded decode would let any caller force a large
    # allocation ahead of the size check. Base64 expands ~4/3, so cap the
    # encoded string a bit above that ratio rather than decoding first.
    if len(content_base64) > _UPLOAD_MAX_BYTES * 4 // 3 + 8:
        return f"Rejected: content exceeds {_UPLOAD_MAX_BYTES // (1024 * 1024)} MB limit."

    import base64 as _b64
    # Strip whitespace (newlines/CR/spaces from wrapped base64 output) before decoding.
    # Done AFTER the size check above — that check bounds on encoded length as a cheap
    # heuristic, and legitimate line-wrap overhead is small, so stripping first would mean
    # scanning a possibly-huge string before the size gate can reject it.
    content_base64 = re.sub(r"\s+", "", content_base64)
    try:
        raw_bytes = _b64.b64decode(content_base64, validate=True)
    except Exception:
        return "Rejected: content_base64 could not be decoded as valid base64."
    if len(raw_bytes) > _UPLOAD_MAX_BYTES:
        return f"Rejected: content exceeds {_UPLOAD_MAX_BYTES // (1024 * 1024)} MB limit."
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return "Rejected: content is not valid UTF-8 text."
    if not text.strip():
        return "Rejected: content is empty."

    if not _index_ready:
        return _NOT_READY_MSG
    _log_tool("propose_article", {"filename": safe_name})

    def _sync() -> str:
        folder = _get_staging_folder()
        if not folder:
            return ("No staging folder is configured yet. Ask an admin to set one in the "
                     "dashboard Settings tab before proposing articles.")
        staging_dir = (Path(REPO_ROOT) / folder).resolve()
        # Defensive re-checks — mirror the save-time guards in case the setting was
        # edited directly in the DB (or scan_paths changed) after being validated at
        # save time. This tool has no admin auth, so both must hold or any MCP
        # caller could write anywhere the misconfigured folder points to.
        if not staging_dir.is_relative_to(Path(REPO_ROOT).resolve()):
            return ("Server misconfiguration: the configured staging folder resolves outside "
                     "the repository. Ask an admin to fix it in Settings.")
        if _scan_path_covers(staging_dir):
            return ("Server misconfiguration: the configured staging folder is now covered by "
                     "a scan path and would be indexed immediately. Ask an admin to fix it in Settings.")
        staging_dir.mkdir(parents=True, exist_ok=True)
        dest = staging_dir / safe_name
        dest.write_text(text, encoding="utf-8")
        return (f"Article proposed and staged as '{safe_name}'. An admin must review and "
                 "confirm it in the Staging tab before it becomes searchable.")

    try:
        result = await asyncio.to_thread(_sync)
        _log_tool_done("propose_article")
        return result
    except Exception as e:
        _log_tool_err("propose_article", e)
        raise


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    import argparse
    from indexer import build_index

    parser = argparse.ArgumentParser(description="Knowledge MCP Server")
    parser.add_argument(
        "--no-watch",
        action="store_true",
        help="Disable the file-system watcher (lower CPU/RAM; re-index on restart only)",
    )
    parser.add_argument(
        "--fts-only",
        action="store_true",
        help="Skip semantic/vector search; use keyword FTS5 only (minimal RAM, no embedding model loaded)",
    )
    parser.add_argument(
        "--model-ttl",
        type=int,
        default=None,
        metavar="SECONDS",
        help=(
            "Seconds of search inactivity before the embedding model is unloaded from RAM "
            "(default: 600). Set to 0 to disable auto-unload after searches."
        ),
    )
    args = parser.parse_args()

    enable_watch = not args.no_watch
    fts_only = args.fts_only

    global _MODEL_TTL
    _ttl_env = os.environ.get("KNOWLEDGE_MODEL_TTL")
    if args.model_ttl is not None:
        _MODEL_TTL = args.model_ttl
    elif _ttl_env is not None:
        try:
            _MODEL_TTL = int(_ttl_env)
        except ValueError:
            _logger.warning(f"KNOWLEDGE_MODEL_TTL={_ttl_env!r} is not a valid integer — using default {_MODEL_TTL}s.")
    # else: stays 600 (default)

    if fts_only:
        import embedder
        embedder._FTS_ONLY = True
        _logger.info("FTS-only mode — semantic search disabled.")

    _logger.info(f"Repo root : {REPO_ROOT}")
    _logger.info(f"Endpoint  : http://{_HOST}:{_PORT}/mcp")
    _logger.info(f"Dashboard : http://{_HOST}:{_PORT}/ui")

    def _run_initial_index() -> None:
        global _last_build_time, _index_ready, _error_count
        with _index_lock:
            _logger.info("Building knowledge index...")
            try:
                _ensure_embed_schema()    # migration: idempotent; "no such table" silently caught
                _ensure_quality_schema()  # migration: quality_score column + format_issues table
                _ensure_content_management_schema()  # migration: doc_embeddings, doc_similarities, folder_suggestions
                build_index(REPO_ROOT, DB_PATH, progress_cb=_set_progress, **_build_index_kwargs())
                _last_build_time = datetime.datetime.now()
                _logger.info(f"Initial index complete at {_last_build_time.strftime('%H:%M:%S')}")
                _ensure_analytics_tables()
                _ensure_topic_cards_table()
                _seed_default_cards()
                _migrate_card_filters()
                _migrate_language_card_filters()
                _migrate_folder_suggestions_doctype()
                _migrate_structured_description_v1()
                _migrate_dev_tools_path_v1()
            except Exception as exc:
                _error_count += 1
                _logger.error(f"Initial index failed: {exc}")
            finally:
                _set_progress("", 0, 0, "")
                _index_ready = True
                _embed_schema_ready.set()    # always signal embed worker — even on error
                _quality_schema_ready.set()  # always signal quality worker — even on error
                _logger.info("Index ready — MCP tools now accepting queries")

    # Load Ollama config from meta table (overrides env-var defaults if user saved config via UI)
    global _OLLAMA_HOST, _OLLAMA_MODEL, _OLLAMA_EXE_PATH
    _OLLAMA_HOST, _OLLAMA_MODEL, _OLLAMA_EXE_PATH = _load_ollama_config()

    global _QUERY_EXPANSION_ENABLED
    _QUERY_EXPANSION_ENABLED = _load_query_expansion_enabled()

    global _AUTO_FORMAT_ON_UPLOAD
    _AUTO_FORMAT_ON_UPLOAD = _load_auto_format_on_upload()

    global _QUERY_EXPANSION_TIMEOUT
    _QUERY_EXPANSION_TIMEOUT = _load_query_expansion_timeout()

    global _MCP_EXPANSION_TIMEOUT
    _MCP_EXPANSION_TIMEOUT = _load_mcp_expansion_timeout()

    # Register built-in tools conditionally — skipped tools are omitted from the MCP manifest
    # Guard with DB_PATH.exists() to avoid creating a schema-less DB file on first run
    _builtin_cfg = _load_builtin_tools_config() if DB_PATH.exists() else {n: True for n in _BUILTIN_TOOL_DEFAULTS}
    _builtin_fns: dict[str, object] = {
        "search_knowledge":     search_knowledge,
        "get_pattern":          get_pattern,
        "get_teachable_moment": get_teachable_moment,
        "get_instruction":      get_instruction,
        "list_instructions":    list_instructions,
        "get_answer":           get_answer,
        "get_related_articles": get_related_articles,
        "add_note":             add_note,
        "get_recent_articles":  get_recent_articles,
        "propose_article":      propose_article,
    }
    for _bname, _bfn in _builtin_fns.items():
        if _builtin_cfg.get(_bname, True):
            mcp.tool()(_bfn)
            _logger.debug(f"Built-in tool registered: {_bname}")
        else:
            _logger.info(f"Built-in tool disabled (skipped): {_bname}")

    # Register card tools from previous session before mcp.run() — skipped on first run (no DB yet)
    if DB_PATH.exists():
        _ensure_topic_cards_table()
        _seed_default_cards()
        _migrate_card_filters()
        _migrate_language_card_filters()
        _migrate_folder_suggestions_doctype()
        _migrate_structured_description_v1()
        _migrate_dev_tools_path_v1()
        _migrate_reauthor_default_cards_v1()
        _migrate_doctype_to_file()
        _prior_cards = _db_get_cards()
        for _card in _prior_cards:
            _make_card_tool(_card)
        if _prior_cards:
            _logger.info(f"Registered {len(_prior_cards)} card tool(s) from DB")

    threading.Thread(target=_run_initial_index, daemon=True, name="initial-index").start()

    global _EMBED_THREAD
    _EMBED_THREAD = threading.Thread(target=_embedding_worker, daemon=True, name="embed-worker")
    _EMBED_THREAD.start()
    _logger.info("Background embedding worker started")

    global _QUALITY_THREAD
    _QUALITY_THREAD = threading.Thread(target=_quality_scan_unscored, daemon=True, name="quality-worker")
    _QUALITY_THREAD.start()
    _logger.info("Background quality worker started")

    # Watchdog: live re-index on .md file changes (skipped when --no-watch or enable_watch=false)
    if not enable_watch:
        observer = None
        _logger.info("File watcher disabled (--no-watch).")
    else:
        try:
            from watchdog.observers import Observer
            from watchdog.events import FileSystemEventHandler

            def _rebuild_and_unload():
                global _index_pending, _last_build_time, _reindex_count, _error_count
                if not _index_lock.acquire(blocking=False):
                    # A build is already running — mark dirty so it loops once more.
                    # unload_model() is NOT called here; the running build's finally handles it.
                    with _index_pending_lock:
                        _index_pending = True
                    _logger.info("File change detected while indexing — queued for catch-up run")
                    return
                _logger.info("Watchdog triggered — starting re-index")
                try:
                    while True:
                        with _index_pending_lock:
                            _index_pending = False
                        try:
                            build_index(REPO_ROOT, DB_PATH, progress_cb=_set_progress,
                                        **_build_index_kwargs())
                            _last_build_time = datetime.datetime.now()
                            _reindex_count += 1
                            _logger.info(f"Re-index complete (#{_reindex_count}) at {_last_build_time.strftime('%H:%M:%S')}")
                        except Exception as _exc:
                            _error_count += 1
                            _logger.error(f"Re-index failed: {_exc}")
                            break  # don't retry on error; next file event will re-trigger
                        with _index_pending_lock:
                            if not _index_pending:
                                break
                        _logger.info("New file changes arrived during build — running catch-up pass")
                finally:
                    _set_progress("", 0, 0, "")
                    _index_lock.release()
                    import embedder as _emb
                    _emb.unload_model()
                    _logger.info("Embedding model unloaded after re-index")
                    _schedule_model_unload()

            class _KBWatcher(FileSystemEventHandler):
                def on_any_event(self, event):
                    if not str(event.src_path).endswith(".md"):
                        return
                    global _rebuild_timer
                    with _rebuild_lock:
                        if _rebuild_timer is not None:
                            _rebuild_timer.cancel()
                        _rebuild_timer = threading.Timer(5.0, _rebuild_and_unload)
                        _rebuild_timer.start()

            candidate_dirs = {
                REPO_ROOT / "docs",
                REPO_ROOT / ".github",
            }
            # Remove dirs that are subdirectories of another watched dir to prevent
            # double-firing events (watchdog recursive=True already covers subtrees)
            watch_dirs = {
                d for d in candidate_dirs
                if not any(d != other and str(d).startswith(str(other) + "/") for other in candidate_dirs)
            }
            observer = Observer()
            scheduled = []
            for watch_dir in watch_dirs:
                if watch_dir.exists():
                    observer.schedule(_KBWatcher(), str(watch_dir), recursive=True)
                    scheduled.append(watch_dir)
            if scheduled:
                observer.start()
                global _observer
                _observer = observer
                _logger.info(f"Watching {len(scheduled)} director{'y' if len(scheduled) == 1 else 'ies'} for .md changes")
            else:
                observer = None
        except ImportError:
            observer = None
            _logger.warning("watchdog not installed — live re-index disabled.")

    _logger.info("Knowledge MCP Server ready")
    try:
        mcp.run(transport="streamable-http")
    except KeyboardInterrupt:
        pass  # clean Ctrl+C shutdown — asyncio/anyio re-raises this after uvicorn exits
    finally:
        if observer is not None:
            observer.stop()
            observer.join()


if __name__ == "__main__":
    main()
