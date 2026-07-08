# AL Performance: Read Scale-Out with DataAccessIntent

**Category**: Pattern
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, DataAccessIntent, ReadOnly, Read Scale-Out, Replica, Query, Report, API Page, Performance

______________________________________________________________________

## Overview

`DataAccessIntent = ReadOnly` routes a query, report, or API page to a read replica database, offloading analytics and export workloads from the primary transaction database. This is a single-property change that can dramatically reduce primary DB load for reporting scenarios.

## Problem Statement

### What Problem Does This Solve?

Reporting queries, Power BI data feeds, and analytics run against the primary transaction database, competing with live posting and UI operations for database resources. The result is bidirectional degradation — reporting slows posting, and posting slows reports.

### When Does This Problem Occur?

- Heavy read workloads such as Power BI reports pulling large aggregations
- OData analytics feeds consumed by external tools
- Large data export reports that process thousands of records
- Any long-running query that runs during business hours when posting is active

### Impact

Reporting contention slows live transactions. Posting contention produces slow or timed-out reports. Under concurrent load, both workloads degrade simultaneously. Routing analytics to a read replica eliminates this contention entirely.

## Solution

### Approach

Add `DataAccessIntent = ReadOnly` to query, report, or API page objects that perform only read operations. No other code change is required — the platform routes the SQL to the read replica automatically.

### Implementation Steps

**Supported object types**

`DataAccessIntent = ReadOnly` is supported on:

- `query` objects
- `report` objects
- API pages (`PageType = API`)

It is NOT supported on: regular Card/List pages, codeunits, or xmlports.

**Operational constraint**

Any write attempt (`Insert`, `Modify`, `Delete`) inside a `ReadOnly` object throws a runtime error. Do not use `DataAccessIntent = ReadOnly` on objects that also write.

### Key Points

- Read replicas have a small replication lag (typically seconds) — do not use for real-time transactional data
- `ReadOnly` routing only works when the BC environment has read scale-out enabled. In cloud SaaS this is always available; on-premises depends on the SQL Server read replica setup
- For regular API pages that both read and write: do NOT set `DataAccessIntent = ReadOnly`
- Combining `DataAccessIntent = ReadOnly` with `SetLoadFields` on the source table eliminates both the companion table JOIN cost and unnecessary column fetches

## Examples

**Query with ReadOnly**

```al
query 50100 "Sales Analytics"
{
    QueryType = Normal;
    DataAccessIntent = ReadOnly;      // Routes to read replica
    UsageCategory = ReportsAndAnalysis;

    elements
    {
        dataitem(SalesHeader; "Sales Header")
        {
            column(No; "No.") {}
            column(CustomerNo; "Sell-to Customer No.") {}
            dataitem(SalesLine; "Sales Line")
            {
                DataItemLink = "Document No." = SalesHeader."No.";
                SqlJoinType = InnerJoin;
                column(Amount; Amount) {}
            }
        }
    }
}
```

**Report with ReadOnly**

```al
report 50200 "Sales Export"
{
    DataAccessIntent = ReadOnly;
    DefaultRenderingLayout = ExcelLayout;
    // ... dataset and rendering sections
}
```

**API Page with ReadOnly**

```al
page 50300 "Sales Order Read API"
{
    PageType = API;
    DataAccessIntent = ReadOnly;
    APIPublisher = 'mycompany';
    APIGroup = 'analytics';
    APIVersion = 'v1.0';
    EntityName = 'salesOrder';
    EntitySetName = 'salesOrders';
    SourceTable = "Sales Header";

    trigger OnOpenPage()
    begin
        // Also set isolation level for read-only API pages
        CurrPage.ReadIsolation := IsolationLevel::ReadCommitted;
    end;
}
```

## Use Cases

- Power BI data source queries pulling large aggregations or nightly exports
- OData feeds consumed by analytics tools such as Excel or Fabric
- Data export reports that process thousands of records during business hours
- Any query or report where replication lag of a few seconds is acceptable

Do not use:

- On transactional API pages used for posting or creating records
- On pages where users interact and need to see real-time posted data
- When the data must reflect the absolute latest committed state (such as credit check at posting time)

## Related Knowledge

- `AL_QUERY_OBJECT_GUIDE.md` — full query object patterns and SQL join types
- `AL_API_PAGE_BEST_PRACTICES.md` — API page design including ReadOnly vs read-write pages
- `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` — combining ReadOnly with SetLoadFields to eliminate companion table JOIN
- `AL_OBJECT_TYPES_REFERENCE.md` — DataAccessIntent property in query and report object syntax

## References

- Microsoft Learn: "DataAccessIntent Property" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-dataaccessintent-property
- Microsoft Learn: "Read Scale-Out" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/database-read-scale-out
