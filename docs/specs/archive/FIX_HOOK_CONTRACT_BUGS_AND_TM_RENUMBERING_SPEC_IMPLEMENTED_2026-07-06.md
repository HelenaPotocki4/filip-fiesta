# Fix Hook Contract Bugs and TM Renumbering — Spec

**Status**: Implemented 2026-07-06 (same session as this spec's authoring)

## Problem

Several new KB articles were added to `docs/articles/` (ported from downstream repos, plus one
approved out of the Knowledge MCP Staging tab). Reviewing them surfaced:

1. A content duplicate — one new article restated an already-existing Teachable Moment.
2. A TM-number collision — two new files both claimed `TM #106`, and a third claimed `#107`
   (which would collide again once the first conflict resolved).
3. Two of the surviving articles documented **real, verified bugs in this repo's own tracked
   `.github/hooks/` config and `.claude/hooks/` documentation** — this repo was shipping the
   exact broken patterns the new articles warned about.

## Root Causes

**Bug A — bare relative path in hook command fields.** Copilot CLI's `bash`/`powershell` hook
JSON fields are full command strings, not script paths. A bare path
(`"powershell": ".github/hooks/scripts/x.ps1"`) is executed via `powershell -Command "<field>"`,
which silently no-ops (exit 0, fail-open) instead of running the script. All 4 of this repo's
own Copilot hook configs used this bare form.

**Bug B — deny via `exit 1` instead of `exit 0` + stdout JSON.** Per a live-verified Copilot CLI
session, non-zero exit (except 2) is the fail-closed *crash* channel — stdout is discarded and
Copilot shows a generic "hook errored" message. The correct deny mechanism is emitting the
`permissionDecision` JSON and exiting 0. This repo's 4 hook scripts denied via `exit 1`.

**Bug C — Claude Code hook docs missing `${CLAUDE_PROJECT_DIR}`.** A bare relative `-File` path
is resolved by PowerShell against the hook subprocess's actual spawn cwd, which is not
guaranteed to be the project root. Every tracked doc showing users how to wire up personal
`UserPromptSubmit` hooks used the bare form, and one existing article
(`DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md`) directly asserted the opposite ("Claude Code
executes hook commands with the project root as the working directory") — a factual error this
work corrected.

## Changes Made

1. Deleted `docs/articles/teachable-moments/TM_101_TOOL_FIT_ASSESSED_NOT_INVOKED.md` (duplicate
   of the already-existing TM #103).
2. Renumbered: `TM_106_AL_ASSERTERROR_ROLLS_BACK_UNCOMMITTED_SETUP.md` → TM #107;
   `TM_107_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md` → TM #108;
   `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` kept as TM #106. Updated all cross-references.
3. Bug A: explicit `powershell -NoProfile -File "..."` / `bash "..."` invocation in
   `.github/hooks/{security,block-main-commits}.json`,
   `.github/hooks/{localization-guard,test-existence-check}.json.example`, and
   `.github/hooks/README.md`'s example.
4. Bug B: deny paths in `.github/hooks/scripts/{check-secrets,block-main-commits}.{ps1,sh}`
   changed from `exit 1` to `exit 0` + stdout JSON; corrected header comments.
5. Bug C: `${CLAUDE_PROJECT_DIR}/` prefix added to hook command examples in
   `docs/articles/tools/{GIT_STATE_BANNER,TOOL_ROUTING_MAP,HALT_STATE_AND_VERSION_DRIFT_BANNERS,KNOWLEDGE_MCP_HEALTH_CHECK}.md`;
   corrected the false working-directory claim in
   `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` by splitting it into
   the two distinct mechanisms (process spawn cwd for `-File` resolution vs. the stdin payload's
   `.cwd` field for in-script data lookups).
6. Deliberately left untouched, as historical record: two archived specs
   (`TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md`,
   `GIT_STATE_INJECTION_HOOK_SPEC_IMPLEMENTED_2026-07-05.md`) and
   `TM_105_FAIL_OPEN_FIX_SWALLOWED_DELIBERATE_DENIES.md`'s "exit 1" empirical claim — TM #106
   already frames itself as refining TM #105's premise, which is the correction mechanism.
7. Article-auditor pass on all 5 surviving new articles (Grade A after fixes) plus the corrected
   `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` passage (Grade A, no changes needed).
8. `docs/articles/INDEX.md` + `docs/CONTENT_MAP.md`: 5 new rows (1 Pattern, 1 Dev Tools/Other,
   3 TMs). Statistics: Patterns 51→52, Other 54→58, Total 232→237.

## Verification

- Grep confirms zero remaining bare-path occurrences in `.github/hooks/*.json(.example)`.
- Grep confirms zero remaining bare `.claude/hooks/inject-*.ps1` in the 4 live docs (the TM #108
  bug-example and the two archived specs intentionally retain the bare form).
- Grep confirms zero remaining `exit 1` on a deny path in the 4 hook scripts.
- All 4 edited `.github/hooks/*.json(.example)` files validated as syntactically correct JSON.
- Article-auditor pass: all 6 reviewed files graded A.

## Related

- TM #105, #106, #107, #108 (this session)
- `docs/articles/agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md`
