# ERP ↔ Application Data Sync Architecture Pattern

## Context

Any application (back-office, mobile, kiosk, e-commerce) that integrates with an ERP system
(Business Central, SAP, Dynamics AX, etc.) needs a reliable, two-directional sync strategy.
This pattern defines the canonical architecture used in production retail integrations.

## Three-Tier Model

```
ERP (source of truth)
    ↕  scheduled pull + event-driven push
Application (middle tier — back-office, BOS, etc.)
    ↕  local API
Terminal / POS / Mobile (edge)
```

- **ERP** owns all enterprise master data and accounting records
- **Application** caches ERP data locally for offline operation and enriches with local state
- **Terminal** reads from Application only — never talks directly to ERP

## Direction Rules

| Direction         | Trigger                             | Transport                 | Use for                                             |
| ----------------- | ----------------------------------- | ------------------------- | --------------------------------------------------- |
| ERP → Application | Scheduled cron (e.g., every 15 min) | ERP OData/REST GET        | Master data: items, customers, pricing, inventory   |
| Application → ERP | Event-driven (on transaction close) | ERP OData/REST POST/PATCH | Transactions: invoices, payments, stock adjustments |

**Why scheduled pull for ERP→App**: ERP master data changes infrequently; polling is simpler
than webhooks and avoids ERP webhook infrastructure requirements.

**Why event-driven push for App→ERP**: Transactions must reach ERP promptly for accounting;
polling would introduce delay and require change-detection logic.

## Idempotency (CRITICAL)

Every outbound transaction must carry an **idempotency key** — a stable UUID generated
when the transaction is first created, NOT an auto-increment ID.

```python
# ✅ Correct — UUID generated at creation, survives retries
sale.idempotency_key = str(uuid.uuid4())  # set once, never changes

# ❌ Wrong — auto-increment ID changes on re-insert or differs per environment
sale.id  # do NOT use as ERP external reference
```

On the ERP side, store the Application's idempotency key in an "External Document No." or
equivalent field. Use it to detect and reject duplicate pushes.

## Sync Status Lifecycle

Add a `sync_status` column to every outbound model:

```
not_applicable  →  (record type never synced to ERP)
PENDING_SYNC    →  ready to push, not yet sent
SYNCED          →  ERP confirmed receipt (HTTP 200/201)
SYNC_FAILED     →  push attempted, ERP returned error
```

State machine:

```
[created]
    → PENDING_SYNC      (when transaction closes / ready for push)
    → SYNCED            (ERP confirmed)
    → SYNC_FAILED       (ERP rejected or network error)
    → PENDING_SYNC      (retry after SYNC_FAILED)
```

```python
class SyncStatus(str, Enum):
    NOT_APPLICABLE = "not_applicable"
    PENDING = "PENDING_SYNC"
    SYNCED = "SYNCED"
    FAILED = "SYNC_FAILED"
```

## What Stays in ERP vs Application

| Data                           | Owner                          | Notes                                       |
| ------------------------------ | ------------------------------ | ------------------------------------------- |
| Chart of accounts, G/L entries | ERP only                       | Never replicate to App                      |
| Customer master                | ERP (master), App (read cache) | App creates new customers → push to ERP     |
| Items / products               | ERP (master)                   | App reads only                              |
| Inventory levels               | ERP (master)                   | App pulls snapshot; adjustments pushed back |
| Sales invoices                 | App creates → ERP owns         | Push on EOD or on finalise                  |
| Payment records                | App creates → ERP owns         | Inline with invoice push                    |
| Loyalty / gift cards           | App owns                       | ERP may receive summary only                |

## ERP Authentication Patterns

| Environment     | Auth Method                                           |
| --------------- | ----------------------------------------------------- |
| BC Cloud (SaaS) | OAuth2 client credentials (Azure AD app registration) |
| BC On-Premises  | Basic Auth (service account) or OAuth2 ADFS           |
| SAP / generic   | Vary — check API documentation                        |

Always store credentials in environment variables or a secrets manager — never in code or config files.

## Common Failure Modes & Mitigations

| Failure                             | Mitigation                                                    |
| ----------------------------------- | ------------------------------------------------------------- |
| ERP down during push                | Mark `SYNC_FAILED`; retry queue with exponential backoff      |
| Duplicate push (network retry)      | Idempotency key — ERP deduplicates on External Doc No.        |
| ERP rejects with validation error   | Log full response body; alert ops; do NOT silently discard    |
| Stale master data cache             | Pull frequency + `last_synced_at` timestamp per entity type   |
| App-created customer not in ERP yet | Push customer first; await ERP No.; then push related invoice |

## Model Gaps to Check Before Building

Before implementing sync for any entity, verify:

- [ ] Does the Application model have `sync_status` + `synced_at` fields?
- [ ] Does the Application model have a stable `idempotency_key` (UUID)?
- [ ] Does the ERP endpoint exist and accept the payload format?
- [ ] Is the ERP table number / API entity name confirmed from source?
- [ ] Are reason codes / enum values aligned between App and ERP?

## Anti-Patterns

| ❌ Wrong                                  | ✅ Correct                                         |
| ----------------------------------------- | -------------------------------------------------- |
| Use auto-increment PK as ERP external ref | Use UUID idempotency key                           |
| Push all data in one batch at EOD         | Event-driven push on transaction close             |
| Pull all ERP data every minute            | Scheduled pull at appropriate frequency per entity |
| Silently drop SYNC_FAILED records         | Alert + retry queue                                |
| App writes directly to ERP G/L tables     | Use ERP's document API; let ERP post G/L           |
| Hard-code ERP credentials in config       | Environment variables / secrets manager            |
