# PySpark balance reconciliation check
"""
Case Study 1: Legacy ERP to Databricks Lakehouse Modernization
File: src/01-erp-migration/reconcile_balances.py
Purpose: Automated PySpark reconciliation harness comparing legacy ERP extract totals
         against Databricks Gold materialized view totals prior to production cutover.
"""

from decimal import Decimal
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


def build_reconciliation_report(
    legacy_df: DataFrame,
    databricks_gold_df: DataFrame,
    tolerance: Decimal = Decimal("0.00"),
) -> DataFrame:
    """
    Aggregates debit, credit, and net balances by ledger and accounting period,
    returning row-level variance and pass/fail audit status.
    """
    legacy_agg = legacy_df.groupBy("ledger_id", "period_name").agg(
        F.count("*").alias("legacy_row_count"),
        F.round(F.sum(F.coalesce(F.col("accounted_dr"), F.lit(0))), 2).alias("legacy_dr"),
        F.round(F.sum(F.coalesce(F.col("accounted_cr"), F.lit(0))), 2).alias("legacy_cr"),
    )

    gold_agg = databricks_gold_df.groupBy("ledger_id", "period_name").agg(
        F.count("*").alias("gold_row_count"),
        F.round(F.sum(F.coalesce(F.col("accounted_dr"), F.lit(0))), 2).alias("gold_dr"),
        F.round(F.sum(F.coalesce(F.col("accounted_cr"), F.lit(0))), 2).alias("gold_cr"),
    )

    reconciled = (
        legacy_agg.join(gold_agg, on=["ledger_id", "period_name"], how="full_outer")
        .fillna(0)
        .withColumn("row_count_diff", F.col("gold_row_count") - F.col("legacy_row_count"))
        .withColumn("dr_variance", F.round(F.col("gold_dr") - F.col("legacy_dr"), 2))
        .withColumn("cr_variance", F.round(F.col("gold_cr") - F.col("legacy_cr"), 2))
        .withColumn(
            "reconciliation_status",
            F.when(
                (F.col("row_count_diff") == 0)
                & (F.abs(F.col("dr_variance")) <= F.lit(tolerance))
                & (F.abs(F.col("cr_variance")) <= F.lit(tolerance)),
                F.lit("PASS"),
            ).otherwise(F.lit("FAIL")),
        )
    )

    return reconciled


if __name__ == "__main__":
    spark = SparkSession.builder.appName("ERP_Lakehouse_GL_Reconciliation").getOrCreate()

    # Synthetic sample data matching sample-data/synthetic_gl_journals.csv
    sample_columns = ["journal_id", "ledger_id", "period_name", "accounted_dr", "accounted_cr"]
    legacy_extract = spark.createDataFrame(
        [
            (1001, "US_GL", "2026-01", 5000.00, 0.00),
            (1002, "US_GL", "2026-01", 0.00, 5000.00),
            (1003, "EMEA_GL", "2026-01", 12500.50, 0.00),
            (1004, "EMEA_GL", "2026-01", 0.00, 12500.50),
        ],
        schema=sample_columns,
    )

    gold_output = spark.createDataFrame(
        [
            (1001, "US_GL", "2026-01", 5000.00, 0.00),
            (1002, "US_GL", "2026-01", 0.00, 5000.00),
            (1003, "EMEA_GL", "2026-01", 12500.50, 0.00),
            (1004, "EMEA_GL", "2026-01", 0.00, 12500.50),
        ],
        schema=sample_columns,
    )

    audit_df = build_reconciliation_report(legacy_extract, gold_output)
    audit_df.show(truncate=False)

    failed_periods = audit_df.filter(F.col("reconciliation_status") == "FAIL").count()
    if failed_periods > 0:
        raise ValueError(f"Cutover blocked: {failed_periods} ledger period(s) failed reconciliation.")

    print("✅ Cutover Approved: All ledger periods reconciled within $0.00 tolerance.")
