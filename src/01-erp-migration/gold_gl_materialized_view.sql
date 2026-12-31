-- Databricks SQL Lakeflow Materialized View
-- ============================================================================
-- Case Study 1: Legacy ERP to Databricks Lakehouse Modernization
-- File: src/01-erp-migration/gold_gl_materialized_view.sql
-- Purpose: Replaces legacy multi-join GL views, CONNECT BY hierarchies, and
--          procedural PL/SQL functions with pure Databricks SQL & Unity Catalog.
-- ============================================================================

-- 1. Unity Catalog SQL UDF replacing legacy PL/SQL currency/net-amount logic
CREATE OR REPLACE FUNCTION enterprise_finance.gold.calc_net_ledger_amount(
    accounted_dr DECIMAL(18, 2),
    accounted_cr DECIMAL(18, 2)
)
RETURNS DECIMAL(18, 2)
COMMENT 'Calculates net General Ledger balance (Debit minus Credit) with null safety.'
RETURN COALESCE(accounted_dr, 0.00) - COALESCE(accounted_cr, 0.00);

-- 2. Gold Lakeflow Materialized View (Incremental 15-minute refresh)
CREATE OR REPLACE MATERIALIZED VIEW enterprise_finance.gold.mv_gl_journal_detail
SCHEDULE EVERY 15 MINUTES
COMMENT 'Certified Gold General Ledger journal detail with flattened flexfields and roll-up hierarchies.'
AS
WITH RECURSIVE cost_center_hierarchy AS (
    -- Anchor member: top-level corporate cost centers
    SELECT
        cost_center_id,
        parent_cost_center_id,
        department_name,
        region,
        1 AS hierarchy_level,
        CAST(department_name AS STRING) AS hierarchy_path
    FROM enterprise_finance.silver.dim_cost_centers
    WHERE parent_cost_center_id IS NULL

    UNION ALL

    -- Recursive member: traverse child cost centers (replaces Oracle CONNECT BY)
    SELECT
        child.cost_center_id,
        child.parent_cost_center_id,
        child.department_name,
        child.region,
        parent.hierarchy_level + 1 AS hierarchy_level,
        CONCAT(parent.hierarchy_path, ' > ', child.department_name) AS hierarchy_path
    FROM enterprise_finance.silver.dim_cost_centers AS child
    INNER JOIN cost_center_hierarchy AS parent
        ON child.parent_cost_center_id = parent.cost_center_id
)
SELECT
    jh.journal_id,
    jh.ledger_id,
    jh.period_name,
    jh.posted_date,
    jl.line_number,
    -- Pre-flattened accounting key flexfield segments
    CONCAT_WS('-', cc.company_code, cc.cost_center_id, cc.natural_account) AS accounting_flexfield,
    cc.company_code,
    cc.natural_account,
    cc.account_description,
    cch.department_name,
    cch.region,
    cch.hierarchy_level,
    cch.hierarchy_path,
    COALESCE(jl.accounted_dr, 0.00) AS accounted_dr,
    COALESCE(jl.accounted_cr, 0.00) AS accounted_cr,
    enterprise_finance.gold.calc_net_ledger_amount(jl.accounted_dr, jl.accounted_cr) AS net_amount
FROM enterprise_finance.silver.gl_je_headers AS jh
INNER JOIN enterprise_finance.silver.gl_je_lines AS jl
    ON jh.journal_id = jl.journal_id
LEFT JOIN enterprise_finance.silver.gl_code_combinations AS cc
    ON jl.code_combination_id = cc.code_combination_id
LEFT JOIN cost_center_hierarchy AS cch
    ON cc.cost_center_id = cch.cost_center_id
WHERE jh.status = 'POSTED';
