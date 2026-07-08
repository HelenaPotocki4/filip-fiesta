# Pre-Plan Reviewer Pattern — Review the Plan Before Writing

**Category**: ⭐ Best Practices
**Tags**: AI Development, Reviewer Agent, Quality Loop, Planning, API Accuracy, Knowledge Base, Pre-Write Review
**Date Added**: 2026-05-31

______________________________________________________________________

## Problem

The standard quality loop runs a reviewer *after* code or content is written. For knowledge base articles, documentation, or any work where **fabricated facts silently pass through** (no compiler, no test suite), writing first and reviewing after means:

- Errors propagate across all generated files before anyone notices
- N agents write N articles based on the same wrong premise
- The reviewer must fix multiple instances of the same mistake

In the MAUI KB session, two critical API errors were in the plan:

1. `{x:Bind}` described as the MAUI compiled binding syntax — it is UWP/WinUI only; MAUI uses `x:DataType`
1. `Shell.Navigate()` described as the navigation method — it does not exist in MAUI; the correct API is `Shell.Current.GoToAsync()`

If these had not been caught in the plan, all 10 articles would have taught incorrect APIs.

______________________________________________________________________

## Solution: Review the Plan, Not Just the Output

Before spawning implementation agents for any content-heavy task (KB articles, documentation, generated code scaffolding), run a **reviewer pass on the plan itself**:

```
1. Write the plan (article scopes, API names, version claims)
2. Run reviewer agent → "review this plan for API accuracy before any writing begins"
3. Fix critical findings in the plan
4. THEN spawn the writing agents
```

The reviewer receives the plan document and checks:

- Are the API names correct for the target platform/version?
- Are the version attributions accurate?
- Are there any cross-platform confusions (e.g., UWP API described as MAUI)?
- Are there any deprecated patterns presented as current?

______________________________________________________________________

## When to Apply

Apply the pre-plan review when **all of these are true**:

| Signal                                                  | Why it matters                                    |
| ------------------------------------------------------- | ------------------------------------------------- |
| Multiple agents will write in parallel                  | An error in the plan multiplies across all agents |
| No compiler or test suite to catch errors               | Fabricated facts pass silently                    |
| The content cites specific APIs, versions, or behaviors | These are the highest-risk claims                 |
| The domain is unfamiliar or recently changed            | Higher chance of outdated knowledge               |

For simple single-file changes or refactors with a compiler: the standard post-write review is sufficient.

______________________________________________________________________

## Cost vs. Benefit

|                          | Pre-plan review         | Post-write review only            |
| ------------------------ | ----------------------- | --------------------------------- |
| **When error is caught** | Before writing starts   | After N files written             |
| **Fix effort**           | Edit the plan (minutes) | Edit N files (proportional)       |
| **Agent tokens wasted**  | None                    | All agents that wrote bad content |
| **Reviewer time**        | ~1 review of plan       | ~N reviews of files               |

For a 10-article parallel KB expansion, catching 2 critical errors pre-plan saved approximately 10× the fix work.

______________________________________________________________________

## Implementation Notes

- The pre-plan reviewer does not need to be exhaustive — focus it on **factual claims**: API names, method signatures, version numbers, platform-specific behaviors
- Give the reviewer a **known-risk checklist** specific to the domain (e.g., "MAUI has no `{x:Bind}` — check for this")
- The pre-plan review is *not* a substitute for the post-write review — run both

______________________________________________________________________

______________________________________________________________________

## Extension: Run the Reviewer on Specs Too

The same pattern applies to **specification documents**, not just implementation plans. A spec that describes exact function signatures, API patterns, or version-sensitive behavior can contain bugs just as a plan can — and those bugs propagate into every implementation line written from the spec.

In the Ollama Query Expansion spec (2026-06-02), running a reviewer on the finished spec document caught:

- `asyncio.get_event_loop()` — deprecated in Python 3.10+, RuntimeError in 3.12 inside a coroutine
- `cfg.enabled` used as "Ollama is configured" — conflated two distinct states (Ollama unavailable vs. user toggled AI Suggest off), hiding the expansion toggle for a valid use case
- Missing `try/except` on `request.json()` — would cause unhandled 500 on malformed input

All of these would have been implementation bugs, not spec-level suggestions.

**When to run reviewer on a spec:**

| Signal                                                                            | Why                                                                             |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Spec includes full code snippets                                                  | Code in specs can contain bugs                                                  |
| Spec references specific API calls, async patterns, or version-sensitive behavior | Same risk as plans                                                              |
| Spec will be handed to a developer agent (not the author) for implementation      | Bugs in the spec become bugs in the implementation without a second set of eyes |

**Workflow:**

```
1. Write spec
2. Run reviewer: "review this spec for correctness — look for code bugs,
   API misuse, missing error handling, and semantic inconsistencies"
3. Fix CRITICAL and BUG findings in the spec
4. THEN implement from spec
```

______________________________________________________________________

## Related Patterns

- \[[QUALITY_LOOP_FIX_TEST_REVIEWER_PATTERN]\] — reviewer after every fix and test run
- \[[PLAN_PERSISTENCE_PATTERN]\] — commit plans before they are lost
- \[[TM_59_ASYNCIO_GET_EVENT_LOOP_DEPRECATED_CONCISE]\] — specific bug caught by spec reviewer
