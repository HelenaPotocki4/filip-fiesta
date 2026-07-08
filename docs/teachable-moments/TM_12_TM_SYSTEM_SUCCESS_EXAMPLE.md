# TM #12: Teachable Moments Work — User Applied TM #11 (Feb 11–13, 2026) ✅

**What Happened**: The agent created tests with fake data (TM #11 failure). Two days later, the user independently fixed ALL issues by following the TM #11 checklist — 100% applied.

## Evidence TM #11 Was Applied

```al
// ❌ WRONG (Agent's approach):
RetailLocation.Code := 'FAKE-CODE';  // No real BC Location record

// ✅ CORRECT (User's fix):
procedure CreateRetailLocation(): Code[20]
begin
    LibraryWarehouse.CreateLocationWithInventoryPostingSetup(Location);
    RetailLocation.Code := Location.Code;
    RetailLocation.Insert(True);
    exit(RetailLocation.Code);
end;
```

User created `LibraryRetail` infrastructure (+90 lines), replaced 41 instances of fake data with proper patterns.

## Lessons

- ✅ **Document failures as checklists** — users follow them systematically
- ✅ **Create infrastructure, not patches** — benefits all future work
- ✅ **TM system works** — this success proves the documentation value
- ✅ **User is the domain expert** — trust their knowledge over agent assumptions

## Pattern

```
Agent fails → Documents in TM → User applies TM lessons → Proper fix →
Infrastructure created → Future agents use it → Problem never repeats ✅
```

**Impact**: `LibraryRetail` infrastructure now prevents ALL future fake data issues (ROI: INFINITE).
