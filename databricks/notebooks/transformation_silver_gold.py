"""
transformation_silver_gold.py
=============================
Standalone (non-DLT) medallion transformations.
Can be executed as a Databricks notebook or via `spark-submit`.

Bronze → Silver : streaming append (cleaning + typing)
Silver → Gold   : batch MERGE with global indices (temporal join + volatility)
"""

from pyspark.sql import functions as F

# ---------------------------------------------------------------------------
# Configuration – override STORAGE_ACCOUNT via spark conf or widgets
# ---------------------------------------------------------------------------
try:
    STORAGE_ACCOUNT = dbutils.widgets.get("storage_account")
except Exception:
    STORAGE_ACCOUNT = spark.conf.get("agroguard.storage_account", "agrostorage")

# ---------------------------------------------------------------------------
# 1. Silver Transformation – Cleaning and Normalising
# ---------------------------------------------------------------------------
def transform_to_silver():
    """
    Stream from Bronze, clean / type-cast columns, and append into Silver.
    Includes market_name and region so that dashboards & RLS work.
    """
    df_bronze = spark.readStream.table("agroguard.bronze.market_prices_raw")

    df_silver = df_bronze.select(
        F.col("commodity"),
        F.col("min_price").cast("double"),
        F.col("max_price").cast("double"),
        F.to_date("report_date").alias("report_date"),
        F.coalesce(F.col("market_name"), F.lit("Casablanca")).alias("market_name"),
        F.coalesce(F.col("region"), F.lit("Casablanca-Settat")).alias("region"),
        F.col("source_file"),
        F.current_timestamp().alias("processing_time"),
    ).filter(
        F.col("commodity").isNotNull()
        & (F.col("min_price") > 0)
        & (F.col("max_price") >= F.col("min_price"))
    )

    return (
        df_silver.writeStream
        .format("delta")
        .outputMode("append")
        .option(
            "checkpointLocation",
            f"abfss://silver@{STORAGE_ACCOUNT}.dfs.core.windows.net/checkpoints/market_prices",
        )
        .toTable("agroguard.silver.market_prices")
    )


# ---------------------------------------------------------------------------
# 2. Gold Transformation – Temporal Join + Volatility
# ---------------------------------------------------------------------------
def aggregate_to_gold():
    """
    Batch join Silver market prices with global commodity indices,
    compute volatility, and MERGE into the Gold summary table.
    Using MERGE (upsert) instead of overwrite to preserve history.
    """
    df_market = spark.table("agroguard.silver.market_prices")
    df_global = spark.table("agroguard.gold.commodity_indices")

    df_gold = df_market.join(
        F.broadcast(df_global),
        on=[
            df_market.commodity == df_global.global_commodity,
            df_market.report_date == df_global.index_date,
        ],
        how="left",
    ).select(
        df_market["commodity"],
        df_market["min_price"],
        df_market["max_price"],
        df_market["report_date"],
        df_market["market_name"],
        df_market["region"],
        df_market["processing_time"],
        df_global["index_value"],
        ((df_market.max_price - df_market.min_price) / df_market.min_price).alias(
            "volatility_index"
        ),
    )

    # Ensure target table exists (idempotent)
    df_gold.limit(0).write.format("delta").mode("ignore").saveAsTable(
        "agroguard.gold.food_security_summary"
    )

    # MERGE – upsert on natural key (commodity + report_date + market_name)
    df_gold.createOrReplaceTempView("_gold_stage")
    spark.sql("""
        MERGE INTO agroguard.gold.food_security_summary AS tgt
        USING _gold_stage AS src
        ON  tgt.commodity   = src.commodity
        AND tgt.report_date = src.report_date
        AND tgt.market_name = src.market_name
        WHEN MATCHED THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """)
    spark.catalog.dropTempView("_gold_stage")

    # Optimise physical layout for common dashboard queries
    spark.sql(
        "OPTIMIZE agroguard.gold.food_security_summary "
        "ZORDER BY (commodity, report_date)"
    )
    print("[Gold] MERGE + OPTIMIZE complete for food_security_summary")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=== Silver transformation (streaming) ===")
    query = transform_to_silver()

    print("=== Gold aggregation (batch) ===")
    aggregate_to_gold()

    # Let the streaming query finish any pending micro-batches
    query.awaitTermination(timeout=120)
