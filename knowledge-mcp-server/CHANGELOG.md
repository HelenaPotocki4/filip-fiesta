# Changelog

## [3.4.2] — 2026-07-06

### Fixed
- **Quality-tab "Scan All"/"Scan Below Threshold" always showed Before as empty and every
  edited document as "new"** — root cause: `build_index()`'s watchdog re-index path deletes
  and re-inserts the `documents` row for any changed file (`documents.id` is
  `AUTOINCREMENT`), so `quality_score` always reset to `NULL` on the very next edit,
  regardless of whether the document had been scored before. `build_index()` now captures
  the old `quality_score` by `filepath` before the delete and restores it onto the newly
  inserted row, mirroring the existing `doc_hits` filepath-relink idiom in the same function.
  The score is carried forward, not recomputed — a genuine rescan (Scan All / Scan Below
  Threshold) still recomputes the "after" value fresh.
- **Trade-off, documented, not a bug**: `_quality_scan_unscored` (the one-shot startup
  self-heal thread that rescans any doc with `quality_score IS NULL`) no longer catches
  watchdog-edited docs on the next restart, since their score is no longer NULL. A manual
  "Scan All"/"Scan Below Threshold" click is now the only way to refresh an edited doc's
  score — this is required for the before/after diff to work at all.

## [3.4.1] — 2026-07-05

### Changed
- **Re-authored the 6 default topic cards** (`al_language`, `python`, `csharp_dotnet`, `maui`,
  `dev_tools`, `teachable_moments`) from passive contents-descriptions to **action-triggered**
  `when_to_use`/`description` phrasing ("BEFORE writing/implementing X, check here FIRST …"),
  so the tool docstring names the moment of action, not just the topic. The Teachable Moments
  card is the most action-oriented (check before implementing anything AI agents commonly get
  wrong). This is Stage A of the tool-routing-map work — it improves the source text the routing
  map is built from; card tools are deferred, so the improved text is not visible at selection
  time on its own.
- **Added `_migrate_reauthor_default_cards_v1`** — a one-shot migration (runs after
  `_migrate_structured_description_v1`) that refreshes these cards on existing DBs, overwriting a
  card **only when its stored `when_to_use` still equals the frozen old default** — user-customized
  cards are preserved. New text is read live from `DEFAULT_TOPIC_CARDS` (no duplicated-string drift).

## [3.4.0] — 2026-07-05

### Added
- **Benefits tab** — new 5th pill in the Docs tab (`GET /benefits` → `BENEFITS.md`), showcasing
  the server's value split by audience (AI agents vs. humans/teams). Follows the exact pattern
  of the existing Overview/Readme/Manual/Changelog pills — no new JS wiring needed beyond the
  route and the pill button, since `loadDocsSection()` is fully generic on the section name.

### Fixed
- **`README.md`, `STANDALONE_SETUP.md`, `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md`** — all
  three were stale relative to the actual v3.3.0 tool/tab inventory (stuck citing "6" or "5"
  tools; missing `get_related_articles`, `add_note`, `get_recent_articles`, `propose_article`;
  no mention of the Staging tab or workflow). Brought current with `OVERVIEW.md`, which was
  already accurate. Added a new Manual section (7d) walking through the Staging review workflow.

## [3.3.0] — 2026-07-04

### Added
- **`propose_article(filename, content_base64)`** — new MCP tool, no admin auth required, `.md`-only. Writes to a new admin-configurable `staging_folder` setting; rejects unsafe filenames (path separators, `..`), oversized content (reuses `_UPLOAD_MAX_BYTES`), undecodable base64, or non-UTF-8 text.
- **Staging folder setting** (Settings tab) — `GET/POST /staging/folder`, validated against `_scan_path_covers()` so it can never overlap a real scan path (which would auto-index staged drafts before review).
- **Staging tab** (dashboard, admin-gated) — lists proposed drafts (`GET /staging/files`), shows raw content + a live quality-grade preview (`GET /staging/content`, calling `format_checker.check_article`/`compute_score`/`score_to_grade` directly with no DB writes), lets an admin edit and save (`POST /staging/content`), and a destination picker (`GET /staging/destinations`, filtered to only scan-path-covered folders) feeding a confirm/move action (`POST /staging/confirm`) that physically moves the file and triggers an immediate reindex.
- **`indexer.py`** — new `_read_tags_from_content()` helper mirroring `_read_doc_type_from_content()`.

### Changed
- Extracted `_read_index_md_content()` (server.py) as the single source for `INDEX.md` content passed into `check_article()`, shared by both the new staging preview and the existing `_check_and_save_quality` — prevents the two call sites from silently disagreeing on which checks run.

### Fixed
- `GET /staging/folder` was missing its session-token check; client switched to `adminFetch()`.
- TOCTOU race between `/staging/confirm`'s 409 collision check and the move — serialized under `_staging_confirm_lock`.
- `_scan_path_covers()` now also respects `excluded_dirs`; `/staging/confirm` separately rejects filenames matching `skip_filenames` or a `TEMPLATE_` prefix — previously either could move a file that would then never actually get indexed.
- `/staging/destinations` and `/staging/confirm` disagreed on destination rules (picker checked scan-path coverage only; confirm also required a hardcoded `docs`/`.github` "watched root" match) — dropped the hardcoded watched-root concept entirely; `_scan_path_covers()` (the live `scan_paths` config) is now the single source of truth for both. `_watched_roots()`/`_is_under_watched_root()` removed.
- `propose_article` rejects oversized `content_base64` by encoded length before decoding, not after.
- **`staging_folder` had no repo-containment check** — an absolute path (e.g. `C:\Temp\evil`) silently discarded `REPO_ROOT` when joined via `Path() / folder`, and `_scan_path_covers()` correctly-but-insufficiently reported it as "not covered" (the condition the validation otherwise treats as valid). Since `propose_article` has no admin auth, this was an arbitrary-file-write primitive reachable via a simple admin typo/paste. Added `is_relative_to(REPO_ROOT)` checks at both save time and inside `propose_article`'s defensive re-check.

## [3.2.0] — 2026-06-27

### Added
- **Per-tool analytics tracking** — `doc_hits` and `failed_queries` tables now record `tool_name` (which MCP tool triggered the hit/miss); all 6 MCP tools pass explicit identifiers; By Tool breakdown table in Analytics tab
- **Coverage Gap clustering** — new `GET /analytics/coverage-gaps` endpoint clusters zero-result queries by shared keyword using `asyncio.to_thread`; top-10 gaps returned with ≥3 queries; exposed as a collapsible card in Analytics with "Create Article" shortcut
- **Dead Zone articles** — articles with zero all-time hits identified via LEFT JOIN null; displayed as a dedicated Analytics section with doc type and indexed date; candidates for re-tagging or deletion
- **Chunk Context expansion tracking** — `_increment_meta(conn, key)` helper tracks total expansions and hits in the `meta` table; stat card shows hit rate alongside Ollama expansion stats
- **Date range filter** — `?days=N` query param on `/analytics` (default 14; 0 = all time) applied to all time-series queries (top docs, failed queries, hits/misses by day, expansion history); pill buttons in Analytics tab (7d / 14d / 30d / All)
- **Collapsible Analytics sections** — all 8 Analytics sections toggle open/closed via `▼`/`▶` header click; preference persisted in `localStorage` per section key
- **CSV export** — new `GET /analytics/export?section=hits|misses|expansions` endpoint; no-auth read-only; Export ↓ links in Top Articles, Zero-Result, and Expansions sections
- **Suggest Tags in Quality tab** — "Suggest Tags" button appears on `missing_tags` issues when Ollama is enabled; calls existing `/doc-suggest-tags` endpoint; displays suggestion inline with an Apply button that opens the article edit modal pre-filled
- **`/note` Claude Code skill** — `.claude/skills/note/SKILL.md`; quick-capture for mid-session ideas/reminders appended to `docs/notes/PENDING_NOTES.md` with auto-classification label

### Changed
- **`dismissFailedQuery`** — switched from plain `fetch` to `adminFetch` (sends `X-Settings-Token`); row fades out on success via CSS transition instead of hard removal
- **`copyQueryAsTitle`** — `navigator.clipboard` API with `textarea` + `execCommand` fallback for network-IP access; shows ✓ Copied / ✗ Failed feedback; no longer auto-switches tabs
- **`tryFailedQuery`** — adds 1.5 s accent-color outline flash on the search input after switching to Search tab
- `_ensure_analytics_tables()` — 4 additive `ALTER TABLE` migrations for `tool_name` columns + indexes; `meta` seeds for `ctx_expansion_total` / `ctx_expansion_hits`
- `.mcp.json` guard added to `AI_INIT.md` and `AI_UPDATE.md` — agents must NOT auto-modify `.mcp.json` without explicit user confirmation; it is project-scoped and checked in
- **`/analytics/coverage-gaps`** now accepts `?days=N` and date-filters `failed_queries` consistently with all other analytics endpoints; `fetchCoverageGaps()` passes `_analyticsDays`

### Added
- **Quality tab issue code filter** — new `<select>` dropdown populated dynamically from `GET /quality-issue-codes`; stacks with existing status filter (Below / All / Unscanned); server-side EXISTS subquery filters articles to only those with the selected issue type

### Fixed
- **Zero-result table buttons (Try / Copy / Dismiss) broken** — onclick attributes used `JSON.stringify` in double-quoted HTML, causing the attribute to close early; replaced with `data-*` / `this.dataset.*` pattern (same fix applied to Coverage Gaps and Suggest Tags buttons)
- **HTTP 500 on `/analytics`** — two sequential SQL bugs: (1) `date_clause` used alias `h.hit_at` in unaliased `tool_stats` queries; fixed with separate `dh_date_clause`; (2) dead zone query referenced non-existent `d.created_at` column (`documents` table uses `date_added`); fixed column name in both server query and UI renderer
- **SQL injection in `/quality-articles` `issue_code` filter** — `issue_code` query param was embedded via f-string into EXISTS clause; replaced with `?` placeholder and bound parameter

---

## [3.1.0] — 2026-06-27

### Added
- **`get_related_articles(filepath_or_title)`** — new MCP tool; returns up to 5 articles related to a given document by semantic similarity, sourced from `doc_similarities`. Falls back to FTS5 + semantic keyword search when no similarity pairs exist for the target document.
- **`add_note(title, content, doc_type, tags)`** — new MCP tool; indexes agent-written content directly into the KB during a session without opening the dashboard. Validates `doc_type` label, guards against filename collisions with a `_<timestamp>` suffix, and runs the standard quality check on the note.
- **`get_recent_articles(limit)`** — new MCP tool; returns the N most recently added articles (ordered by `date_added DESC`, limit 1–50) as a markdown table.
- **Contextual chunk expansion** — `search_knowledge` now appends adjacent chunks (ordinal±1) from the same document for the top-ranked result as a "Context" section, providing more complete context in a single call.
- **Per-document dedup in `search_knowledge`** MCP tool — over-fetches 50 candidates from RRF fusion and deduplicates by filepath before applying the result limit, ensuring distinct documents in every result set (was already done in the REST `/search` endpoint but missing from the MCP tool).

### Changed
- `_fts_search` and `_semantic_search` — `c.ordinal` added to SELECT for contextual expansion support.
- `_BUILTIN_TOOL_DEFAULTS` — 6 → 9 entries; 3 new tools individually toggleable via Settings.
- `ui.html` Settings description — removed hardcoded tool count ("5 built-in MCP tools" → "built-in MCP tools").

---

## [3.0.2] — 2026-06-16

### Fixed
- **`indexer.py`** — Partial re-index on INDEX.md change: only re-queues files whose metadata (title, tags, category, date_added) actually differs from the newly parsed INDEX.md row, instead of unconditionally re-indexing every covered file. DB query narrowed to INDEX.md-managed files only (`WHERE filepath IN (...)`). Removal-detection caveat: stale metadata for rows deleted from INDEX.md persists in search results until the file's content changes.

---

## [3.0.1] — 2026-06-16

### Added
- **Embed Index tab** — new dashboard tab (admin only) showing per-doc embedding status with filter pills (All / Done / Pending / In Progress / Failed), per-row status badges, error text on failed rows, and a per-row Process button. Auto-refreshes from the existing adaptive poll while the embed worker is active.
- **`embed_error` column on `documents`** — persists failure messages across restarts so errors remain visible without a live queue entry. Cleared on auto-retry and on successful embed completion.
- **`POST /embed/retry-failed`** — resets all failed entries in `embed_queue` and re-inserts orphaned queue rows for docs with no queue entry.
- **`POST /embed/retry-all`** — resets all non-running entries; intended for full re-embed after a model upgrade.
- **`POST /embed/retry/{doc_id}`** — single-doc retry; returns 400 if already running, 404 if not found.
- **`GET /embed-status?detail=true`** — optional param adds per-doc JOIN of `documents` + `embed_queue` (COALESCE exposes running queue state not stored on the documents table).
- **Embed Failures badge** on Overview tab — hidden when 0, red when > 0, links directly to Index tab.
- **Process All / Process Failed** bulk action buttons in Index tab (admin only; `confirm()` dialog on Process All).

### Fixed
- **XSS guard** — `statusBadge` wraps fallback value in `esc()` to prevent XSS on unexpected status values.
- **TOCTOU on single-doc retry** — `AND status!='running'` added to UPDATE + rowcount recheck closes the race window between the running check and the update.

---

## [3.0.0] — 2026-06-16

### Added
- **BGE-M3 sparse retrieval leg** — third retrieval leg alongside FTS5 and dense vector. `_sparse_search()` uses CASE WHEN SQL scoring with a 0.01 weight threshold and `fetch_k` over-fetch for `doc_type` filtering. All 5 search entry points updated (`search_knowledge`, `get_answer`, `_fn`, `_route_search`, streaming phase 2); `_route_suggest` left as 2-leg intentionally.
- **`chunks_sparse_index` table** — stores sparse vectors with FK `ON DELETE CASCADE`.
- **`_ensure_embed_schema()` migration** — additive startup migration for the new sparse table; `_check_model_identity()` now recreates `chunks_sparse_index` after dropping it on model upgrade.
- **Auto-install deps on startup** — `pip install -e .` self-call at `server.py` startup so Windows Service restarts (which bypass `start.ps1`) pick up new `pyproject.toml` dependencies automatically.

### Changed
- **`embedder.py`** — `BGEM3FlagModel` (FlagEmbedding) replaces `TextEmbedding` (fastembed). New `embed_both()` for single-pass dense+sparse indexing; `embed_one_query()` and `embed_sparse_one()` for symmetric query-time encoding (BGE-M3 is symmetric — no instruction prefix needed).
- **`indexer.py` `_generate_embeddings()`** — uses `embed_both()` at batch=12; sparse inserts committed atomically with dense.
- **`server.py` `_fetch_and_embed_one()`** — uses `embed_both()`, batches at 12, writes sparse atomically.
- **`_rrf_fuse()`** — accepts `sparse_rows=None` for backwards-compatible 2-leg calls.
- **`pyproject.toml`** — `fastembed` replaced by `FlagEmbedding>=1.2.9`; version `2.3.1` → `3.0.0`.

### Fixed
- **Windows Service cp1252 encoding crash** — `server.py` reconfigures stdout/stderr to UTF-8 with replace fallback at startup; `indexer.py` replaces Unicode arrow (`→`) with ASCII (`->`) in the model-change print to avoid `UnicodeEncodeError` on the default cp1252 console.
- **`chunks_sparse_index` not recreated after model-change drop** — `_check_model_identity()` was dropping the table on upgrade but not recreating it, causing the background embed worker to fail with `no such table: chunks_sparse_index` on every document.

---

## [2.5.2] — 2026-06-16

### Fixed
- **`indexer.py`** — Preserve analytics across re-index: `doc_hits.doc_id` had `ON DELETE CASCADE` referencing `documents(id)`. Every time INDEX.md changes caused articles to be deleted and re-inserted with new IDs, the cascade wiped all analytics. Fix: nullify `doc_id` before the document DELETE (prevents cascade), add `filepath` column to `doc_hits` for re-linking, re-link orphaned rows after upserts. Startup backfill resolves pre-existing rows that have `doc_id` but no `filepath`.
- **`server.py`** — Startup migration adds `doc_hits.filepath` column and runs the backfill.

---

## [2.5.1] — 2026-06-16

### Fixed
- **`ui.html`** — Reindex progress bar in Settings tab: after `saveIndexConfig()` triggers a background re-index, a progress bar now appears below the save button and is driven by the existing `_statsTimer` (1500 ms cycle), requiring no additional server changes. Progress clears to "Re-index complete" when `index.building` drops to false. `_reindexPending` flag also cleared on server error so the bar hides correctly if the server goes offline mid-reindex.

---

## [2.5.0] — 2026-06-16

### Added
- **Staleness configuration** — `staleness_days` persisted in `meta` table (default 180); `GET /staleness-config` and `POST /staleness-config` endpoints; configurable via new Article Staleness section in Settings tab.
- **Distinct staleness badge states** — orange **Stale** (verified but older than `staleness_days`) vs purple **Unverified** (`verified_date IS NULL`); `_qualityStalenessDays` global populated from `/quality-summary` response.
- **Documents tab verified filter bar** — All | ✓ Verified | ⚠ Stale | ? Unverified client-side filter; `renderVerifiedFilterBar()` + `setVerifiedFilter()`.
- **`POST /verify-all`** — marks all documents as verified in one call; Verify All button added to Documents tab filter bar.
- **Migration backfill** — existing articles receive `verified_date = now` on first migration so pre-existing content is not immediately flagged as unverified. New articles inserted after migration start with `verified_date = NULL`.

### Changed
- **`_get_quality_summary`** — returns separate `stale_count` (verified but old) and `unverified_count` (NULL) instead of a combined stale count; includes `staleness_days` in response.
- **Quality tab layout** — staleness days config moved from Quality tab summary bar to Settings tab; Quality tab now contains operations only (Scan All, Auto-Format, Smart Reformat).
- **Verify All** — moved from Quality tab to Documents tab filter bar row.

### Fixed
- **Filter bar button onclick** — `JSON.stringify` was producing double-quoted strings inside double-quoted `onclick` attributes, breaking the filter buttons; fixed with single-quote literals.
- **Mark Verified 401** — removed session token guard from the `/doc/{id}/verify` endpoint (localhost only); added `_showToast` error feedback.
- **Reviewer fixes** — `_index_ready` guard on `/doc/{id}/verify`; `verifyAll` updates `_globalAllDocs` as well as `_allDocs`; `clearTimeout` before re-using success message.

---

## [2.4.0] — 2026-06-16

### Added
- **`get_answer` MCP tool** — new built-in tool: runs hybrid search (top 3 results) then synthesizes an answer via Ollama; returns the answer + source citations. Falls back to raw excerpts when Ollama is offline. Registered in `_BUILTIN_TOOL_DEFAULTS` so the enable/disable UI toggle applies.
- **Article staleness tracking** — `verified_date TEXT` column added to `documents` via startup migration; `POST /doc/{doc_id}/verify` endpoint (session token required) sets `verified_date` to UTC now; `/docs` list includes `verified_date`; `/quality-summary` includes `stale_count` (> 180 days or never verified).
- **Stale badge** — orange Stale badge on article cards in Documents tab; Mark Verified button in article detail panel.
- **Search gap Create Article shortcut** — Copy button on each failed query row in the Analytics tab; copies the query to clipboard, flashes confirmation, and navigates to the Upload tab.

### Fixed
- **UI layout stability (Quality tab)** — `#scanProgressWrap`, `#formatProgressWrap`, `#srProgressWrap` switched from `display:none` to `visibility:hidden` so adjacent buttons do not shift when progress bars appear or hide.
- **`get_answer` fallback** — uses `row.get('excerpt') or chunk_text[:200]`; semantic search rows lack an `'excerpt'` key.
- **`_route_doc_verify`** — catches `sqlite3.OperationalError` for missing column (pre-migration DBs) → returns 503; removes redundant inline `import datetime`.
- **`_get_quality_summary`** — removes redundant inline `import datetime`.
- **`get_answer` error handling** — wraps body in `try/except` with `_log_tool_err` + re-raise, matching the established pattern across all other tools.

---

## [2.3.1] — 2026-06-15

### Added
- **`recheck_all.py`** — offline batch re-scorer: reads all articles from the DB, runs `format_checker.py` against each file on disk, and updates `quality_score` and `format_issues` in-place. Used to refresh DB scores after bulk article edits without re-uploading. Skips rows where the source file is not found on disk.

### Fixed
- **`format_checker.py` `_check_structural`** — code-fence detection gap: horizontal rules (`---`) adjacent to code blocks were miscounted as unlabeled fences in edge cases, causing false-positive `unlabeled_code_fence` warnings on well-formed articles.

### Changed
- `pyproject.toml`: version `2.1.0` → `2.3.1` (catching up missed bumps for v2.2.0 and v2.3.0).

---

## [2.3.0] — 2026-06-14

### Added
- **`**Doc Type**: <label>` field in article headers** — doc type classification is now read from an explicit human-readable field in every article file instead of being inferred from filename prefixes at index time. Authors control classification directly; the field is visible in the file.
- **`_LABEL_TO_DOCTYPE` / `_DOCTYPE_TO_LABEL` constants** — 10-entry bidirectional mapping between human-readable labels (`"AL Language"`, `"Dev Tools & MCP"`, etc.) and internal DB keys (`"al"`, `"dev_tool"`, etc.) in `indexer.py`. Duplicated (not imported) in `format_checker.py` to keep that module dependency-free.
- **`_read_doc_type_from_content(raw)`** — new indexer function that extracts the field via regex. `_insert_doc_and_chunks` now uses `forced_type or _read_doc_type_from_content(raw) or "knowledge"` instead of filename-prefix logic.
- **`_inject_doc_type_field(raw, label)`** — server helper that inserts `**Doc Type**: <label>` into an article header using a 4-case priority: (1) guard if already present, (2) after `**Category**:` line, (3) inside `---` frontmatter block, (4) after first blank line.
- **`_migrate_doctype_to_file()`** — idempotent startup migration that writes `**Doc Type**:` into every file in the DB that doesn't have it yet; sets a `meta` guard key to prevent re-runs; triggers a background reindex if any files were updated.
- **`POST /api/classify-preview`** — new endpoint that calls `_classify_by_ollama` from `folders.py` with a synthetic doc dict and returns `{"label", "doc_type", "confidence"}`. Used by the upload UI to pre-populate the doc_type picker before the user submits.
- **Upload UI Ollama pre-population** — on file select, the upload form calls `/api/classify-preview` with the derived title and pre-fills the Document Type picker with the Ollama suggestion and confidence %. User can override before submitting.

### Changed
- **`format_checker.py`**: `_PREFIX_TO_DOCTYPE` dict and `doc_type_mismatch` check block removed. New `missing_doc_type` ERROR (field absent) and `unknown_doc_type_label` WARNING (label not in known list) checks added. `_LABEL_TO_DOCTYPE` / `_VALID_DOC_TYPE_LABELS` replace the old prefix dict.
- **`_route_upload`**: injects `**Doc Type**: <label>` into `raw_text` before `_chunk_and_index_sync` so uploaded articles (DB-only, no file on disk) carry the field in stored content.

### Removed
- **`_classify_doc_type(path)`** — filename-prefix classification function removed from `indexer.py`. Classification is now entirely driven by the `**Doc Type**:` field in article content.
- **`_PREFIX_TO_DOCTYPE`** — prefix-to-doc_type dict removed from `format_checker.py`.

---

## [2.2.0] — 2026-06-07

### Added
- **Language-aware doc_types** — `search_al_language`, `search_csharp_dotnet`, `search_maui`, `search_python`, `search_dev_tools`, `search_teachable_moments` language-scoped MCP tools added alongside the existing `search_knowledge` tool. Each routes to a doc_type filter.
- **`filter_tags` OR logic** in `_make_card_tool` — topic card filter tags now match with OR semantics; any matching tag qualifies a chunk.
- **`GET /doc-types`** endpoint — returns available doc_type values for use by UI pickers.
- **Dynamic doc_type pickers** — Upload and Edit forms populate their Document Type selectors from `/doc-types` at runtime instead of hardcoded options.
- **Ollama co-classification** — on article upload and re-index, Ollama suggests both a virtual folder and a doc_type; the suggestion is shown in the UI for user confirmation.

---

## [2.1.0] — 2026-06-07

### Added
- **Content-hash dedup guard** — `_migrate_content_hash_v2` adds a UNIQUE index on `documents.sha256` and an `index_skipped` table. At index time, files whose content already exists at another path are recorded in `index_skipped` instead of being added as duplicates. Eliminates the 15+ duplicate docs that were inflating RRF scores.
- **`docs_fts` document-level FTS table** — `_migrate_docs_fts_v3` creates an FTS5 virtual table on `documents(title, tags)`. Title hits receive a 1.5× RRF multiplier; tag hits receive 1.2×. Indexed at insert time, cleaned at delete time in both `indexer.py` functions.
- **`_docs_fts_search` + `_apply_doc_boosts`** — two new helpers in `server.py` implementing doc-level title/tag search and score boosting. Wired into `search_knowledge` at both the early-return path (high-confidence) and the expansion path.
- **Corpus stopwords** — `_QUERY_STOPWORDS` extended with `language`, `bc`, `microsoft`, `development`. `_sanitize_fts_query` now strips stopwords for plain queries only (not boolean/quoted) to avoid invalid FTS5 expressions like leading `AND`.
- **`GET /index-skipped`** — API route returning the last 200 skipped files with path, reason, duplicate_of, and timestamp. Requires admin session token.
- **Skipped Files section** — Documents tab now shows a collapsible "Skipped Files" table (4 columns: path, reason, duplicate_of, skipped_at). Requires Settings unlock.
- **Scan path directory browser** — each scan path row in Settings now has a Browse… button that opens the existing folder picker modal, allowing visual path selection instead of manual typing.
- **`_ensure_schema` migration gate** — restructured to run `_migrate_content_hash_v2` and `_migrate_docs_fts_v3` for both new and existing databases (previous early-return guard blocked all migrations on live DBs).
- **`dev_tools` card path fix** — `_migrate_dev_tools_path_v1` one-time migration clears the stale `docs/articles/tools/` path filter from the dev_tools topic card. Incorrect path was causing `search_dev_tools` to return NO_MATCH on every query.

### Fixed
- **Migration atomicity** — meta guard keys for `_migrate_content_hash_v2`, `_migrate_docs_fts_v3`, and `_migrate_docs_fts_rebuild_v3a` are now written inside the same `executescript()` call as the DDL. Previously, a crash between DDL and the separate `conn.execute()` meta INSERT could leave the guard unset, causing the DELETE dedup to re-run on next startup.
- **`chunks_fts` orphan rows** — `_migrate_content_hash_v2` now rebuilds `chunks_fts` after the dedup DELETE so orphan FTS rows left by cascaded chunk deletes are cleared.
- **Empty-query guard** — `_fts_search` and `_docs_fts_search` now return empty results immediately if `safe_query` is empty, preventing a swallowed FTS5 `OperationalError` when all tokens were stopwords.
- **XSS in Skipped Files table** — `loadSkippedFiles` now wraps all rendered fields in `esc()`. Uses `adminFetch` (passes auth token) and handles 401 gracefully.
- **Rebuild failure visibility** — `_migrate_docs_fts_rebuild_v3a` now logs a `[WARN]` when the FTS rebuild fails instead of silently swallowing the error.

### Changed
- `pyproject.toml`: version `1.9.5` → `2.1.0`

## [1.9.5] — 2026-06-07

### Added
- **`docx_export_available` in `/server-info`** — UI reads this flag on load; DOCX button is hidden entirely when python-docx is not installed (no silent JSON download as `.json` file).
- **`downloadDocx(docId)` JS function** — DOCX button now uses fetch+blob instead of `<a href download>`, so server-side errors (501/404/400) show an alert instead of downloading a JSON file.

### Changed
- **`python-docx` promoted to core dependency** — moved from `[upload]` extras to `dependencies` in `pyproject.toml`. DOCX export is a core UI feature; it should not require manual extras installation.

## [1.9.4] — 2026-06-07

### Added
- **Ollama model delete** — `POST /ollama/delete` endpoint removes an installed model via `client.delete()`. Requires admin token.
- **"Remove" button per installed model** — Ollama settings panel now lists each installed model with a ✕ Remove button; confirms before deleting then auto-refreshes the panel.

### Fixed
- **"Not reachable" vs "no models" differentiation** — Ollama panel now distinguishes: HTTP 503 (Ollama not running) shows "— Ollama not reachable —"; HTTP 200 with empty list shows "— No models installed — pull one below". The Download Ollama link is only shown when Ollama is not reachable.
- **Auto-refresh and auto-select after model pull** — panel already reloads on pull success; now also auto-selects the pulled model in the dropdown so no manual interaction is needed.
- **`_ollamaReachable` tracked in `testOllamaConnection`** — Refresh button now also updates reachability state.

## [1.9.3] — 2026-06-07

### Fixed
- **`similarity.py` stale vec0 row guard** — `_run_knn_and_store` now verifies each KNN neighbour exists in `documents` before inserting a `doc_similarities` pair. Eliminates the `FOREIGN KEY constraint failed` warning caused by stale `doc_embeddings` rows for previously deleted documents (vec0 does not enforce FK cascades).
- **`run_full_similarity_scan` Step 0 stale cleanup** — at the start of every full similarity rescan, orphaned `doc_embeddings` rows (doc_ids absent from `documents`) are deleted via a single anti-join query (O(1) instead of O(N) round-trips). Prevents stale rows from accumulating after document deletes.
- **`/export/{doc_id}` CRLF injection guard** — document title is now stripped of ASCII control characters (`\x00–\x1f`, `\x7f`) before being placed in the `Content-Disposition` filename parameter, preventing HTTP header injection via titles containing `\r\n`.
- **`/export/{doc_id}` intentional public access documented** — added docstring clarifying the route is public by design (consistent with `/doc/{doc_id}`; download links are `<a href download>` tags that cannot send auth headers; server binds to `127.0.0.1` only).

## [1.9.2] — 2026-06-07

### Added
- **Article export endpoint** — `GET /export/{doc_id}?format=md|docx` downloads an article as Markdown (no extra deps) or DOCX (requires `upload` extras; returns HTTP 501 with install instructions if not available). Download links (⬇ MD / ⬇ DOCX) added to the Documents and Search detail panels in the dashboard UI.
- **`get_teachable_moment` semantic guidance** — when TM number is not found, response now explicitly instructs the caller to use `teachable_moments` with a topic description instead of the integer ID.
- **KB article: `KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md`** — documents topic card structure, Ollama isolation design (8 use cases, all stateless HTTP), memory model (KB = long-term, context window = session), and BGE v1.5 vs Ollama roles.
- **`AI_INIT.md` and `AI_UPDATE.md` v1.2.4** — Required MCP Pre-flight Tools section added (Sequential Thinking, Knowledge MCP, Serena mandate from operational issue).

### Fixed
- **TM privacy scrub** — 4 personal Windows paths replaced with `<USERNAME>` placeholder across 3 TM articles (`TM_23`, `TM_39`, `TM_48`).

## [1.9.1] — 2026-06-07

### Added
- **Structured card description fields** — `topic_cards` table gains `when_to_use` and `when_not_to_use` columns. The MCP tool description is now composed as `{when_to_use}\n\nNot for: {when_not_to_use}`, giving LLM routing models explicit positive and negative guidance in separate editable fields (routing accuracy improvement: ~13% → ~43% per arXiv 2505.03275).
- **`_migrate_structured_description_v1()`** — one-time idempotent migration (meta-key guarded, `try/except` around `ALTER TABLE ADD COLUMN`) that adds the two columns and backfills `when_to_use` from `description` for all existing cards. Called at all three startup/reset paths.

### Changed
- **Card editor UI** — single 600-char Description textarea replaced with two textareas: *Use for* (400 chars, required) and *Not for* (200 chars, optional). Tag filter section removed.
- **`POST /cards` and `PUT /cards/{id}`** — now require `when_to_use`; `description` derived server-side (double-write keeps `NOT NULL` constraint). `filter_tags` no longer accepted.
- **`/cards/suggest`** — Ollama prompt updated to return `{"when_to_use": "...", "when_not_to_use": "..."}` JSON with regex extraction and `JSONDecodeError`-safe fallback to plain text.
- **`filter_tags`** — removed from all active code paths (`_make_card_tool`, `_get_sample_titles`, CRUD endpoints, UI). Column retained in DB schema for compatibility.
- All 6 default cards updated with domain-specific `when_to_use` / `when_not_to_use` content.

## [1.9.0 — post-release additions] — 2026-06-05 to 2026-06-06

> These features and fixes were merged to `main` after the 1.9.0 tag without a pyproject.toml bump. They are included in 1.9.1.

### Added
- **Content management — Duplicate/Similarity Detection** (`similarity.py`) — `doc_embeddings` vec0 virtual table stores mean-pooled, unit-normalized per-document vectors. KNN similarity detection with configurable thresholds (0.92 = likely duplicate, 0.75 = similar). `run_full_similarity_scan` + incremental scan triggered after each embedding completes.
- **Content management — Virtual Folders** (`folders.py`) — 3-level folder cascade classifier: filename pattern → doc_type → Ollama fallback. Folder tree sidebar in the UI, group-by-folder view, auto-organize admin section.
- **Content management — 11 new API routes** — `/similarities`, `/detect-similarities`, `/folders`, `/organize/classify`, `/organize/apply-batch`, and supporting endpoints. `_SIM_SCAN_RUNNING` / `_CLASSIFY_RUNNING` flags with locks matching the existing quality-scan pattern.
- **BGE v1.5 asymmetric retrieval query prefix** — `_semantic_search()` now prepends `"Represent this sentence for searching relevant passages: "` to the query embedding. Fixes the vector-space mismatch that degraded all semantic search quality; passage embedding path (`_fetch_and_embed_one`) is untouched.
- **Chunk-too-large format check** — `format_checker.py` warns (`chunk_too_large`, −10 score) when a section's prose exceeds 2 000 chars (the indexer's split boundary). Excludes code fences from char count; uses H1–H3 regex to match indexer split points.
- **Quality tab fix hints** — `_renderIssueRow` reads `_ISSUE_FIX[issue_code].hint` and renders an accent-coloured hint below the description for all issues that have one. `chunk_too_large` entry added to `_ISSUE_FIX`.
- **Topic card tags picker** — Settings → Cards editor gains a tag multi-select (populated from `GET /tags`). Context-aware Suggest button passes selected tags to `/cards/suggest` for scoped Ollama description generation.
- **Deferred restart for topic card edits** — saving a card queues a server restart rather than restarting immediately, avoiding mid-save interruptions.
- **Tag filter input + path-prefix help text** — card editor filter row gets a live-search input for the tag picker; path-prefix field gains contextual help text.

### Fixed
- **`GET /tags` now also extracts from content frontmatter** — tags embedded in article body frontmatter are now indexed alongside metadata tags.
- **Correct default topic card tag values** — default card seeds used wrong tag formats; corrected to match the DB representation.
- **`_rrf_accumulate()` helper** — extracted shared RRF score accumulator from duplicated inline logic.
- **Lock Settings on 401 in `saveCard`, `deleteCard`, `restartCardsNow`** — these three UI actions called protected endpoints but did not call `lockSettings()` on a 401 response. Returning users would see a raw "Unauthorized" error with no prompt to re-authenticate.
- **Broken tag filters on language topic cards** — language cards (AL, Python, C#, MAUI) returned `NO_MATCH_FOUND` for every query because `filter_tags` required articles to have `**Tags**:` frontmatter — none do. Tag filters cleared; card descriptions rewritten with domain-specific subtopics and negative routing guidance (routing accuracy: ~13% → ~43%).

### Changed
- `indexer.py` `_check_model_identity()` — also drops `doc_embeddings` on model change so re-embedding uses correct dimensions.
- `_ensure_content_management_schema()` — two-connection pattern for vec0 + normal DDL migration; idempotent.
- KB articles: `BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md` and `BGE_M3_MULTI_RETRIEVAL_PATTERN.md` added (total 266 → 268); `MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md` added (269).

## [1.9.0] -- 2026-06-05

### Added
- **Ollama Windows Service deployment** -- `deploy_ollama_service.ps1` (Admin, PS 5.1+): provisions `OllamaService` via NSSM with centralized model storage at `C:\OllamaCentralModels` using `AppEnvironmentExtra "OLLAMA_MODELS=..."` (not `AppEnvironment`, which replaces the entire env). Handles model migration from user profile, tray-first kill order, 30 s readiness poll. Step 8 auto-registers KnowledgeMCP via `setup_wizard.py --service` when `.env` exists.
- **`remove_ollama_service.ps1`** -- removes OllamaService (stop + wait + NSSM remove), clears `DependOnService` on KnowledgeMCP, prompts before deleting model directory.
- **`services.ps1`** -- unified management script for both services. Actions: `start`, `stop`, `restart`, `status`. `start` polls Ollama API before starting KnowledgeMCP. `-ShowLog` tails `logs/service.log` live (Ctrl+C to exit). `start`/`stop`/`restart` auto-elevate; `status` runs without elevation.
- **`setup_wizard.py --service`** -- non-interactive (re)install of KnowledgeMCP Windows Service from existing `.env` + `config.json`. Fails clearly if `.env` absent (run wizard first) or `.venv` absent (run `install.ps1` first). Stops and removes the existing service before reinstalling (clean re-registration).
- **`NO_MATCH_FOUND` structured stop-signal** -- `search_knowledge()` and topic-card search now return a `## NO_MATCH_FOUND` header with an explicit stop instruction when no documents are found. Replaces "Try more specific topic words" messages that encouraged LLM retry loops. `quality="no_match"` recorded in `failed_queries` (analytics-only; no code paths branch on it).
- KB article `OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md` (Best Practices) -- architecture overview, 3-step setup, 4 critical gotchas: `AppEnvironmentExtra` vs `AppEnvironment`, tray-first kill order, `DependOnService` start-ordering semantics, GPU under SYSTEM on Windows 11 WDDM 2.x.
- `PATTERN_NSSM_WINDOWS_SERVICE_FOR_MCP_SERVERS.md` -- new `AppEnvironmentExtra` section.

### Changed
- `setup_wizard.py` `_install_service()` -- after NSSM registration, queries `sc.exe query OllamaService`; if found, sets `DependOnService=OllamaService` so KnowledgeMCP starts after Ollama at boot.
- `install.ps1` -- tip block before wizard prompt + step 0 in next-steps pointing to `deploy_ollama_service.ps1`.
- `start.ps1` -- header comment: notes this is dev/direct mode; points to `deploy_ollama_service.ps1` for production service deployment.
- Manual Section 3a -- Ollama service dependency callout added to Windows Service prerequisites.
- Manual Section 7b (Windows Service Deployment) -- rewritten around `deploy_ollama_service.ps1` as the recommended path; UI "Copy to Shared Location" retained as alternative with comparison note.

## [1.7.0] — 2026-06-03

### Added
- **Article Quality Grader** — every article is automatically scored (0–100) based on structural, metadata, and template conformance checks. New `quality_score` column on `documents`.
  - **Tier A — Structural**: `missing_h1`, `heading_level_skip`, `deep_heading`, `empty_section`, `unlabeled_code_block`, `trailing_only_heading`
  - **Tier B — Metadata**: `not_in_index`, `missing_tags`, `doc_type_mismatch`, `title_mismatch`, `missing_date`
  - **Tier C — Template**: per-`doc_type` checks for `teachable_moment`, `instruction`, and `pattern` articles
  - Score formula: `max(0, 100 − Σ deductions)` where ERROR=−20, WARNING=−10, INFO=−3. Displayed as letter grade (A–F).
- **Quality tab** — new nav tab showing below-threshold articles, configurable threshold slider, score badges (A=green, F=red), per-article issue drill-down, Dismiss and Apply buttons.
- **Configurable threshold** — stored in `meta` table (`quality_threshold`, default 70). Saved via `POST /quality-threshold` with debounce and "saving…" indicator.
- **On-demand Ollama suggestions** — "Get Ollama Fix" button per issue calls `POST /quality-generate-suggestions`. Optional; hidden when Ollama is not configured. Max 3 calls/doc, 15 s timeout.
- **Safe suggestion apply** — `POST /format-issues/apply` writes `.bak`, applies suggestion, re-runs checks, auto-restores on failure. Size sanity checks (50% min, 300% max) guard against truncated responses.
- **Auto-check on upload** — every article upload triggers Tiers A+B+C immediately; `quality` field included in the upload API response.
- **Startup auto-scan** — `quality-worker` daemon thread checks all documents with `quality_score IS NULL` at startup (mirrors embed worker pattern).
- **Batch re-check** — `POST /quality-check-all` re-scores every article in background (202, 409 if already running). UI polls `/quality-summary` for scan progress.
- **New `format_issues` table** — stores per-issue rows with severity, issue_code, line_no, Ollama suggestion, dismissed, and suggestion_applied flags. `ON DELETE CASCADE` on `doc_id`.
- **9 new API endpoints**: `/quality-summary`, `/quality-articles`, `/format-issues`, `/quality-threshold`, `/quality-check`, `/quality-check-all`, `/quality-generate-suggestions`, `/format-issues/dismiss`, `/format-issues/apply`
- **`/stats` response** includes `features.ollama_model` for UI to show/hide Ollama features.

### Changed
- `_chunk_and_index_sync` now returns `(chunk_count, cap_warning, quality_info)` (3-tuple); upload route includes `quality` key in response.
- `_run_initial_index` calls `_ensure_quality_schema()` before `build_index()`; signals `_quality_schema_ready` event in `finally` block.

## [1.6.0] — 2026-06-03

### Added
- **Background embedding queue** — embedding generation is now fully decoupled from the upload and index hot-paths. FTS5/keyword search is available immediately after upload; vector/semantic coverage builds progressively in a daemon thread (`embed-worker`).
  - New `embed_queue` table tracks per-document embedding jobs with priority, attempts, and status (`pending` / `running` / `done` / `failed`).
  - `embed_status` column added to `documents` for fast queue-free coverage checks.
  - `GET /embed-status` returns `{pending, running, done, failed, total, percent_complete, worker_active, worker_error}`.
  - Upload handler (`POST /upload`) enqueues at `priority=1` (user is waiting) and returns in < 1 s instead of blocking on ONNX model load.
  - Watchdog-triggered re-index (`build_index`) enqueues via `_enqueue_missing_embeddings()` at `priority=5` instead of blocking the index thread.
  - Crash recovery: on worker startup, `running` rows left by an unclean shutdown are reset to `pending` (attempts incremented) or marked `failed` (if exhausted); `documents.embed_status` is kept in sync.
- **Status tab — embedding progress card** — live progress bar showing `X / N docs embedded`, percent complete, and worker active/stopped state. Hidden when all embeddings are complete.
- **Search tab — degradation banner** — amber `⚠` banner shown while embeddings are still building, indicating keyword results are available immediately while semantic coverage catches up.

### Changed
- `build_index()` no longer calls `_generate_embeddings()` (synchronous ONNX pass). Startup no longer loads the embedding model; it is loaded lazily by the background worker.
- `_embedding_worker` is a daemon thread (not an asyncio task). FastMCP's `streamable_http_app()` hardcodes the Starlette lifespan and ignores the `lifespan=` constructor parameter for HTTP startup — asyncio tasks created via a custom lifespan would never start.
- Schema migration (`_ensure_embed_schema()`) is idempotent: safe to call on existing DBs and on first run before the `documents` table exists.
- When the embedding model changes (`_check_model_identity()`), `embed_status` is reset to `pending` and `embed_queue` is cleared so the worker re-embeds all documents with the new model.

### Fixed
- **`embed_queue` UNIQUE constraint** — `INSERT OR IGNORE` now correctly no-ops when a document is already queued; without `UNIQUE(doc_id)`, repeated `_enqueue_missing_embeddings` calls created duplicate rows.
- **Crash recovery `documents.embed_status` sync** — rows transitioning `running → failed` during startup recovery now update `documents.embed_status='failed'` so `percent_complete` is not permanently stuck below 100%.

## [1.5.0] — 2026-06-03

### Added
- **Analytics pagination** — Top Articles by Hits, Zero-Result Queries, and Semantic-Only Queries now paginate at 15 rows/page. Sort and filter always apply to the full dataset before pagination slices the result. Page controls (‹ Prev · numbered pages · Next › + "X–Y of N" counter) appear below each table. Changing a filter, sort column, or source pill resets all tables to page 1. Dismiss updates the in-memory dataset and re-renders so page state is preserved.
- **Combined Docs tab** — Readme and Manual nav entries merged into a single **Docs** tab with four section pills: Overview, Readme, Manual, and Changelog. Changelog pill is admin-locked (hidden until authenticated; auto-hides on lock and falls back to Overview section). Section choice persists in `localStorage` under `km_docs_section`. Hard-refresh restores the last-viewed section. Old `km_last_tab` values of `'readme'`, `'manual'`, `'overview'`, and `'changelog'` are automatically migrated to `'docs'` on first load after upgrade.

### Fixed
- **Docs section switching stuck on previous section** — Clicking a section pill after visiting another section left the content unchanged. `loadDocsSection` used a `Set`-based cache that returned early on hit without updating the shared `docsContent` element. Replaced with a per-section HTML cache object (`_docsSectionCache`) that always re-applies cached HTML on switch.

### Changed
- `GET /analytics` SQL queries: `LIMIT 50` raised to `LIMIT 500` (3 occurrences) so the full dataset reaches the client for client-side pagination.
- `dismissFailedQuery` now mutates `_analyticsData.failed_queries` in memory and calls `renderAnalytics()` instead of removing the DOM `<tr>` directly. Filters on both `query` AND `quality` to correctly handle the same query text appearing in both Zero-Result (`miss`) and Semantic-Only (`semantic_only`) tables.
- Navigation: standalone Overview and Changelog nav buttons removed; both are now sections within the Docs tab.

## [1.4.2] — 2026-06-04

### Fixed
- **Parallel MCP tool calls (≥3) interrupted** — `get_teachable_moment`, `get_pattern`, `get_instruction`, `list_instructions`, and topic-card search tools had synchronous SQLite calls inside `async def` bodies, blocking the asyncio event loop. Under 3+ concurrent tool calls, waiting tasks were timed out and returned `"The execution of this tool, or a previous tool was interrupted."` Fixed by moving each tool's DB work into a `_sync()` helper dispatched via `asyncio.to_thread()`. `search_knowledge` (which has `await asyncio.wait_for` inside its `with _conn()` block) is guarded instead with `asyncio.Semaphore(2)` to cap concurrent executions.
- **Silent tool failures invisible in logs** — exceptions thrown inside tool functions were not caught and logged, making failures impossible to diagnose from GET `/logs`. Added structured entry/exit/error logging (`[tool] <name> called/done/error`) at DEBUG/ERROR level for all six tool functions.

### Added
- `_log_tool()`, `_log_tool_done()`, `_log_tool_err()` logging helpers for per-tool-call tracing
- `_get_tool_sem()` — lazily initialized `asyncio.Semaphore(2)` used by `search_knowledge`

## [1.4.1] — 2026-06-04

### Fixed
- **Markdown tabs stuck on "Loading…" after hard refresh** — `const _loadedTabs` was declared ~1,700 lines after the init block that calls `loadMarkdownTab()`. The `const` was in the temporal dead zone at call time; the async function silently rejected its Promise and the content div never updated. Moved declaration before the init block.
- **Documents tab empty when restored from localStorage** — same class of bug: `let _activeType` was declared after the init block, causing `loadAllDocs(_activeType)` to hit the TDZ and never run. Fixed by deferring the entire tab-restore block via `setTimeout(0)`, guaranteeing all top-level declarations are initialized before any tab-load function runs.
- **`admin` tab missing from restore exclusion list** — users who last visited the Admin tab would be restored there on next page load instead of Overview. Added `'admin'` to the exclusion list.
- **Duplicate `adminTabs` literal** — the list `['settings','logs','changelog','upload']` existed in two places (`lockAdmin` and the tab-restore block) and could diverge. Extracted to a single `const ADMIN_TAB_IDS`.

### Changed
- **Status tab moved before Overview** in the nav bar.

## [1.4.0] — 2026-06-05

### Added
- **Configurable branding** (`GET /server-info`, `POST /server-info`) — server title (max 200 chars), server description, and logo URL are now admin-configurable and stored in the `meta` table. Dashboard `<h1>` and `<img>` update live when saved. Default title: `BE-terna Knowledge Server`.
- **About modal** (`GET /about`) — footer "ℹ️ About" link opens a modal with server name, version, description, license, and GitHub link. Version is resolved via `importlib.metadata` with inline TOML parse fallback; never hardcoded.
- **Admin tab password gate** — dedicated `🔒 Admin` nav button opens an Admin tab with a password input. All admin-only tabs (Settings, Setup, Logs, Technical Changelog, Upload) are hidden from the nav until authenticated. Auth state is persisted in `localStorage` and restored on page reload using a lightweight token validation call.
  - `adminFetch()` wrapper intercepts 401 responses and calls `lockAdmin()` automatically.
  - `unlockAdmin()` loads Settings data (scan paths, index config, description, cards) after unlock since those tabs were hidden during init.
  - `applyNavVisibility(isAdmin)` toggles all `data-admin="true"` nav buttons.
- **Brute-force deterrence** — `POST /auth` now awaits `asyncio.sleep(1)` on every failed authentication attempt (non-blocking; applies to all callers regardless of bind address).
- **Admin status endpoint** (`GET /admin-status`) — public endpoint returns `{password_configured: bool}`. Dashboard shows a warning nudge if the default password has not been changed.
- **Upload Article tab** (`POST /upload`) — admin-gated tab with drag-and-drop or click-to-select file input. Supports `.md`, `.pdf` (pdfplumber), and `.docx` (python-docx). Chunks with `_chunk_document()` from `indexer.py`; hard cap of 50 chunks per upload with a warning in the response. Duplicate filename returns HTTP 409. Embedding generation is async-wrapped with `asyncio.to_thread()`. PDF/DOCX dependencies are optional (`pip install knowledge-mcp-server[upload]`).
- **Article Feed tab** (`GET /recent-docs`) — public tab showing recently added documents with doc_type badge, tags, and date. Ordered by `created_at DESC`; limit configurable via query param (default 50, max 200). Replaces the publicly-accessible view of new content previously absent from the dashboard.
- **Dual changelog** — existing Changelog tab is now admin-gated (renamed "Technical Changelog") preserving CHANGELOG.md access for admins. New public "Article Feed" tab provides a read-only document feed for all users.
- `[project.optional-dependencies]` — `upload` extra added to `pyproject.toml`: `pdfplumber>=0.10` and `python-docx>=1.1`.

### Changed
- `GET /server-info` is the new branding endpoint. `POST /server-description` is unchanged for backward compatibility; `POST /server-info` extends it with `title` and `logo_url` fields.
- Navigation reordered: Overview → Status → Search → Documents → Analytics → Article Feed → Readme → Manual → (admin) Settings / Setup / Logs / Technical Changelog → 🔒 Admin.
- `unlockSettings()` / `lockSettings()` are now thin aliases for `unlockAdmin()` / `lockAdmin()` to avoid breaking any cached onclick handlers.

### Fixed
- **Setup tab incorrectly behind admin gate** — Setup nav button had `data-admin="true"` and `lockAdmin()` redirected away from it. Setup is now always public (explaining how to configure the server requires no authentication).
- **Upload tab unreachable** — `#tab-upload` existed in HTML but had no nav button. An admin-gated "Upload" nav button has been added.
- **Settings tab empty for returning logged-in users** — `initAdmin()` restored token from `localStorage` but never called `loadCards()`, `loadScanPaths()`, `loadIndexConfig()`, or `loadDescription()`. Returning users always saw empty Topic Cards, no Ollama panel, and no Built-in Tools config. Now calls all four after token validation succeeds.
- **Deep Reset feature** (`POST /admin/deep-reset`) — Danger Zone now has two reset options:
  - **Reset Content** (`scope=content`): wipes documents, analytics, FTS and vector index; preserves settings and password; re-seeds default topic cards; triggers background re-index.
  - **Factory Reset** (`scope=factory`): same as content reset plus clears all meta (except `embed_model`/`embed_dim`), invalidates all in-memory session tokens, and resets password to `P@ssw0rd`. UI clears `localStorage` token and reloads page.
- **Article Feed cards not clickable** — Feed document cards were rendered as plain divs with no interaction. Cards now have an `onclick` handler that switches to the Documents tab and opens the document detail view.
- **Analytics "Top Articles" not clickable** — Article titles in the Top Articles table were plain `<strong>` text. Wrapped in a clickable span that opens the document in the Documents tab.
- **Ollama actions showed raw "Unauthorized" error on 401** — `saveOllamaConfig`, `startOllama`, `stopOllama`, `pullOllamaModel`, `copyOllamaToShared`, and `clearOllamaExePath` all displayed the error string but never prompted re-authentication. All six now call `lockAdmin()` on a 401 response so the user can re-enter their password.
- **`start.ps1 -Restart` flag** — Added `-Restart` switch to kill any existing process on port 9130 before starting, allowing a clean server restart without manual process management.
- **`start.ps1` `$PID` collision** — `foreach ($pid in $pids)` loop variable conflicted with PowerShell's read-only automatic variable `$PID` (current process ID). Renamed to `$procId`.

## [1.3.0] — 2026-06-02

### Added
- **NDJSON 2-phase streaming search** (`POST /search/stream`) — dashboard search now returns base results immediately, then sends an `expanded` phase once Ollama query expansion completes. Keepalive newlines every ~15 s prevent browser timeouts during long expansion waits. Dashboard JS (`doSearchStream`) renders base results on arrival and merges in expanded results in-place.
- **Dashboard expansion timeout raised to 180 s** — `_QUERY_EXPANSION_TIMEOUT` max cap changed from 10 s to 180 s (3 minutes) in endpoint, loader, UI input (`max="180"`), and JS guard. Dashboard searches can now afford to wait out slow Ollama models.
- **Separate MCP expansion timeout** (`_MCP_EXPANSION_TIMEOUT`, default 3 s, max 10 s) — `search_knowledge` MCP tool uses this shorter budget while dashboard endpoints keep the longer dashboard timeout. Configurable via `POST /search/mcp-expansion-timeout` (auth-gated, same validation as the dashboard endpoint). Value stored in `meta` table as `mcp_expansion_timeout`. Exposed in `GET /cards/suggest-config` as flat key `mcp_expansion_timeout`.
- MCP timeout **Save** button + number input added to the Query Expansion settings row alongside the existing dashboard timeout input.
- **MCP smart early return** (`_MCP_SKIP_THRESHOLD = 3`) — in `search_knowledge`, if the base FTS+semantic fusion already produces ≥ 3 results, the Ollama expand task is cancelled immediately and base results are returned (~200 ms total). Expansion only waits for the full MCP timeout when the base result set is smaller than the threshold, i.e. when expansion is most likely to help.

### Fixed
- **`_record_expansion` unreachable on miss/fallback paths** (`search_knowledge`) — early `return` statements inside `try:` could skip the analytics write. Restructured to assign `_result` on all paths and fall through to the single `_record_expansion` call.
- **`import math` moved to top-level** — was inside `_route_search_expansion_timeout` handler; now at module level.
- **Expansion latency now measured inside the task** — `_expand_query_sync` captures `t0` at function entry and returns `(variants, latency_ms)` tuple. Callers unpack directly instead of computing `_exp_ms` from outer wall-clock time (which included base search time).
- **`expand_task = None` guard** — `expand_task` now initialised to `None` before `try:` in both `search_knowledge` and `_route_search`, with `create_task(...)` moved inside the `try:`. Prevents `UnboundLocalError` in `finally:` if task creation raises.
- **CSS token `var(--fg)` → `var(--text)`** in three ui.html locations (lines 1331, 1333, 2297) that used an undefined CSS variable.
- **Streaming search spinner leak** — the `searchExpanding` spinner div is now explicitly removed when the NDJSON stream closes without delivering an `expanded` phase (e.g. expansion disabled, timed out, or no quality improvement).
- **Filepath dedup in streaming endpoint** — `POST /search/stream` now deduplicates by filepath in both phase 1 and phase 2, matching the behaviour of the non-streaming `GET /search` endpoint.
- **Race condition in streaming keepalive loop** — `asyncio.wait_for(asyncio.shield(expand_task), timeout=15)` could silently drop the expansion result when the task completed at the exact 15 s tick boundary. After the keepalive `while` loop exits, the result is now re-checked unconditionally before yielding the expanded phase.

## [1.2.0] — 2026-06-02

### Added
- **Configurable Ollama expansion timeout** — Admin-settable via Settings → Ollama → Expansion timeout (0.5–10 s, default 2 s). Stored in `meta` table (`query_expansion_timeout`) and applied without restart via `POST /search/expansion-timeout`.
- `POST /search/expansion-timeout` — Auth-gated endpoint. Accepts `{"timeout": <number>}`. Clamps to [0.5, 10.0], rejects `bool`, `NaN`, and `Infinity`. Updates global in-process and persists to DB.
- `GET /cards/suggest-config` now includes `expansion_timeout: float` in all response branches so the UI always knows the current setting.
- Timeout number input + **Save** button in Settings → Ollama → Query Expansion row.

### Fixed
- **Parallel search architecture** — query expansion and base FTS+semantic search now run concurrently instead of sequentially. Base searches start immediately; expansion result is awaited for the remaining timeout window. On a slow/offline Ollama the total overhead is reduced from `expansion_timeout + base_search` to `max(expansion_timeout, base_search)` — eliminating the ~2 s stall seen when Ollama timed out.
- `_expand_query_sync` now passes `timeout_s` to `ollama.Client(timeout=...)` so the underlying HTTP call respects the configured limit rather than the Ollama library default.
- `_expand_query` passes `timeout_s` through to both `asyncio.wait_for` and `_expand_query_sync` instead of using a hardcoded `2.0` value.
- Applied same parallel fix to `_route_search` (dashboard `/search` endpoint) — previously had the same sequential stall as `search_knowledge`.
- `try/finally` in both search paths ensures the expansion `asyncio.Task` is cancelled if the base search raises before the await, preventing leaked background tasks.

### Notes
- `_exp_ms` timing now measures `max(expansion, base_search)` rather than `expansion_only`; the expansion footer latency label may be slightly higher than the pure Ollama response time when base search is faster than expansion. This is correct and expected — it reflects end-to-end expansion cost.

## [1.1.0] — 2026-06-02

### Added
- **Query Expansion search footer** — when expansion fires, a footer line is appended below the result table: `_Query expanded (620ms): "variant 1" · "variant 2"_`. Visible to Claude and users even when headings are summarized.
- **`query_expansions` table** — records every expansion attempt with original query, generated variants (JSON array), latency (ms), and timestamp. Added to `_ensure_analytics_tables()`; existing DBs get the table on next restart.
- **`_record_expansion()` helper** — fire-and-forget analytics write, called outside the main search `with _conn()` block to avoid write-lock contention.
- **Analytics tab — Expansions** — new "Expansions" stat card; success rate / avg latency / failed summary line; "Recent Expansions" table (last 20 rows: time, original query, variants, latency); timeline bar chart gains a 3rd orange series for expansion volume per day.
- **Status tab — Feature Flags row** — "Query Expansion: ON/OFF" and "AI Suggest: ON/OFF" pills below the existing watcher/model row. Query Expansion sourced from `GET /stats`. AI Suggest sourced from `_suggestConfig` (already loaded by the Settings tab — includes real Ollama reachability, no extra API call).
- `GET /analytics` now includes `expansion_stats` in its response (`total`, `success`, `failed`, `avg_latency_ms`, `recent`, `by_day`). Returns `null` on old DBs without the table.
- `GET /stats` now includes `features.query_expansion_enabled`.
- `POST /analytics/reset` now also clears `query_expansions` (gracefully skipped if table absent).

## [1.0.0] — 2026-06-02

### Added
- **Ollama Query Expansion** — Optional FTS5 recall booster. When enabled, the local Ollama model rewrites each search query into 2 alternative phrasings before the FTS5 step. All 3 FTS queries run sequentially; inner RRF (`_multi_fts_rrf`) fuses results, then feeds into the normal outer RRF with semantic results. Result heading shows `_(query expanded)_` when active. Default: disabled. Toggle in Settings → Ollama → Query Expansion.
- `POST /search/expansion-enabled` — Auth-gated. Persists `query_expansion_enabled` flag in meta table. Updates global in-process (no restart needed). Same pattern as `POST /cards/suggest-enabled`.
- `GET /cards/suggest-config` now includes `expansion_enabled: bool` and `ollama_available: bool` in all response branches. `ollama_available` reflects whether Ollama is reachable and a model is configured, independent of the AI Suggest user toggle.
- `_multi_fts_rrf()` internal helper — RRF fusion across N FTS result lists. With a single result set, preserves input order (no regression).
- Hard 2-second timeout on the Ollama expansion call — search always returns promptly even if Ollama is slow or unresponsive.

### Notes
- Query Expansion uses `asyncio.to_thread` (not `get_event_loop().run_in_executor()`), consistent with the existing `_route_suggest` pattern and safe on Python 3.12.
- `import asyncio` moved to top-level imports (was inline-only in prior versions).
- When expansion is disabled or times out, `_expand_query` returns `[]` and the pipeline is byte-for-byte identical to v0.9.0.

## [0.9.0] — 2026-06-02

### Added
- **Configurable Built-in Tools** — All 5 built-in MCP tools (`search_knowledge`, `get_pattern`, `get_teachable_moment`, `get_instruction`, `list_instructions`) are now individually toggleable from the Settings tab. Disabled tools are excluded from the MCP manifest on next startup.
- **Built-in Tools section in Settings** — New section above Topic Cards with enable/disable toggle per tool. Toggle writes to the `builtin_tools_config` JSON key in the meta table and triggers a server restart (~3 s downtime), identical to the Topic Cards restart pattern.
- `GET /builtin-tools` — Returns current enabled/disabled state and description for each built-in tool.
- `POST /builtin-tools` — Auth-gated. Accepts `{tool_name, enabled}`. Validates tool name against `_BUILTIN_TOOL_DEFAULTS`, requires `enabled` to be a boolean. Persists state to meta and triggers restart.

### Changed
- Built-in tool functions no longer use `@mcp.tool()` decorators at module load time. Registration is now conditional in `main()` based on `builtin_tools_config`, using the same `mcp.tool()(fn)` pattern already used by `_make_card_tool`.
- Restart log message updated from "card configuration changed" to "tool configuration changed".

### Notes
- Existing installations upgrade cleanly: if `builtin_tools_config` is absent from meta, all 5 tools default to enabled — no behaviour change.
- `_STATIC_TOOL_NAMES` is preserved as the reserved namespace. Topic Cards cannot claim built-in tool names even when the built-in is disabled.

## [0.8.0] — 2026-06-02

### Added
- **Ollama Shared Location Copy** — New "Windows Service Deployment" sub-section in the Ollama Settings panel. Copies the Ollama binary (and optionally installed models) from the per-user install at `%LOCALAPPDATA%\Programs\Ollama\` to `C:\ProgramData\ollama\`, making it accessible to Windows service accounts (SYSTEM, NetworkService). After copying, the server remembers the shared exe path in the meta table and uses it for all Start Ollama operations, automatically passing `OLLAMA_MODELS=C:\ProgramData\ollama\models` when spawning from the shared location.
- `GET /ollama/exe` — Returns the resolved exe path, stored exe path, inferred default source dir, and whether the shared location already exists. Used by the UI to pre-fill the source input.
- `POST /ollama/copy-to-shared` — Auth-gated. Accepts `{source_dir, copy_models}`. Streams NDJSON progress (same pattern as `/ollama/pull`). Uses `shutil.copytree(dirs_exist_ok=True)` to correctly handle Ollama's subdirectory structure (`lib\`, `app\`). On success, persists the shared exe path in the meta table.
- `POST /ollama/config` now accepts an optional `exe_path` field — allows the UI's "Clear" button to reset the stored exe path without re-submitting host/model. Host validation is now conditional (only runs when `host` is present in the request body).
- `_find_ollama_exe()` now checks the stored `_OLLAMA_EXE_PATH` first, then PATH, then known per-user locations, then `C:\ProgramData\ollama\ollama.exe`.

### Fixed
- **Misplaced `@mcp.custom_route` decorator** — `POST /ollama/start` decorator was incorrectly placed on `_find_ollama_exe()` instead of `_route_ollama_start()`, making the Start Ollama button non-functional. Decorator moved to the correct handler.
- `_route_ollama_start` now passes `OLLAMA_MODELS=C:\ProgramData\ollama\models` in the subprocess environment when launching from the shared location.

## [0.7.0] — 2026-06-02

### Added
- **Ollama Config UI** — New "Ollama" sub-section in the Settings tab (above Topic Cards) for managing Ollama directly from the dashboard, without editing `.env`.
- **Host & Model config** — Host input and model dropdown (sorted heaviest/most-powerful first by on-disk size) with inline Save Config. Config is persisted in the `meta` table and applied immediately — no server restart required. Priority: meta table > `.env` > hardcoded default.
- **Model pull** — Pull any Ollama model by name with a real-time progress bar streaming download progress chunk-by-chunk via NDJSON (uses `asyncio.Queue` + `call_soon_threadsafe` to avoid buffering the full download in RAM).
- **Refresh** — Re-fetches the installed model list from Ollama without reloading the page.
- **Stop Ollama** — Kills the local Ollama process (confirmation dialog required). Platform-aware: `taskkill` on Windows, `pkill` on Linux/macOS.
- `GET /ollama/models` — Returns installed models sorted by size descending, with `parameter_size` (e.g. `"7.6B"`) and `size_gb` (1 decimal place).
- `POST /ollama/config` — Auth-gated. Validates host scheme (`http://` or `https://`); verifies model exists in Ollama before saving; updates globals in-process.
- `POST /ollama/pull` — Auth-gated. Streams NDJSON pull progress. Error chunks propagated to UI.
- `POST /ollama/stop` — Auth-gated. Kills Ollama process, logs action for audit trail.

## [0.6.0] — 2026-06-02

### Added
- **Default Topic Cards** — 6 pre-seeded cards (AL Language, Python, C# & .NET, .NET MAUI, Dev Tools & MCP, Teachable Moments) created on first run. Guarded by a `cards_seeded` meta flag so user deletions are not restored on restart. Seeding and flag write happen in a single DB connection to avoid a read-then-write race between the main thread and the background index thread.
- **Dynamic Doc Type toggles** — The type filter buttons in the card add/edit form are now fetched from `GET /doc-types` (returns distinct `doc_type` values from the DB) instead of being hardcoded HTML. Falls back to 5 static defaults if the index is not ready yet (empty result, not an error).
- `GET /doc-types` — Returns a sorted list of distinct `doc_type` values present in the documents table.
- **Ollama AI Suggest** — A ✨ Suggest button in the card description field uses a local Ollama model to draft a tool docstring. Searches the knowledge base for context, builds a structured prompt, and calls `ollama.Client.generate()` in a thread executor (non-blocking). Requires `OLLAMA_HOST` (default `http://localhost:11434`) and `OLLAMA_MODEL` in `.env`.
- `GET /cards/suggest-config` — Returns `{enabled, model, host}` or `{enabled: false, reason}`. Checks: package installed → env configured → Ollama reachable → model exists → not disabled in settings.
- `POST /cards/suggest` — Auth-gated. Accepts `{display_name, tool_name}`, runs hybrid KB search for context, calls Ollama with a structured prompt, returns `{description}`.
- `POST /cards/suggest-enabled` — Auth-gated. Persists `ollama_suggest_enabled` in meta table (`"0"` or `"1"`), allowing the feature to be toggled from the UI without editing `.env`.
- **Suggest status row** in the Topic Cards settings section — shows current Ollama status (model name, reason if disabled) and Enable/Disable toggle button.

### Dependencies
- Added `ollama>=0.4.0`. Import is lazy — server starts cleanly if the package is not installed; suggest endpoints return `{"enabled": false}`.

## [0.5.0] — 2026-06-02

### Added
- **Topic Cards** — Domain-scoped MCP tools generated from user-defined cards. Each card produces a dedicated `search_<name>` tool with a custom docstring; the LLM sees named tools in its manifest instead of one generic search. Cards persist in the `topic_cards` SQLite table (additive migration — existing databases upgrade automatically on restart).
- `GET /cards` — List all topic cards (no auth required).
- `POST /cards` — Create a card (requires `X-Settings-Token`). Validates `tool_name` as lowercase snake_case and checks for collisions with built-in tools. Triggers a server restart.
- `PUT /cards/{id}` — Update a card (requires `X-Settings-Token`). Triggers a server restart.
- `DELETE /cards/{id}` — Delete a card (requires `X-Settings-Token`). Triggers a server restart.
- **Cards UI** — New "Topic Cards" section in the Settings tab (auth-gated): table of existing cards with inline add/edit form, doc-type toggles, tag and path-prefix filters. Warning banner notes the ~3 s restart downtime and the dependency on `knowledge.db`.
- **Card search filtering** — Type filtering delegated to existing `_fts_search`/`_semantic_search` `doc_types=` parameter; tag and path-prefix filtering applied post-RRF in Python using exact split-match (avoids false positives from SQL LIKE substring matches).
- Server restarts via `sys.exit(0)` after a 0.5 s flush delay; NSSM sees the clean exit and relaunches the process.

## [0.4.2] — 2026-06-01

### Added
- **Analytics reset** — New "Reset analytics" button in the Settings danger zone (requires authentication). Clears all hit counts, query logs, and timeline data via `POST /analytics/reset`.
- `.github` scan path now configurable — Previously hardcoded as always-on; now appears in the Settings scan paths list and can be removed or adjusted like any other path. Existing deployments with saved scan paths receive the new entry automatically on restart.

### Fixed
- **Copy button on remote** — Falls back to `execCommand('copy')` when `navigator.clipboard` is unavailable (plain HTTP / non-localhost access).
- **Copy button double-click** — Clicking Copy twice within 1.5 s no longer permanently sticks the "Copied!" label.
- `TEMPLATE_*.md` files in `.github/` are no longer indexed (prefix guard restored in generic scan loop).
- `copilot-instructions.md` added to default skip list — it is a Copilot config file, not a knowledge article.

## [0.4.1] — 2026-06-01

### Added
- **Settings password protection** — Configurable settings (description, scan paths, index config) are now hidden behind a password prompt. Default password: `P@ssw0rd`.
- `POST /auth` — verifies the settings password (SHA-256 hashed, stored in the `meta` table); returns an 8-hour session token.
- `POST /change-password` — updates the password hash and invalidates all active sessions (requires a valid session token).
- `POST /scan-paths`, `POST /index-config`, `POST /server-description` — now require a valid `X-Settings-Token` request header; return HTTP 401 otherwise.
- **Lock / Unlock UI** — Settings tab shows a lock form on open; configurable controls reveal only after the correct password is entered. Includes a Lock Settings button and a Change Password section.
- Auto-lock: any mutating save that receives a 401 (e.g., after token expiry) automatically returns the UI to the locked state.

## [0.4.0] — 2026-06-01

### Added
- **Branding** — Dashboard header now displays the BE-terna logo and the title "BE-terna Knowledge Server".
- **Server Description** — New text field in the Settings tab; a short label (max 500 chars) shown in the header beneath the server name. Persisted in the `meta` table under key `server_description`. Endpoints: `GET /server-description`, `POST /server-description`.
- **Changelog tab** — New dashboard tab that renders `CHANGELOG.md` from the server directory; content is always current (fetched fresh on each tab open, `cache: no-store`).
- **Readme tab** — New dashboard tab that renders `README.md` from the server directory.
- `GET /logo` — serves `logo/Logo.png` as `image/png` with a 1-day browser cache hint.
- `GET /changelog`, `GET /readme` — REST endpoints returning file content as `{"content": "..."}`.
- Self-contained inline markdown renderer (no CDN dependency): supports headings, pipe tables (escaped `\|` in cells handled), fenced code blocks, ordered/unordered lists, blockquotes, bold, italic, inline code, links, horizontal rules.

### Changed
- `README.md` — corrected stale `docs/`-only references; scan paths are configurable via the Settings tab since v0.2.0. Architecture table and intro paragraph updated to reflect this.

## [0.3.0] — 2026-06-01

### Added
- **Configurable index filter & chunk config** — Settings tab now exposes a second section with four additional indexer settings persisted in the `meta` table under key `'index_config'`:
  - `skip_filenames` — filenames to never index (chip UI, case-insensitive, default: `index.md`, `readme.md`, `_knowledge_template.md`)
  - `excluded_dirs` — directory names to skip recursively during scans (chip UI, default: `archive`, `cleanup-reports`, `agents`)
  - `chunk_max_chars` — max characters per chunk (number input, 500–8000, default: 2000)
  - `chunk_overlap_chars` — overlap between adjacent chunks (number input, 0–500, must be < max, default: 200)
- `GET /index-config` and `POST /index-config` REST endpoints.
- `DEFAULT_SKIP_FILENAMES`, `DEFAULT_EXCLUDED_DIRS`, `DEFAULT_CHUNK_MAX_CHARS`, `DEFAULT_CHUNK_OVERLAP_CHARS` exported from `indexer.py`.
- `_build_index_kwargs()` helper in `server.py` consolidates all config loading for all three `build_index()` call sites.

### Changed
- All `build_index()` call sites now use `**_build_index_kwargs()` — scan paths and index config are always loaded together from DB.
- `_split_oversized`, `_chunk_document`, `_insert_doc_and_chunks`, `_generate_embeddings`, `_iter_included_paths`, and `build_index` now accept optional params to override module-level defaults, enabling per-call customization.
- `_iter_included_paths` uses `is not None` guards (not `or`) so intentionally empty sets are respected; dir comparison is now case-insensitive.
- Hardcoded `[:2000]` embedding truncation in `_generate_embeddings` now respects the configured `chunk_max`.

## [0.2.0] — 2026-06-01

### Added
- **Configurable scan paths** — Settings tab now exposes a "Knowledge Scan Paths" editor. Saved paths are persisted in the SQLite `meta` table and used for all subsequent re-indexes. Defaults to `docs/articles` (recursive), `docs/domains`, `docs/languages`, `docs/development`, `docs/reference`.
- `GET /scan-paths` and `POST /scan-paths` REST endpoints.
- `DEFAULT_SCAN_PATHS` exported from `indexer.py` for external use.

### Fixed
- **Type filter (Documents tab)** — clicking a type pill now queries the server with `?type=<value>` instead of filtering a pre-loaded client-side slice; `teachable_moment` and other alphabetically-late types no longer appear empty.
- **Tag cloud dimming** — `_globalAllDocs` maintains the full unfiltered corpus so tag occurrence counts reflect all docs, not just the active type filter.
- **Concurrent fetch race** — `_loadSeq` counter discards stale in-flight fetches when the user clicks type filters rapidly.
- **Stale Documents tab** — tab re-open always reloads with the current active type filter.
- **Guide scan paths** — corrected from non-existent `.github/` subdirectories to `docs/domains/`, `docs/languages/`, `docs/development/`, `docs/reference/`.
- **`_EXCLUDED_DIRS` check** — applied consistently across all scan paths including `docs/reference/`.
- **`r.ok` guard in `loadAllDocs`** — non-2xx responses now throw an error instead of silently corrupting `_allDocs` with a plain object.
- **`_index_pending` dead signal** — removed broken `_index_pending = True` from scan-path reindex; when lock is busy the new paths (already saved to DB) apply on the next watchdog-triggered reindex.
- **`_save_scan_paths` race** — POST `/scan-paths` now returns HTTP 503 if the `meta` table does not yet exist (initial index still running), rather than an unhandled 500.
- **Tag + type filter composition** — type filter button no longer clears selected tags; both filters can now be active simultaneously.

### Changed
- `/docs` limit cap raised from 200 to 2000.
- `buildTagCloud()` no longer accepts an `allDocs` parameter; reads from module-level `_globalAllDocs`.

## [0.1.0] — initial release

- FastMCP + SQLite FTS5 + sqlite-vec + fastembed knowledge index server.
- Dashboard UI with Search, Documents, Analytics, Settings, Logs, and Setup tabs.
- Watchdog for automatic re-indexing on file changes.
