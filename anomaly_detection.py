"""
anomaly_detection.py
====================
Calculates rolling Z-scores for commodity prices to detect abnormal price
hikes (food stress events).  Writes alerts to a Gold Delta table with
MERGE-based deduplication to prevent duplicates on re-runs.
"""

from pyspark.sql import Window
from pyspark.sql import functions as F


def detect_food_stress_alerts():
    """
    Compute 30-day rolling Z-scores per commodity & market.
    Records with Z-score > 2.0 are flagged as food-stress alerts and
    MERGED into the alerts table (upsert on commodity + report_date + market_name).
    """
    df_gold = spark.table("agroguard.gold.food_security_summary")

    # 30-day rolling window per commodity + market
    window_spec = (
        Window.partitionBy("commodity", "market_name")
        .orderBy("report_date")
        .rowsBetween(-30, 0)
    )

    df_stats = (
        df_gold
        .withColumn("moving_avg", F.avg("min_price").over(window_spec))
        .withColumn("moving_stddev", F.stddev("min_price").over(window_spec))
        .withColumn(
            "z_score",
            (F.col("min_price") - F.col("moving_avg")) / F.col("moving_stddev"),
        )
    )

    # Filter significant anomalies
    df_critical = df_stats.filter(F.col("z_score") > 2.0).select(
        "commodity",
        "report_date",
        "min_price",
        "z_score",
        "market_name",
        "region",
        "moving_avg",
        "moving_stddev",
    )

    if df_critical.count() == 0:
        print("[Anomaly] No food-stress alerts detected.")
        return

    # Ensure alerts table exists (idempotent first-run)
    df_critical.limit(0).write.format("delta").mode("ignore").saveAsTable(
        "agroguard.gold.food_stress_alerts"
    )

    # MERGE – upsert to avoid duplicates when the job is re-run
    df_critical.createOrReplaceTempView("_alerts_stage")
    spark.sql("""
        MERGE INTO agroguard.gold.food_stress_alerts AS tgt
        USING _alerts_stage AS src
        ON  tgt.commodity   = src.commodity
        AND tgt.report_date = src.report_date
        AND tgt.market_name = src.market_name
        WHEN MATCHED THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """)
    spark.catalog.dropTempView("_alerts_stage")

    alert_count = df_critical.count()
    print(f"[Anomaly] Upserted {alert_count} food-stress alerts into agroguard.gold.food_stress_alerts")


if __name__ == "__main__":
    detect_food_stress_alerts()
