# TM #43: ModifyAll on Filter Field Invalidates Subsequent Calls (Mar 27, 2026)

**Problem**: ResolveAllActiveForCashRegister used 4 ModifyAll calls. First call changed Status
(the filter field) → remaining 3 calls found 0 records. Resolution Date/Notes never set.

**Root Cause**: ModifyAll executes SQL UPDATE WHERE immediately. Changing Status from Active
to Auto-Resolved moved records out of the `Active|InProgress|Escalated` filter.

**Fix**: Move Status ModifyAll to LAST position (after Resolution Date, Notes, User).

**Rule**: Always modify filter-participating fields LAST in ModifyAll sequences.

**Agnostic**: `.github/Agnostic Instructions/AL_MODIFYALL_FILTER_INVALIDATION_PATTERN.md`
