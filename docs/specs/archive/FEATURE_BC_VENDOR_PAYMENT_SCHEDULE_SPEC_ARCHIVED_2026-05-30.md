# FEATURE: Vendor Payment Schedule — BC AL Extension

**Spec File**: `FEATURE_BC_VENDOR_PAYMENT_SCHEDULE_SPEC.md`  
**Status**: Archived (never implemented)  
**Priority**: Medium  
**Estimated**: ~16h  
**BC Version**: BC27+  
**Created**: 2026-05-29

**Archive Note (2026-05-30)**: This was a synthetic demo spec created to exercise BC AL knowledge base patterns in a realistic scenario, not a real feature request. The template is language-agnostic and has no associated BC AL project. Archived without implementation.

---

## 1. Overview

A Business Central AL extension that lets AP teams define and manage **payment schedules** for vendor invoices. Instead of paying the full invoice amount in one run, a schedule splits it into installments with individual due dates and approval states. A manager-approval gate blocks any installment that exceeds a configurable per-vendor threshold.

This spec is designed to exercise the full range of BC AL knowledge base patterns in a single realistic feature.

---

## 2. Business Requirements

| # | Requirement |
|---|-------------|
| BR-01 | AP clerk can create a payment schedule for any open vendor ledger entry |
| BR-02 | Schedule is split into 1–12 installments; amounts must sum to invoice total |
| BR-03 | Each installment has a due date, amount, and payment method (Bank Transfer, Cheque, Direct Debit) |
| BR-04 | Installments above a per-vendor threshold require manager approval before releasing to payment journal |
| BR-05 | Approved installments are posted to a payment journal; one line per installment |
| BR-06 | All schedule actions emit telemetry to Application Insights |
| BR-07 | Full test coverage: unit tests for validation, integration tests for posting |

---

## 3. Object List

| Object Type | ID | Name | Purpose |
|-------------|-----|------|---------|
| Table | 50200 | `Vendor Payment Schedule` | Header: links to vendor ledger entry, tracks total/remaining |
| Table | 50201 | `Vendor Payment Schedule Line` | Installment: amount, due date, status, payment method |
| Enum | 50200 | `VPS Payment Method` | Bank Transfer, Cheque, Direct Debit (extensible) |
| Enum | 50201 | `VPS Line Status` | Draft, Pending Approval, Approved, Posted, Cancelled |
| Interface | — | `IVPSPaymentMethod` | Contract: `GetJournalTemplate()`, `ValidateInstallment()` |
| Codeunit | 50200 | `VPS Bank Transfer` | Implements `IVPSPaymentMethod` |
| Codeunit | 50201 | `VPS Cheque` | Implements `IVPSPaymentMethod` |
| Codeunit | 50202 | `VPS Direct Debit` | Implements `IVPSPaymentMethod` |
| Codeunit | 50210 | `VPS Management` | Core logic: create schedule, validate, post installments |
| Codeunit | 50211 | `VPS Approval` | Approval gate: check threshold, send approval request |
| Codeunit | 50212 | `VPS Telemetry` | All `Session.LogMessage` calls centralised here |
| Page | 50200 | `Vendor Payment Schedule` | Card page for the schedule header |
| Page | 50201 | `Vendor Payment Schedule Lines` | ListPart showing installments |
| Page | 50202 | `Vendor Payment Schedules` | List of all schedules (linked from Vendor card) |
| Codeunit | 50290 | `VPS Tests` | AL test codeunit |

---

## 14. Knowledge Base References

All patterns exercised in this spec:

| Pattern | Source Article |
|---------|---------------|
| Interface + Enum dispatch | `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` |
| ErrorInfo error collection | `AL_ERROR_COLLECTION_PATTERN.md` |
| ErrorInfo BC27+ format | `AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md` |
| Validate-before-transaction | `VALIDATION_BEFORE_TRANSACTION_PATTERN.md` |
| SetLoadFields / SetBaseLoadFields | `AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md` |
| Database locking / FindSet(true) | `AL_LOCKING_PATTERNS.md` |
| Session.LogMessage telemetry | `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` |
| Test handler functions | `AL_TEST_HANDLER_FUNCTIONS_PATTERN.md` |
| Test patterns from Microsoft | `AL_TEST_PATTERNS_FROM_MICROSOFT.md` |
| Clean code checklist | `AL_CLEAN_CODE_CHECKLIST.md` |
| Object types reference | `AL_OBJECT_TYPES_REFERENCE.md` |
