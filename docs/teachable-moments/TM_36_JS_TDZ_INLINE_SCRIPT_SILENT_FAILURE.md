# TM #36: JavaScript TDZ in Large Inline Scripts — Silent Async Failure (June 4, 2026)

**Tags**: javascript, temporal-dead-zone, async, dashboard, spa
**Date**: 2026-06-04
**File**: `docs/articles/teachable-moments/TM_36_JS_TDZ_INLINE_SCRIPT_SILENT_FAILURE.md`

______________________________________________________________________

**Date**: June 4, 2026
**Impact**: Two dashboard tabs stuck on "Loading…" after hard refresh; empty document list when restoring from localStorage
**Cost**: ~45 min — symptom was subtle (navigate-away-and-back fixed it), root cause spread across 1,700 lines

## Problem

Dashboard UI had an init block near line 1,384 of a ~3,300-line single-file HTML/JS page:

```js
// line 1,384 — init IIFE
(function() {
  const startTab = localStorage.getItem('km_last_tab') || 'overview';
  if (startTab === 'overview') {
    loadMarkdownTab('overview');   // hits _loadedTabs → TDZ
  } else {
    switchTab(startTab, null);     // hits _activeType → TDZ
  }
})();

// ... ~1,700 lines later ...

const _loadedTabs = new Set();      // line 3,058
// ...
let _activeType = null;             // line 1,557 (still after init IIFE)
```

On hard refresh, the init IIFE ran synchronously. `loadMarkdownTab` accessed `_loadedTabs` (a `const`) before its declaration — **temporal dead zone**. The async function threw a `ReferenceError`, which silently rejected its Promise. The content div stayed at `<p>Loading…</p>` forever. No console error appeared because nothing awaited the returned Promise.

The documents tab had the same bug: `switchTab('documents')` called `loadAllDocs(_activeType)`, and `_activeType` (a `let`) was also declared after the IIFE.

## Why It Was Hard to Spot

1. **Silent failure** — async functions that throw in their synchronous preamble return a rejected Promise. If nothing `.catch()`es the result, the error disappears.
1. **Navigate-away-and-back fixed it** — by that point the full script had executed and all declarations were initialized. This made it look like a transient loading glitch, not a code bug.
1. **Root cause was 1,700 lines away** — nothing in the init code looked wrong locally.

## Root Cause

`const` and `let` declarations are **not hoisted** (unlike `var` and `function`). In a large single `<script>` block, any synchronous code that runs before reaching a `const`/`let` declaration cannot access that variable — it is in the **temporal dead zone** and throws `ReferenceError`.

`async function` declarations ARE hoisted, so the functions are callable — but their bodies still access the TDZ variables synchronously before the first `await`.

## Fix

Defer the init block via `setTimeout(fn, 0)`. A `setTimeout` callback is a **macrotask** and cannot run until the current synchronous script execution completes. By that point every top-level `let`/`const` declaration has been initialized.

```js
// Before (IIFE — runs inline, hits TDZ)
(function() {
  switchTab(startTab, null);
})();

// After (deferred — all declarations initialized before callback fires)
setTimeout(function() {
  switchTab(startTab, null);
}, 0);
```

## Decision Rule

| Scenario                                                  | Risk                                                            | Fix                          |
| --------------------------------------------------------- | --------------------------------------------------------------- | ---------------------------- |
| Init code runs synchronously during script evaluation     | TDZ if any referenced `let`/`const` is declared later           | `setTimeout(fn, 0)` to defer |
| Init code is inside a click/event handler                 | Safe — all declarations initialized before any user interaction | No change needed             |
| Init code is inside an async callback (fetch, setTimeout) | Safe — macrotask runs after script finishes                     | No change needed             |

## Warning Signs

- Large single-file HTML/JS where init logic and variable declarations are far apart
- Tab/page-restore logic that calls functions which reference top-level state
- Symptom: "works after navigating away and back" — a strong signal that declarations are initialized on second call but not on first
- No console error despite an async function visibly failing to produce output

## DO / DON'T

- ✅ **DO** use `setTimeout(fn, 0)` for any page-load init that calls functions relying on top-level state
- ✅ **DO** declare all shared state variables at the TOP of the script, before any init calls
- ✅ **DO** check for TDZ when an async function silently produces no output on first load
- ❌ **DON'T** assume an async function failure will produce a visible error — rejected Promises are silent unless caught
- ❌ **DON'T** assume `function` hoisting means all identifiers in the function body are accessible at call time
- ❌ **DON'T** diagnose "works after navigate-away-and-back" as a network/race condition without checking declaration order first
