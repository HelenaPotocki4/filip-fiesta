# AL Query Object Guide

**Category**: Other
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, Query, OData, DataItemLink, SqlJoinType, DataAccessIntent, NCCI, SIFT, Performance, FlowField

______________________________________________________________________

## Overview

Query objects provide direct SQL-level joins across multiple tables, aggregate data, and can be exposed as OData endpoints or used for analytics. They are more performant than multi-table record loops for reporting scenarios and support read scale-out.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Report datasets and list pages with nested record loops perform poorly on large data sets. FlowFields on virtual tables (like Customer Balance) are expensive when calculated per row. Developers use nested AL record iteration when a query join would execute as a single efficient SQL statement.

### When Does This Problem Occur?

Any multi-table data aggregation, reporting, or analytics scenario. Typical examples include sales order line detail reports, customer balance summaries, inventory aging analysis, and Power BI data feeds.

### Impact

- Slow report generation on large datasets — nested loops execute one SQL query per parent record
- High database load from repeated per-row FlowField calculations in reports
- Session timeouts on large data sets when record iteration is used instead of SQL aggregation
- Primary database contention when analytics queries compete with posting operations

______________________________________________________________________

## Solution

### Approach

Use query objects for multi-table joins and aggregations. Set `DataAccessIntent = ReadOnly` on all analytics queries to route them to the read replica. Use `SqlJoinType` to control join semantics. Avoid FlowField columns in queries — use direct data item links to ledger tables instead.

### Implementation Steps

1. **Choose the query type** — `Normal` for UI/BC display; `API` for OData endpoint
1. **Set `DataAccessIntent = ReadOnly`** for all analytics queries
1. **Define data items** with `DataItemLink` and `SqlJoinType`
1. **Add aggregation** using `Method = Sum|Count|Min|Max|Average` on columns
1. **Avoid FlowField columns** — join to ledger tables directly instead

### Key Points

- `DataAccessIntent = ReadOnly` on a query routes to read replica — use for all analytics queries
- `UsageCategory = ReportsAndAnalysis` makes a Normal query searchable in Tell Me (BC23+)
- Query results are read-only — cannot be modified or have triggers fired on them via AL
- Each FlowField column in a query generates a SQL subquery per row — use direct joins instead
- `Method = Sum` on a column activates SQL `GROUP BY` + aggregation — no AL iteration needed

______________________________________________________________________

## Examples

### Example 1: Complete Query Structure with Aggregation

**Context**: A sales line detail query that joins Sales Header and Sales Line, filters on open orders, and sums the line amounts.

```al
query 50100 "Sales Line Detail"
{
    QueryType = Normal;
    DataAccessIntent = ReadOnly;            // Routes to read replica
    UsageCategory = ReportsAndAnalysis;     // v23+ — makes it searchable in Tell Me
    Caption = 'Sales Line Detail';

    elements
    {
        dataitem(SalesHeader; "Sales Header")
        {
            // Filter on the outer dataitem
            DataItemTableFilter = Status = const(Open);

            column(DocumentNo; "No.") { Caption = 'Document No.'; }
            column(CustomerNo; "Sell-to Customer No.") { }
            column(OrderDate; "Order Date") { }

            dataitem(SalesLine; "Sales Line")
            {
                // Multi-field link to parent
                DataItemLink =
                    "Document Type" = SalesHeader."Document Type",
                    "Document No." = SalesHeader."No.";
                SqlJoinType = InnerJoin;        // Only matching rows

                column(ItemNo; "No.") { Caption = 'Item No.'; }
                column(Description; Description) { }
                column(Quantity; Quantity) { }
                column(UnitPrice; "Unit Price") { }

                // Aggregation — SUM on a column
                column(LineAmount; "Line Amount")
                {
                    Method = Sum;               // Sum|Count|Min|Max|Average
                }
            }
        }
    }
}
```

**Explanation**: The outer `dataitem` on Sales Header filters to open orders only. The inner `dataitem` on Sales Line uses a multi-field `DataItemLink` matching both document type and number. `Method = Sum` on `LineAmount` activates SQL `GROUP BY` — the database aggregates the amounts, not AL code.

### Example 2: API Query (OData Endpoint)

**Context**: Exposing a customer summary as an OData endpoint for Power BI consumption.

```al
query 50200 "Customer API"
{
    QueryType = API;
    APIPublisher = 'mycompany';
    APIGroup = 'analytics';
    APIVersion = 'v1.0';
    EntityName = 'customerSummary';
    EntitySetName = 'customerSummaries';
    DataAccessIntent = ReadOnly;

    elements
    {
        dataitem(Customer; Customer)
        {
            column(No; "No.") { }
            column(Name; Name) { }
            column(BalanceLCY; "Balance (LCY)") { }
        }
    }
}
```

**Explanation**: `QueryType = API` exposes the query as an OData v4 endpoint following the same naming conventions as API pages. The combination with `DataAccessIntent = ReadOnly` makes this ideal for Power BI — all reads go to the replica and do not compete with transactional work on the primary database.

### Example 3: SqlJoinType Values

**Context**: Reference for all available join types when linking data items.

```al
SqlJoinType = InnerJoin;        // Only rows with matches on both sides (default)
SqlJoinType = LeftOuterJoin;    // All rows from left + matched rows from right (nulls on right if no match)
SqlJoinType = RightOuterJoin;   // Reverse of LeftOuterJoin
SqlJoinType = FullOuterJoin;    // All rows from both sides with nulls where no match
SqlJoinType = CrossJoin;        // Cartesian product — all combinations
```

**Explanation**: `InnerJoin` is the default and most common — use when only matched records from both sides are needed. `LeftOuterJoin` is used when all parent records must appear even if there are no matching child records (e.g., customers with zero orders).

### Example 4: Avoiding FlowFields in Queries — Use Direct Join Instead

**Context**: Getting customer balances in a query without using the Balance (LCY) FlowField.

```al
// BAD — FlowField column generates a subquery per row
// column(Balance; "Balance (LCY)")
// {
//     // "Balance (LCY)" is a FlowField on Customer
//     // Generates: SELECT ..., (SELECT SUM(Amount) FROM Cust. Ledger WHERE ...) FROM Customer
//     // One subquery per customer row — very expensive on large tables
// }

// GOOD — direct join to the ledger table; single SQL JOIN + GROUP BY
query 50300 "Customer Balance Query"
{
    QueryType = Normal;
    DataAccessIntent = ReadOnly;

    elements
    {
        dataitem(Customer; Customer)
        {
            column(No; "No.") { }
            column(Name; Name) { }

            dataitem(CustLedger; "Cust. Ledger Entry")
            {
                DataItemLink = "Customer No." = Customer."No.";
                SqlJoinType = LeftOuterJoin;

                column(Balance; Amount) { Method = Sum; }
            }
        }
    }
}
```

**Explanation**: The FlowField approach generates one correlated subquery per customer row. The direct join approach generates a single SQL `JOIN` with `GROUP BY`, which the database engine optimizes with indexes. On a table with 50,000 customers, the difference is the order of thousands of SQL queries vs one.

### Example 5: NCCI (Non-Clustered Columnstore Index) for Analytics

**Context**: Optimizing a large fact table for SUM/COUNT analytics without SIFT overhead.

```al
// Table property (BC 2021 wave 2+)
table 50100 "My Analytics Table"
{
    ColumnStoreIndex = "Posting Date", "Amount", "Customer No.";
    // No pre-defined SIFT needed — NCCI handles SUM/COUNT aggregations
    // Ideal for G/L Entry analytics, large fact tables
}
```

**Explanation**: NCCI uses columnstore compression and is optimized for aggregation queries. Unlike SIFT (which pre-computes and stores sums in index tables, adding write overhead), NCCI has minimal write overhead and is updated asynchronously.

______________________________________________________________________

## Query vs SetLoadFields Performance Trade-off

| Scenario                                    | Prefer                  | Reason                                                 |
| ------------------------------------------- | ----------------------- | ------------------------------------------------------ |
| Complex multi-table joins                   | Query                   | SQL JOIN is more efficient than nested AL record loops |
| Single-table lookup, repeated access        | SetLoadFields on Record | Server-side primary key cache; cache hits avoid SQL    |
| Aggregations (SUM, COUNT)                   | Query                   | Native SQL aggregation — no AL iteration               |
| Record with business logic (Validate, etc.) | Record API              | Cannot use triggers/validation on query results        |
| Power BI data source                        | Query + ReadOnly        | Read replica offloads primary DB                       |

______________________________________________________________________

## NCCI vs SIFT Comparison

| Characteristic                 | SIFT                                     | NCCI                           |
| ------------------------------ | ---------------------------------------- | ------------------------------ |
| Write overhead                 | High (updates sum index)                 | Low (asynchronous)             |
| Read performance (aggregation) | Very fast (pre-computed)                 | Fast (columnstore compression) |
| Flexibility                    | Limited to predefined combinations       | Any column combination         |
| BC version required            | All versions                             | BC 2021 wave 2+                |
| Use case                       | High-frequency read with predefined keys | Large analytical fact tables   |

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Use query for multi-table joins in reports, aggregation dashboards, OData analytics feeds
- Use `DataAccessIntent = ReadOnly` on all analytics queries — always routes to replica
- Use `UsageCategory = ReportsAndAnalysis` to make queries discoverable via Tell Me in BC23+
- Use NCCI on large fact tables (G/L Entry, Item Ledger Entry) where SUM/COUNT performance is critical
- Use `LeftOuterJoin` when parent records must appear even with no matching children

### When NOT to Apply This Knowledge

- Don't use query when you need to call AL procedures or trigger `OnValidate` on results — query results are read-only
- Don't include FlowField columns in queries — use direct data item joins to ledger tables instead
- Don't use `CrossJoin` without an explicit filter — it produces a cartesian product that is almost never what is intended
- Don't use SetLoadFields as a replacement for queries on multi-table join scenarios — nested record loops are always slower

______________________________________________________________________

## Related Knowledge

- `AL_PERFORMANCE_READ_SCALEOUT.md` — DataAccessIntent = ReadOnly routing and read replica behavior
- `AL_API_PAGE_BEST_PRACTICES.md` — API pages vs API queries for external access patterns
- `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` — SetLoadFields vs query for base table reads; companion table JOIN cost

______________________________________________________________________

## References

- Microsoft Learn: "Query Object" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-query-object
- Microsoft Learn: "SIFT and Query Performance" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-sift-technology
- Microsoft Learn: "Columnstore Index" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-table-object#columnstore-indexes
