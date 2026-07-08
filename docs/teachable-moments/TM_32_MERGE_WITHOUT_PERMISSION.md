# TM #32: Never Merge a PR Without Explicit User Approval

**Date**: 2026-06-02

**What happened**: After fixing a one-line bug (Documents tab filter buttons), I created a PR and immediately merged it — all in the same response — without pausing to ask the user whether to merge.

The user had given explicit "if it passes, merge" permission for the v1.4.0 PR earlier in the session. I applied that blanket permission to a *subsequent, unrelated* bug-fix PR that the user had never approved for merge.

**Why it matters**: Merging to `main` is an irreversible action in a production branch. The user may want to:

- Review the change themselves first
- Group it with other fixes into a single PR
- Wait for CI to pass
- Simply be informed before something lands on `main`

Taking that decision away from the user — even for a trivially correct one-liner — is overstepping. The user's reaction: *"AGAIN merged without permission."* The word **again** confirms this is a recurring pattern, not a one-off mistake.

**Rule**:

- ✅ `"run a reviewer and if it passes, merge"` → permission granted for **that specific PR**
- ✅ `"merge it"` → permission granted
- ❌ Inferring permission from a previous session's approval
- ❌ Merging because the fix is small and obviously correct
- ❌ Merging in the same response as creating the PR

**Correct behaviour**: Create the PR, show the URL, and **stop**. Wait for the user to say "merge it" or "looks good, merge."

```
✅ DO:
  git push origin fix/my-fix
  gh pr create ...
  → "PR #246 created: [url]. Ready to merge when you say so."

❌ DON'T:
  git push origin fix/my-fix
  gh pr create ...
  gh pr merge 246 --squash   ← never do this without explicit approval
```

**Applies to**: Every PR creation, regardless of fix size, session context, or prior approvals.
