"""
ingestion_global_indices.py
===========================
Fetches global commodity price indices from FAO FPMA and World Bank APIs,
then writes them into the Gold layer for downstream joins.

Target tables
-------------
- agroguard.gold.commodity_indices   (used by transformation_silver_gold.py)
- agroguard.gold.global_indices      (used by dlt_pipeline.py)
Both tables share the same schema so dashboards work regardless of
which pipeline path is active.

Schedule: triggered once per day by the Databricks workflow.
"""

import requests
import json
import datetime
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    DateType,
)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
# FAO Food Price Monitoring and Analysis (FPMA) REST end-point
FAO_FPMA_BASE_URL = "https://fpma.fao.org/giews/v4/price"

# World Bank Commodity Price data (Pink Sheet) – JSON API
WB_COMMODITY_URL = (
    "https://api.worldbank.org/v2/country/MAR/indicator/"
    "AG.PRD.FOOD.XD?format=json&per_page=500&date=2020:2026"
)

# Mapping of FAO commodity codes to our canonical names
FAO_COMMODITY_MAP = {
    "tomatoes":  "Tomato",
    "potatoes":  "Potato",
    "onions":    "Onion",
    "wheat":     "Wheat",
    "sugar":     "Sugar",
    "rice":      "Rice",
    "maize":     "Maize",
    "olive_oil": "Olive Oil",
}

GLOBAL_INDEX_SCHEMA = StructType([
    StructField("global_commodity", StringType(), False),
    StructField("index_date", DateType(), False),
    StructField("index_value", DoubleType(), True),
    StructField("source", StringType(), True),
])


# ---------------------------------------------------------------------------
# FAO FPMA fetcher
# ---------------------------------------------------------------------------
def _fetch_fao_prices() -> list[dict]:
    """
    Hit the FAO FPMA API for each mapped commodity and return a flat list of
    {global_commodity, index_date, index_value, source} dicts.
    """
    rows = []
    for fao_key, canonical in FAO_COMMODITY_MAP.items():
        try:
            resp = requests.get(
                f"{FAO_FPMA_BASE_URL}/{fao_key}",
                params={"format": "json", "country": "MAR"},
                timeout=30,
            )
            if resp.status_code != 200:
                print(f"[WARN] FAO returned {resp.status_code} for {fao_key}")
                continue

            data = resp.json()
            for record in data.get("data", data if isinstance(data, list) else []):
                date_str = record.get("date") or record.get("period")
                value = record.get("value") or record.get("price")
                if date_str and value is not None:
                    rows.append({
                        "global_commodity": canonical,
                        "index_date": _parse_date(date_str),
                        "index_value": float(value),
                        "source": "FAO_FPMA",
                    })
        except Exception as e:
            print(f"[ERROR] FAO fetch failed for {fao_key}: {e}")
    return rows


# ---------------------------------------------------------------------------
# World Bank fetcher
# ---------------------------------------------------------------------------
def _fetch_worldbank_indices() -> list[dict]:
    """
    Fetch the World Bank food production index for Morocco.
    Returns one row per year (annual indicator).
    """
    rows = []
    try:
        resp = requests.get(WB_COMMODITY_URL, timeout=30)
        if resp.status_code != 200:
            print(f"[WARN] World Bank API returned {resp.status_code}")
            return rows

        payload = resp.json()
        # World Bank JSON wraps results in a 2-element list: [meta, data]
        records = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
        for rec in records or []:
            if rec.get("value") is not None:
                rows.append({
                    "global_commodity": "Food_Production_Index",
                    "index_date": datetime.date(int(rec["date"]), 1, 1),
                    "index_value": float(rec["value"]),
                    "source": "WorldBank",
                })
    except Exception as e:
        print(f"[ERROR] World Bank fetch failed: {e}")
    return rows


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _parse_date(d) -> datetime.date:
    """Best-effort date parser for API strings."""
    if isinstance(d, datetime.date):
        return d
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%Y"):
        try:
            return datetime.datetime.strptime(str(d).strip(), fmt).date()
        except ValueError:
            continue
    return datetime.date.today()


# ---------------------------------------------------------------------------
# Writer – upsert via MERGE
# ---------------------------------------------------------------------------
def _write_indices(rows: list[dict], target_table: str):
    """
    Write index rows into a Delta table using MERGE to avoid duplicates.
    Creates the table on the first run if it does not exist yet.
    """
    if not rows:
        print(f"[INFO] No rows to write to {target_table}")
        return

    df = spark.createDataFrame(rows, schema=GLOBAL_INDEX_SCHEMA)

    # Ensure the table exists (idempotent)
    df.limit(0).write.format("delta").mode("ignore").saveAsTable(target_table)

    # MERGE – upsert on (global_commodity, index_date)
    df.createOrReplaceTempView("_indices_stage")
    spark.sql(f"""
        MERGE INTO {target_table} AS tgt
        USING _indices_stage AS src
        ON tgt.global_commodity = src.global_commodity
           AND tgt.index_date = src.index_date
        WHEN MATCHED THEN UPDATE SET
            tgt.index_value = src.index_value,
            tgt.source      = src.source
        WHEN NOT MATCHED THEN INSERT *
    """)
    spark.catalog.dropTempView("_indices_stage")
    print(f"[INFO] Upserted {len(rows)} rows into {target_table}")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------
def ingest_global_indices():
    """
    Main function – called by the Databricks workflow.
    Fetches from both sources and writes to both target tables so both
    the standalone pipeline and DLT pipeline are satisfied.
    """
    print("=== AgroGuard – Global Index Ingestion ===")

    fao_rows = _fetch_fao_prices()
    wb_rows = _fetch_worldbank_indices()
    all_rows = fao_rows + wb_rows

    print(f"[INFO] Fetched {len(fao_rows)} FAO rows, {len(wb_rows)} World Bank rows")

    # Write to both tables to satisfy both pipeline paths
    _write_indices(all_rows, "agroguard.gold.commodity_indices")
    _write_indices(all_rows, "agroguard.gold.global_indices")

    print("=== Global Index Ingestion complete ===")


if __name__ == "__main__":
    ingest_global_indices()
