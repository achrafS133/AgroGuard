"""
ml_forecasting.py
=================
Train a Prophet model per commodity on the Gold summary table, forecast
30 days forward, persist predictions to gold.price_forecasts, and register
each model in the Unity Catalog MLflow registry.
"""

import datetime
import mlflow
import mlflow.prophet
from prophet import Prophet
import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType, DateType, TimestampType,
)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
FORECAST_PERIODS = 30
MIN_TRAINING_ROWS = 60       # skip commodities with < 60 data points
EXPERIMENT_PATH = "/AgroGuard/PriceForecasting"
MODEL_REGISTRY_PREFIX = "agroguard.ml_models"

FORECAST_SCHEMA = StructType([
    StructField("commodity", StringType(), False),
    StructField("ds", DateType(), False),
    StructField("yhat", DoubleType(), True),
    StructField("yhat_lower", DoubleType(), True),
    StructField("yhat_upper", DoubleType(), True),
    StructField("run_timestamp", TimestampType(), True),
])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _build_prophet_model():
    """Create a consistently-configured Prophet instance."""
    return Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        changepoint_prior_scale=0.05,
    )


def _train_and_forecast(commodity: str, pdf: pd.DataFrame) -> pd.DataFrame:
    """
    Fit Prophet on *pdf* (columns: ds, y) for a single commodity.
    Returns a forecast DataFrame with commodity + prediction columns.
    """
    model = _build_prophet_model()
    model.fit(pdf)

    future = model.make_future_dataframe(periods=FORECAST_PERIODS)
    forecast = model.predict(future)

    # Keep only future rows
    last_date = pdf["ds"].max()
    forecast_future = forecast[forecast["ds"] > last_date][
        ["ds", "yhat", "yhat_lower", "yhat_upper"]
    ].copy()
    forecast_future["commodity"] = commodity
    forecast_future["run_timestamp"] = datetime.datetime.utcnow()
    return forecast_future


# ---------------------------------------------------------------------------
# Main training loop
# ---------------------------------------------------------------------------
def train_all_commodities():
    """
    Iterate over every distinct commodity in the Gold summary table,
    train a Prophet model, persist forecasts, and register the model.
    """
    mlflow.set_experiment(EXPERIMENT_PATH)

    df_gold = spark.table("agroguard.gold.food_security_summary")
    commodities = [
        row.commodity
        for row in df_gold.select("commodity").distinct().collect()
    ]
    print(f"[Forecast] Found {len(commodities)} commodities: {commodities}")

    all_forecasts = []

    for commodity in commodities:
        pdf = (
            df_gold.filter(F.col("commodity") == commodity)
            .select(
                F.col("report_date").alias("ds"),
                F.col("min_price").alias("y"),
            )
            .orderBy("ds")
            .toPandas()
        )

        if len(pdf) < MIN_TRAINING_ROWS:
            print(f"[Forecast] Skipping '{commodity}' — only {len(pdf)} rows (need {MIN_TRAINING_ROWS})")
            continue

        with mlflow.start_run(run_name=f"forecast_{commodity}"):
            mlflow.log_param("commodity", commodity)
            mlflow.log_param("training_rows", len(pdf))
            mlflow.log_param("forecast_periods", FORECAST_PERIODS)

            forecast_pdf = _train_and_forecast(commodity, pdf)
            all_forecasts.append(forecast_pdf)

            # Register model per commodity
            model = _build_prophet_model()
            model.fit(pdf)
            mlflow.prophet.log_model(
                model,
                artifact_path="model",
                registered_model_name=f"{MODEL_REGISTRY_PREFIX}.price_forecaster_{commodity.lower()}",
            )
            mlflow.log_metric("forecast_rows", len(forecast_pdf))
            print(f"[Forecast] Trained + logged model for '{commodity}'")

    # ---- Persist all forecasts to Gold Delta table -------------------------
    if all_forecasts:
        combined_pdf = pd.concat(all_forecasts, ignore_index=True)
        forecast_sdf = spark.createDataFrame(combined_pdf, schema=FORECAST_SCHEMA)

        # Ensure table exists
        forecast_sdf.limit(0).write.format("delta").mode("ignore").saveAsTable(
            "agroguard.gold.price_forecasts"
        )

        # MERGE on (commodity, ds) to avoid duplicates when re-run
        forecast_sdf.createOrReplaceTempView("_forecast_stage")
        spark.sql("""
            MERGE INTO agroguard.gold.price_forecasts AS tgt
            USING _forecast_stage AS src
            ON  tgt.commodity = src.commodity
            AND tgt.ds        = src.ds
            WHEN MATCHED THEN UPDATE SET *
            WHEN NOT MATCHED THEN INSERT *
        """)
        spark.catalog.dropTempView("_forecast_stage")
        print(f"[Forecast] Persisted {len(combined_pdf)} forecast rows to gold.price_forecasts")
    else:
        print("[Forecast] No forecasts generated — all commodities below minimum row threshold.")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    train_all_commodities()
