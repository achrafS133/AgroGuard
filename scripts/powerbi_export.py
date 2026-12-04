"""
powerbi_export.py
=================
Helper utilities for Power BI integration with the AgroGuard Databricks Lakehouse.

Provides:
1. Dataset refresh trigger via the Power BI REST API
2. Push-data mode for real-time alert tiles
3. Connection diagnostics for the Databricks SQL endpoint

Requires the 'azure-identity' and 'requests' packages.
Credentials are fetched from the Databricks secrets scope.
"""

import json
import time
import requests


# ---------------------------------------------------------------------------
# Configuration – loaded from Databricks secrets at runtime
# ---------------------------------------------------------------------------
POWERBI_TENANT_ID = None
POWERBI_CLIENT_ID = None
POWERBI_CLIENT_SECRET = None
POWERBI_WORKSPACE_ID = None     # Power BI workspace (group) ID
POWERBI_DATASET_ID = None       # Semantic model dataset ID

POWERBI_API_BASE = "https://api.powerbi.com/v1.0/myorg"
TOKEN_URL_TEMPLATE = "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token"


def _load_secrets():
    """Load Power BI credentials from Databricks secret scope."""
    global POWERBI_TENANT_ID, POWERBI_CLIENT_ID, POWERBI_CLIENT_SECRET
    global POWERBI_WORKSPACE_ID, POWERBI_DATASET_ID
    try:
        POWERBI_TENANT_ID     = dbutils.secrets.get(scope="agroguard", key="pbi-tenant-id")
        POWERBI_CLIENT_ID     = dbutils.secrets.get(scope="agroguard", key="pbi-client-id")
        POWERBI_CLIENT_SECRET = dbutils.secrets.get(scope="agroguard", key="pbi-client-secret")
        POWERBI_WORKSPACE_ID  = dbutils.secrets.get(scope="agroguard", key="pbi-workspace-id")
        POWERBI_DATASET_ID    = dbutils.secrets.get(scope="agroguard", key="pbi-dataset-id")
    except Exception as e:
        print(f"[PBI] Could not load secrets: {e}")


# ---------------------------------------------------------------------------
# Authentication — service-principal OAuth2
# ---------------------------------------------------------------------------
_token_cache = {"token": None, "expires_at": 0}


def _get_access_token() -> str:
    """Obtain (or re-use cached) Azure AD access token for Power BI API."""
    now = time.time()
    if _token_cache["token"] and _token_cache["expires_at"] > now + 60:
        return _token_cache["token"]

    url = TOKEN_URL_TEMPLATE.format(tenant=POWERBI_TENANT_ID)
    payload = {
        "grant_type": "client_credentials",
        "client_id": POWERBI_CLIENT_ID,
        "client_secret": POWERBI_CLIENT_SECRET,
        "scope": "https://analysis.windows.net/powerbi/api/.default",
    }
    resp = requests.post(url, data=payload, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    _token_cache["token"] = data["access_token"]
    _token_cache["expires_at"] = now + int(data.get("expires_in", 3600))
    return _token_cache["token"]


def _headers() -> dict:
    return {"Authorization": f"Bearer {_get_access_token()}"}


# ---------------------------------------------------------------------------
# 1. Trigger dataset refresh
# ---------------------------------------------------------------------------
def refresh_dataset(notify_on_completion: bool = True):
    """
    Trigger a Power BI dataset refresh so DirectQuery caches are flushed
    and Import-mode tables pull the latest data from Databricks.
    """
    _load_secrets()
    url = (
        f"{POWERBI_API_BASE}/groups/{POWERBI_WORKSPACE_ID}"
        f"/datasets/{POWERBI_DATASET_ID}/refreshes"
    )
    body = {"notifyOption": "MailOnCompletion" if notify_on_completion else "NoNotification"}

    resp = requests.post(url, headers=_headers(), json=body, timeout=30)
    if resp.status_code == 202:
        print("[PBI] Dataset refresh triggered successfully.")
    else:
        print(f"[PBI] Refresh failed ({resp.status_code}): {resp.text}")


# ---------------------------------------------------------------------------
# 2. Push real-time alert data to a streaming dataset
# ---------------------------------------------------------------------------
def push_alerts_to_streaming_dataset(streaming_url: str | None = None):
    """
    Push today's critical food-stress alerts into a Power BI real-time
    (push/streaming) dataset for live dashboard tiles.

    Args:
        streaming_url: The Push URL of the streaming dataset.
                       If None, fetched from secrets ('pbi-streaming-url').
    """
    _load_secrets()
    if streaming_url is None:
        try:
            streaming_url = dbutils.secrets.get(scope="agroguard", key="pbi-streaming-url")
        except Exception:
            print("[PBI] No streaming URL configured – skipping push.")
            return

    rows = spark.sql("""
        SELECT commodity, market_name, region, min_price, z_score,
               CAST(report_date AS STRING) AS report_date
        FROM agroguard.gold.food_stress_alerts
        WHERE report_date = CURRENT_DATE()
          AND z_score >= 2.5
        ORDER BY z_score DESC
        LIMIT 50
    """).collect()

    if not rows:
        print("[PBI] No alerts to push today.")
        return

    payload = [r.asDict() for r in rows]
    resp = requests.post(streaming_url, json=payload, timeout=15)
    if resp.status_code in (200, 204):
        print(f"[PBI] Pushed {len(payload)} alert rows to streaming dataset.")
    else:
        print(f"[PBI] Push failed ({resp.status_code}): {resp.text}")


# ---------------------------------------------------------------------------
# 3. Connection diagnostics
# ---------------------------------------------------------------------------
def verify_bi_views():
    """
    Quick health-check: verify that all BI views exist and return data.
    Useful during initial setup or after schema changes.
    """
    views = [
        "agroguard.bi.dim_commodity",
        "agroguard.bi.dim_market",
        "agroguard.bi.dim_date",
        "agroguard.bi.fact_prices",
        "agroguard.bi.fact_alerts",
        "agroguard.bi.fact_forecasts",
        "agroguard.bi.kpi_daily_summary",
        "agroguard.bi.kpi_monthly_trends",
    ]
    print("=" * 55)
    print("AgroGuard BI View Health-Check")
    print("=" * 55)
    all_ok = True
    for v in views:
        try:
            cnt = spark.table(v).count()
            status = f"✅  {cnt:>8,} rows"
        except Exception as e:
            status = f"❌  {e}"
            all_ok = False
        print(f"  {v:<42} {status}")

    print("=" * 55)
    if all_ok:
        print("All BI views healthy — Power BI can connect.")
    else:
        print("Some views are missing or empty.  Run bi_views.sql first.")
    print("=" * 55)


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    verify_bi_views()
