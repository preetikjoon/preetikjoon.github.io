---
title: ERP to Databricks Lakehouse
hide:
  - navigation
  - toc
---

<div class="hero" markdown="0">
  <p class="eyebrow">Architecture &amp; engineering</p>
  <h1>ERP to Databricks Lakehouse</h1>
  <p class="pitch">Moving financial and procurement reporting from legacy ERP views to governed Medallion pipelines.</p>
  <div class="actions">
    <a class="primary" href="../">← All case studies</a>
    <a href="../financial-data-product/">Next: Financial Data Product →</a>
    <a href="https://github.com/preetikjoon/preetikjoon.github.io/tree/main/src/01-erp-migration">View code</a>
  </div>
</div>

**Role:** Technical Product Owner & Lead Data Architect  
**Tech Stack:** Databricks SQL, PySpark, Unity Catalog, Lakeflow Materialized Views, Python, CDC Replication  

## Executive Summary & Business Problem

Enterprise financial and procurement reporting relied on hundreds of tightly coupled legacy ERP semantic views and procedural PL/SQL packages. Because business logic was buried inside multi-layered database views and session-dependent security functions, downstream analytics suffered from 4–6 hour batch delays, brittle view dependencies, and high legacy database compute costs.

- Product & Architectural Goal: Migrate critical General Ledger (GL) and procurement reporting workloads into a governed Databricks Lakehouse using a Bronze/Silver/Gold Medallion architecture—delivering sub-10-second dashboard performance with 100% financial balance reconciliation.
- Target Personas: Corporate Controllers, Financial Analysts, Procurement Leads, and BI Developers.

## Product Requirements & Prioritized Backlog (PO Lens)

To avoid a risky "big-bang" cutover, I partnered with finance stakeholders and data engineers to slice the migration into four verifiable Agile deliverables:

| Priority | Epic / Capability | User Story | Acceptance Criteria |
| --- | --- | --- | --- |
| P0 (MVP) | Automated DDL & Dependency Discovery | As a Solutions Architect, I need to parse base table and procedural package dependencies from legacy SQL DDL so we sequence table ingestion and flag custom logic automatically. | Python parser processes 100% of target view DDLs, outputs a topological dependency graph, and flags procedural calls for refactoring. |
| P0 (MVP) | Governed Bronze & Silver Ingestion | As a Data Engineer, I need ERP tables replicated via CDC into Bronze and standardized in Silver with schema enforcement and deduplication so downstream models have a single source of truth. | Automated Delta Lake ingestion runs on schedule with zero duplicate primary keys and full audit timestamps. |
| P1 | Flattened Gold Semantic Layer | As a Financial Analyst, I need pre-joined accounting flexfields and cost-center hierarchies in Gold so GL reports load in under 10 seconds without complex multi-table joins. | Recursive CTEs and Lakeflow Materialized Views replace legacy views; p95 dashboard query latency is < 8 seconds. |
| P1 | Unity Catalog Security & UDF Migration | As a Compliance Lead, I need legacy session-based ledger security replaced with centralized Unity Catalog row filters and SQL UDFs so access policies are auditable. | Row-level security verified across regional test roles; zero unauthorized ledger visibility. |
| P2 | Automated Balance Reconciliation | As a Technical Product Owner, I need automated debit/credit variance checks between legacy ERP totals and Databricks Gold tables before signing off on production cutover. | PySpark reconciliation job validates period-end balances within $0.00 tolerance and logs sign-off evidence. |

## System Architecture (Solutions Architect Lens)

```mermaid
flowchart TD
    A[Legacy ERP Tables & Views] -->|CDC Replication| B[(Bronze: Raw Delta Tables)]
    B -->|Deduplication & Type Casting| C[(Silver: Cleansed GL & Dimensions)]
    C -->|Flattened Flexfields & Recursive CTEs| D[(Gold: Lakeflow Materialized Views)]
    D -->|Unity Catalog Row Filters & SQL UDFs| E[BI Dashboards & AI/BI Genie]
    F[Python DDL Dependency Parser] -.->|Maps Lineage & Packages| D
    G[PySpark Reconciliation Harness] -.->|Validates $0.00 Variance| D
```

## How Legacy ERP Patterns Were Refactored into Databricks

1. Procedural Packages → Unity Catalog SQL UDFs: Decomposed legacy package functions (such as ledger access checks and currency conversions) into deterministic, version-controlled Unity Catalog SQL UDFs.
2. Hierarchical CONNECT BY Queries → Recursive CTEs: Converted legacy organizational and account roll-up hierarchies into standard ANSI SQL recursive Common Table Expressions (WITH RECURSIVE) materialized in Gold.
3. Multi-Join Accounting Flexfields → Pre-Flattened Dimension: Materialized accounting segment combinations once in the Silver/Gold dimension layer rather than recomputing string concatenations at query time.
4. Session Context Security → Attribute-Based Row Filters: Replaced proprietary session-variable filters with dynamic Unity Catalog row-filter policies tied to enterprise identity groups.

## Key Architectural & Product Trade-Offs

| Decision Area | Options Evaluated | Final Choice & Rationale |
| --- | --- | --- |
| Refresh Cadence | Continuous Structured Streaming vs. Scheduled Lakeflow Materialized Views | Lakeflow Materialized Views (15-min schedule): Finance SLAs required 15-minute freshness, not sub-second latency. Scheduled incremental refreshes cut SQL Warehouse DBU spend by ~40%. |
| Transformation Language | Mixed PySpark Notebooks vs. Pure Databricks SQL | Pure Databricks SQL in Gold: Standardizing Gold transformations in pure SQL allowed existing enterprise BI/SQL analysts to maintain business rules without Spark engineering overhead. |
| Migration Execution | 100% Manual Rewrite vs. Python-Assisted Transpilation & Parsing | Python Metadata & DDL Parser: Building a lightweight Python dependency parser accelerated lineage discovery and eliminated missed table dependencies during sprint planning. |

## Measurable Business & Technical Outcomes

- Query Performance: Cut average General Ledger detail report execution time from 12 minutes to 6.5 seconds (>98% latency reduction).
- Delivery Velocity: Automated dependency extraction and standardized SQL refactoring patterns reduced per-view migration effort by 55%.
- Cost Optimization: Eliminated redundant intermediate staging tables and reduced compute consumption by ~40% compared to always-on streaming pipelines.
- Audit & Governance Readiness: Consolidated scattered database-level permissions into Unity Catalog with automated lineage and $0.00 variance reconciliation reports.
