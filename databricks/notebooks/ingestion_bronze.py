import json
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType, DateType, TimestampType, ArrayType
)
from agroguard.ocr_utility import AzureDocIntelParser, OCRAnalysisError

# ---------------------------------------------------------------------------
# Configuration – override STORAGE_ACCOUNT via spark conf or widgets
# ---------------------------------------------------------------------------
ENDPOINT = dbutils.secrets.get(scope="agroguard", key="doc-intel-endpoint")
API_KEY = dbutils.secrets.get(scope="agroguard", key="doc-intel-key")

try:
    STORAGE_ACCOUNT = dbutils.widgets.get("storage_account")
except Exception:
    STORAGE_ACCOUNT = spark.conf.get("agroguard.storage_account", "agrostorage")

RAW_PATH = f"abfss://raw@{STORAGE_ACCOUNT}.dfs.core.windows.net/casablanca/prices/"
CHECKPOINT_PATH = f"abfss://raw@{STORAGE_ACCOUNT}.dfs.core.windows.net/checkpoints/ocr"

# Schema for structured OCR output rows
OCR_OUTPUT_SCHEMA = StructType([
    StructField("commodity", StringType(), False),
    StructField("min_price", DoubleType(), True),
    StructField("max_price", DoubleType(), True),
    StructField("report_date", StringType(), True),
    StructField("market_name", StringType(), True),
    StructField("region", StringType(), True),
    StructField("source_file", StringType(), True),
    StructField("ingestion_time", TimestampType(), True),
])

# ---------------------------------------------------------------------------
# OCR integration
# ---------------------------------------------------------------------------
_parser = None

def _get_parser():
    """Lazily initialise the parser (avoids re-creation per micro-batch)."""
    global _parser
    if _parser is None:
        _parser = AzureDocIntelParser(endpoint=ENDPOINT, api_key=API_KEY)
    return _parser


def call_azure_ocr(binary_content, source_path):
    """
    Send a single binary image to Azure AI Document Intelligence and return
    a list of dicts representing the structured rows extracted from the
    'Prix de Gros' dashboard table.
    """
    parser = _get_parser()
    try:
        rows = parser.parse_market_image(binary_content)
        return rows  # list[dict]
    except OCRAnalysisError as e:
        print(f"[WARN] OCR failed for {source_path}: {e}")
        return []


def process_with_ocr(batch_df, batch_id):
    """
    foreachBatch handler: iterates over the binary files in each micro-batch,
    calls Azure AI Document Intelligence, and writes the structured rows
    into the Bronze Delta table.
    """
    import datetime

    all_rows = []
    for row in batch_df.collect():
        binary_content = row["content"]
        source_path = row["path"]
        mod_time = row["modificationTime"]

        parsed_rows = call_azure_ocr(bytes(binary_content), source_path)
        for pr in parsed_rows:
            all_rows.append({
                "commodity": pr.get("Produit", pr.get("product", pr.get("commodity", ""))),
                "min_price": _safe_float(pr.get("Prix Min", pr.get("min_price"))),
                "max_price": _safe_float(pr.get("Prix Max", pr.get("max_price"))),
                "report_date": pr.get("Date", pr.get("report_date", str(mod_time.date()) if mod_time else None)),
                "market_name": pr.get("Marché", pr.get("market_name", "Casablanca")),
                "region": pr.get("Région", pr.get("region", "Casablanca-Settat")),
                "source_file": source_path,
                "ingestion_time": datetime.datetime.utcnow(),
            })

    if all_rows:
        out_df = spark.createDataFrame(all_rows, schema=OCR_OUTPUT_SCHEMA)
        out_df.write.format("delta").mode("append").saveAsTable("agroguard.bronze.market_prices_raw")
        print(f"[Batch {batch_id}] Wrote {len(all_rows)} rows to bronze.")
    else:
        print(f"[Batch {batch_id}] No rows extracted — skipping write.")


def _safe_float(val):
    """Attempt to cast a value to float, returning None on failure."""
    if val is None:
        return None
    try:
        return float(str(val).replace(",", ".").replace(" ", ""))
    except (ValueError, TypeError):
        return None


# ---------------------------------------------------------------------------
# Streaming ingestion entry-point
# ---------------------------------------------------------------------------
def ingest_market_images():
    """
    Start an Autoloader stream that picks up new images from ADLS Gen2,
    sends each through OCR, and persists the structured output to Bronze.
    """
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "binaryFile")
        .option("cloudFiles.schemaLocation", CHECKPOINT_PATH)
        .load(RAW_PATH + "*.jpg")
        .writeStream
        .foreachBatch(process_with_ocr)
        .option("checkpointLocation", CHECKPOINT_PATH + "/stream")
        .trigger(availableNow=True)
        .start()
    )


if __name__ == "__main__":
    query = ingest_market_images()
    query.awaitTermination()
