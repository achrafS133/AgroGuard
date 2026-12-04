# Power BI Integration Guide — AgroGuard

## Overview

AgroGuard exposes a **star-schema** of BI-ready views in `agroguard.bi` that Power BI
connects to via the **Databricks SQL Connector** (DirectQuery or Import mode).

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│ dim_commodity │     │  dim_market  │     │   dim_date   │
│  commodity_key│     │  market_key  │     │   date_key   │
│  name/category│     │  name/region │     │  year/month… │
└──────┬───────┘     └──────┬───────┘     └──────┬───────┘
       │                    │                    │
       ├────────────────────┼────────────────────┤
       │                    │                    │
┌──────┴───────┐     ┌──────┴───────┐     ┌──────┴───────┐
│ fact_prices  │     │ fact_alerts  │     │fact_forecasts│
│  daily prices│     │  Z-score     │     │  Prophet     │
│  + volatility│     │  anomalies   │     │  predictions │
└──────────────┘     └──────────────┘     └──────────────┘
```

## Prerequisites

1. **Databricks SQL Warehouse** — any running warehouse with access to the `agroguard` catalog
2. **BI views deployed** — run `bi_views.sql` against your warehouse
3. **Service Principal** (recommended for automated refresh):
   - Register an Azure AD app with `Dataset.ReadWrite.All` Power BI API permission
   - Store credentials in Databricks secrets scope `agroguard`:
     `pbi-tenant-id`, `pbi-client-id`, `pbi-client-secret`, `pbi-workspace-id`, `pbi-dataset-id`

## Connect Power BI Desktop

1. Open Power BI Desktop → **Get Data** → **Azure Databricks**
2. Enter your Databricks **Server Hostname** and **HTTP Path** (from the SQL warehouse connection details)
3. Authenticate with **Azure Active Directory** (or Personal Access Token)
4. In the Navigator, expand `agroguard` → `bi` and select all views:
   - `dim_commodity`, `dim_market`, `dim_date`
   - `fact_prices`, `fact_alerts`, `fact_forecasts`
   - `kpi_daily_summary`, `kpi_monthly_trends`
5. Choose **DirectQuery** (live) or **Import** (scheduled refresh)
6. Click **Load** — relationships auto-detect via the `_key` columns

## Semantic Model

The file `powerbi/AgroGuard_SemanticModel.bim` contains a pre-built Tabular Model
definition (compatible with Power BI Service / XMLA endpoint) with:

- **3 dimensions** + **3 fact tables** + **2 KPI views**
- **8 relationships** (star schema)
- **7 DAX measures** (Avg Price, Price Change %, Alert Count, Critical Alerts, Peak Z-Score, etc.)
- **Calendar hierarchy** (Year → Quarter → Month → Day)

### Deploy the semantic model

```bash
# Using Tabular Editor CLI or Power BI XMLA endpoint:
tabular-editor AgroGuard_SemanticModel.bim --deploy "powerbi://api.powerbi.com/v1.0/myorg/AgroGuard" "AgroGuard Food Security"
```

## Automated Refresh

After deploying, use `powerbi_export.py` to trigger refreshes from the Databricks workflow:

```python
from powerbi_export import refresh_dataset
refresh_dataset()
```

## Real-Time Alerts Tile

For a live-updating alert tile on your Power BI dashboard:

1. In Power BI Service → Create a **Streaming Dataset** with columns:
   `commodity (Text)`, `market_name (Text)`, `z_score (Number)`, `min_price (Number)`, `report_date (Text)`
2. Copy the **Push URL** → store as Databricks secret `pbi-streaming-url`
3. Call from the workflow:

```python
from powerbi_export import push_alerts_to_streaming_dataset
push_alerts_to_streaming_dataset()
```

## Suggested Report Pages

| Page | Visuals | Data Source |
|------|---------|-------------|
| **Executive Overview** | KPI cards (alert count, peak Z), trend line | `kpi_daily_summary` |
| **Price Monitor** | Line chart by commodity, slicer by market/region | `fact_prices` + dims |
| **Anomaly Heatmap** | Matrix (commodity × market), conditional formatting on Z-score | `fact_alerts` |
| **Forecast Dashboard** | Area chart with confidence bands | `fact_forecasts` |
| **Monthly Trends** | Clustered bar chart, avg price by category | `kpi_monthly_trends` + `dim_commodity` |
| **Regional View** | Map visual (Morocco regions), bubble size = alert count | `fact_alerts` + `dim_market` |
