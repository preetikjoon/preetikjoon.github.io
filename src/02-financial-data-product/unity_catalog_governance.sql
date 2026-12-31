-- Unity Catalog row filters & column masking
-- 1. Row-Level Security Function: Restrict regional analysts to their assigned region
CREATE OR REPLACE FUNCTION enterprise_finance.security.region_row_filter(row_region STRING)
RETURNS BOOLEAN
RETURN
  is_account_group_member('corporate_controllers')
  OR (is_account_group_member('na_fpa_analysts') AND row_region = 'North America')
  OR (is_account_group_member('emea_fpa_analysts') AND row_region = 'EMEA');

-- Apply Row Filter to the Certified Gold Financial Table
ALTER TABLE enterprise_finance.gold.fact_departmental_spend
SET ROW FILTER enterprise_finance.security.region_row_filter ON (region);

-- 2. Column Masking Function: Mask sensitive compensation figures for non-HR/Controller roles
CREATE OR REPLACE FUNCTION enterprise_finance.security.mask_compensation(comp_amount DECIMAL(18,2))
RETURNS DECIMAL(18,2)
RETURN
  CASE
    WHEN is_account_group_member('corporate_controllers') OR is_account_group_member('hr_finance_admins')
      THEN comp_amount
    ELSE NULL
  END;

-- Apply Column Mask to Sensitive Spend Column
ALTER TABLE enterprise_finance.gold.fact_departmental_spend
ALTER COLUMN payroll_expense_amt SET MASK enterprise_finance.security.mask_compensation;
