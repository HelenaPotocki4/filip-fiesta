# TM #45: Buffer Sequential Numbers vs Actual Line Numbers in Copy Document (Mar 27, 2026)

**Problem**: "Original Posted Inv. Line No." showed ordinal (1, 3, 5) instead of actual invoice
line numbers (10000, 20000). "Returned Line No." had the same bug — LinkedLine.Get in
StandardPostingRetBET always failed silently.

**Root Cause**: SplitPstdRetailLinesPerILE (the DEFAULT path for standard items with exact cost
reversal) passed `TempRetailLineBuf."Line No."` (buffer sequential) as 4th param to
AddRetailDocLine, instead of `FromRetailLine."Line No."` (actual). The other two callers
(CopyRetailLinesToBuffer, SplitRetailDocLinesPerItemTrkg) were already correct.

**Fix**: One-line change: 4th param from `TempRetailLineBuf."Line No."` to `FromRetailLine."Line No."`

**Rule**: In copy-document buffer chains, always trace which "Line No." is the buffer's internal
sequence vs the original document's actual line number. Buffer line numbers are arbitrary;
document line numbers carry business meaning (lookup keys, FlowField filters).

**Impact**: Fixed both "Returned Line No." (posting cross-reference) and "Original Posted Inv.
Line No." (return tracking FlowField) in one change.
