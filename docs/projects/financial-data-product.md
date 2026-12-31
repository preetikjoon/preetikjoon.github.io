---
title: Financial Analytics Data Product
hide:
  - navigation
  - toc
---

<div class="hero" markdown="0">
  <p class="eyebrow">Product ownership &amp; governance</p>
  <h1>Financial Analytics Data Product</h1>
  <p class="pitch">A certified, self-service data product for finance teams.</p>
  <div class="actions">
    <a class="primary" href="../">← All case studies</a>
    <a href="../enterprise-rag-assistant/">Next: Knowledge Assistant →</a>
  </div>
</div>

**Role:** Technical Product Owner & Data Governance Lead  
**Tech Stack:** Databricks Unity Catalog, Databricks SQL, Delta Lake, Python, AI/BI Dashboards  

## Executive Summary & Business Problem

Financial Planning & Analysis (FP&A) and regional controllers relied on fragmented Excel extracts and duplicated database views to track departmental spend against budget. Because sensitive cost-center and payroll attributes were embedded in raw tables, data engineering had to manually maintain dozens of regional view copies—creating a 3-week bottleneck whenever a new business metric was requested.

- Product Vision: Deliver a single, certified, self-service Enterprise Financial Data Product in Databricks where analysts query one governed semantic layer while Unity Catalog dynamically enforces regional and role-based access.
- Primary Personas: Corporate Controllers, Regional FP&A Analysts, and Executive Budget Owners.

## Product Discovery & Prioritized Backlog (PO Lens)

During stakeholder discovery workshops, I mapped pain points across finance and security teams and scoped a three-phase Agile release plan:

| Priority | Epic / Capability | User Story | Acceptance Criteria |
| --- | --- | --- | --- |
| P0 (MVP) | Certified Gold Spend Star Schema | As an FP&A Analyst, I need standardized actual-vs-budget tables with conformed cost-center hierarchies so all regional teams report identical numbers. | Gold fact/dimension tables documented in Unity Catalog with business definitions and automated freshness checks. |
| P0 (MVP) | Dynamic Row & Column Security | As a Compliance Lead, I need regional managers restricted to their own region's rows and non-HR users masked from sensitive salary columns without maintaining separate views. | Unity Catalog row-filter and column-masking UDFs verified against test roles with zero unauthorized leakage. |
| P1 | Self-Service Semantic Metric Layer | As a Business User, I need pre-defined KPI calculations (Variance %, YTD Burn Rate) so I can build dashboards without writing complex window functions. | Standardized Databricks SQL views and certified dashboard templates deployed with < 5s query response. |
| P2 | Automated Data Quality SLA Alerts | As a Product Owner, I need automated alerts if daily ERP ledger loads fail or drift so finance teams never make decisions on stale data. | Automated expectations halt downstream promotion and notify Slack/Teams within 5 minutes of anomaly detection. |

## Key Product & Architectural Trade-Offs

- Dynamic Unity Catalog Policies vs. Separate Regional Views: Rejected the legacy pattern of cloning views per region. Implementing attribute-based row filters and column masks in Unity Catalog eliminated 85% of view maintenance overhead while satisfying strict audit requirements.
- Curated Data Product Contracts vs. Ad-Hoc Lake Access: Restricted direct analyst access to Bronze/Silver layers and exposed only versioned Gold tables with explicit schema contracts, preventing downstream dashboard breakage during upstream ERP schema changes.

## Data Product & Governance Architecture

```mermaid
flowchart TD
    A[(Silver: Cleansed Ledger & Cost Centers)] --> B[Quality & Schema Contract Checks]
    B -->|Pass| C[(Gold: Certified Financial Data Product)]
    B -->|Fail| D[Quarantine & PO/Engineering Alert]
    C --> E{Unity Catalog Policy Engine}
    E -->|Row Filter: Region = User_Region| F[Regional FP&A Analyst]
    E -->|Column Mask: Hide Sensitive Comp| G[Department Manager]
    E -->|Full Unmasked Access| H[Corporate Controller]
```

## Measurable Business & Product Outcomes

- Time-to-Insight: Reduced new financial metric delivery from 3 weeks to 2 days by eliminating duplicate view engineering.
- Governance Efficiency: Consolidated 40+ legacy regional views into 4 certified Gold tables governed by Unity Catalog policies.
- Self-Service Adoption: Achieved 90%+ weekly active adoption across FP&A analysts within 60 days of launch, cutting ad-hoc SQL ticket requests to data engineering by 65%.
