"""
dlt_pipeline.py
===============
Delta Live Tables pipeline for AgroGuard.
Defines the medallion architecture: Bronze → Silver → Gold.

This is the DLT-native alternative to the standalone
transformation_silver_gold.py.  Both write to the same target tables.
"""

import dlt
from pyspark.sql import functions as F
from pyspark.sql.types import StringType

# ---------------------------------------------------------------------------
# Bronze – raw binary files from ADLS Gen2
# ---------------------------------------------------------------------------
@dlt.table(
    name="market_prices_bronze",
    comment="Raw binary market-price images ingested from ADLS via Autoloader",
)
def market_prices_bronze():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "binaryFile")
        .load("abfss://raw@agrostorage.dfs.core.windows.net/casablanca/prices/*")
    )


# ---------------------------------------------------------------------------
# Silver – cleaned, typed, and validated market prices
# ---------------------------------------------------------------------------
@dlt.table(
    name="market_prices_silver",
    comment="Cleaned and validated market prices with OCR-extracted columns",
)
@dlt.expect_or_drop("valid_price", "min_price > 0 AND max_price >= min_price")
@dlt.expect_or_drop("valid_commodity", "commodity IS NOT NULL")
def market_prices_silver():
    """
    Read from the Bronze table populated by ingestion_bronze.py (which runs
    OCR and writes structured rows).  Apply quality gates and normalise.
    """
    return (
        spark.readStream.table("agroguard.bronze.market_prices_raw")
        .select(
            F.col("commodity"),
            F.col("min_price").cast("double"),
            F.col("max_price").cast("double"),
            F.to_date("report_date").alias("report_date"),
            F.col("market_name"),
            F.col("region"),
            F.col("source_file"),
            F.current_timestamp().alias("processing_time"),
        )
        .filter(F.col("commodity").isNotNull())
    )


# ---------------------------------------------------------------------------
# Gold – enriched summary with global index ratio
# ---------------------------------------------------------------------------
@dlt.table(
    name="food_security_gold",
    comment="Aggregated table joining local prices with global commodity indices",
)
@dlt.expect("has_index_value", "index_value IS NOT NULL", on_violation="allow")
def food_security_gold():
    df_market = dlt.read("market_prices_silver")
    df_global = spark.table("agroguard.gold.commodity_indices")

    return (
        df_market.join(
            F.broadcast(df_global),
            on=[
                df_market.commodity == df_global.global_commodity,
                df_market.report_date == df_global.index_date,
            ],
            how="left",
        )
        .select(
            df_market["*"],
            df_global.index_value,
            ((df_market.max_price - df_market.min_price) / df_market.min_price).alias(
                "volatility_index"
            ),
            (df_market.min_price / df_global.index_value).alias(
                "price_to_index_ratio"
            ),
        )
    )
