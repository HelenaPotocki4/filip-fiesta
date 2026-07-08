# TM #107 — `asserterror` Rolls Back ALL Uncommitted Writes, Not Just the Failing Call's Own (Concise)

**What happened**: Two AL unit tests failed on a manual BC Test Tool run with "Gift card ...
does not exist" instead of the expected validation error. Each test issued a gift card, then ran
two `asserterror` calls against it in sequence — the first passed, but the second failed because
the card record itself was gone by then.

**Root cause**: in AL, an `Error()` — even one caught by `asserterror` — rolls back **all
uncommitted database changes back to the last explicit `Commit()`**, not just the changes made by
the call that raised the error. The gift card's `IssueGiftCard` insert had never been committed,
so the first `asserterror`'s error rolled it back too. `asserterror` only suppresses the error
from failing the test; it does nothing to protect the transaction from that rollback.

**Fix**: add an explicit `Commit()` after setup, before the first `asserterror`, whenever later
code in the same test method needs that setup to survive an intentional error. One `Commit()`
protects everything up to that point across any number of subsequent `asserterror` calls in the
same method.

**Full version**: `docs/articles/teachable-moments/TM_107_AL_ASSERTERROR_ROLLS_BACK_UNCOMMITTED_SETUP.md`
