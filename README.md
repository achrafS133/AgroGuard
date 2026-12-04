# AgroGuard: AI-Driven Food Security Platform

[![CI](https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml/badge.svg)](https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml)

**Try the UI locally** (no Databricks required for the demo layer):

```bash
cd web && python -m http.server 8765
```

- [Command center](http://localhost:8765/index.html) — food stress views `/0.1–/0.7` (Flood SAR on `/0.7`)
- [Satellite vitrine](http://localhost:8765/satellite.html) — NVIDIA DLI-style pillar (ETCI / Sen1Floods11 sample)

AgroGuard is a production-grade Data & AI platform built on **Azure Databricks** to monitor and forecast food prices in Morocco. It uses a Medallion Lakehouse on **Delta Lake**, **AutoLoader** for real-time ingestion, **Unity Catalog** for governance, and **Azure Data Factory** to orchestrate the end-to-end flow. Azure AI Services and Prophet ML provide early-warning **Food Stress Alerts** and price forecasts.

## 🏗 Architecture

AgroGuard is intentionally **two pillars**: (1) Morocco wholesale **food-price lakehouse** on Databricks, and (2) a **satellite flood SAR** sample (Sentinel-1 VV/VH, U-Net / VH threshold) for portfolio and command-center `/0.7`. Ops UI follows [`DESIGN.md`](DESIGN.md) (Palantir); the satellite vitrine uses [`DESIGN-NVIDIA.md`](DESIGN-NVIDIA.md) and [`web/satellite.html`](web/satellite.html).

```mermaid
flowchart LR
  subgraph ops [Ops pillar]
    ADF[ADF] --> DBX[Databricks Medallion]
    DBX --> CC[Command center /0.1-0.6]
  end
  subgraph sat [Satellite pillar]
    S1[VV+VH chip] --> INF[infer]
    INF --> J[flood_sample.json]
    J --> F7[/0.7 Flood UI/]
  end
  SATPAGE[satellite.html] --> CC
  SATPAGE --> F7
```

The platform follows the **Medallion Architecture** (Bronze → Silver → Gold) powered by **Delta Lake**, governed by **Unity Catalog**, and orchestrated by **Azure Data Factory**.

```mermaid
graph TD
    subgraph "External Sources"
        A[FAO / World Bank APIs] -->|REST| B
        C[Market Dashboard Images] -->|ADLS Gen2 Upload| D
    end

    subgraph "Azure Data Lake Storage Gen2"
        D[(ADLS Gen2<br/>Raw Images)]
    end

    subgraph "Azure Databricks Lakehouse"
        E[Autoloader<br/>Streaming] -->|Binary Files| F[Bronze Delta]
        OCR[Azure AI Document Intelligence] <-->|OCR Parse| E
        G[Global Index Ingestion] -->|FAO + World Bank| GI[commodity_indices<br/>Gold Table]

        F -->|Clean + Type| H[Silver Delta]
        H -->|Temporal Join + Volatility| I[Gold Delta<br/>food_security_summary]
        GI --> I

        I --> AN[Anomaly Detection<br/>Z-score > 2.0]
        AN --> AL[food_stress_alerts]
        AL --> NOTIFY[Alerting<br/>Teams / Email]

        I --> ML[Prophet Forecasting<br/>All Commodities]
        ML --> FC[price_forecasts]

        subgraph "Governance"
            UC[Unity Catalog] --- H
            UC --- I
            MLF[MLflow Registry] --- ML
        end
    end

    subgraph "Orchestration"
        ADF[Azure Data Factory] -->|Triggers notebooks, SQL, and wheel tasks| E
        ADF --> G
        ADF --> I
    end

    subgraph "Consumers"
        I --> BIV[BI Star-Schema Views<br/>agroguard.bi]
        AL --> BIV
        FC --> BIV
        BIV --> PBI[Power BI<br/>DirectQuery / Import]
        BIV --> DASH[Databricks SQL<br/>Command Center]
    end
```

## 🚀 Key Features

| Feature | Description |
|---------|-------------|
| **Automated OCR Ingestion** | Autoloader streams new market-price images from ADLS; Azure AI Document Intelligence extracts structured rows |
| **Global Index Fusion** | FAO FPMA & World Bank commodity data is fetched daily and MERGED into Gold for local-vs-global comparison |
| **Temporal Joins** | Silver prices are broadcast-joined with global indices on `(commodity, date)` to compute volatility |
| **Anomaly Detection** | 30-day rolling Z-scores per commodity × market; alerts MERGED (deduplicated) into `food_stress_alerts` |
| **Multi-Commodity Forecasting** | Prophet trains on every commodity (≥ 60 data points), forecasts 30 days, persists to `price_forecasts` |
| **Row-Level Security** | Unity Catalog RLS filter on `region` restricts Silver data to authorised analyst groups |
| **ADF Orchestration** | Azure Data Factory coordinates governance, ingestion, transforms, alerts, and maintenance in a daily job flow |
| **Downstream Alerting** | Critical food-stress events trigger notifications via Azure Logic Apps / Microsoft Teams webhooks |
| **6 Dashboard Queries** | KPI alerts, price trends, heatmap, global gap, forecast overview, regional summary |
| **Power BI Integration** | Star-schema BI views (dim/fact), semantic model (.bim) with DAX measures, automated refresh, real-time streaming tiles |

## 📂 Project Structure

```
AgroGuard/
├── agroguard/                    # Python package (wheel entry-points)
│   ├── __init__.py
│   ├── anomaly_detection.py
│   ├── ml_forecasting.py
│   ├── ingestion_global_indices.py
│   └── satellite/flood/          # Sample Sentinel-1 flood chip + U-Net loop
├── tests/                        # Unit tests (pytest)
│   ├── test_ocr_utility.py       # OCR parsing & HTTP mocking
│   ├── test_ingestion.py         # _safe_float & key mapping
│   └── test_global_indices.py    # Date parsing
├── .github/workflows/ci.yml      # CI/CD – lint, test, build wheel
│
├── ingestion_bronze.py           # Autoloader + OCR → Bronze Delta
├── ingestion_global_indices.py   # FAO / World Bank → Gold indices
├── ocr_utility.py                # Azure AI Document Intelligence wrapper
├── transformation_silver_gold.py # Streaming Bronze→Silver + batch Gold MERGE
├── dlt_pipeline.py               # Delta Live Tables alternative pipeline
├── anomaly_detection.py          # Z-score food-stress detection (MERGE)
├── ml_forecasting.py             # Prophet per-commodity + MLflow + Gold persist
├── alerting.py                   # Downstream notifications (Teams / Logic Apps)
├── table_maintenance.py          # VACUUM + OPTIMIZE + ANALYZE automation
├── powerbi_export.py             # Power BI refresh, push alerts, BI diagnostics
├── bi_views.sql                  # Star-schema views for Power BI (dim_ + fact_)
├── powerbi/                      # Power BI assets
│   ├── AgroGuard_SemanticModel.bim  # Tabular model (XMLA-deployable)
│   └── README_PowerBI.md            # Connection & setup guide
│
├── setup_unity_catalog.sql       # Catalog, schemas, tables, RLS, grants
├── azure_data_factory_orchestration.md # Azure Data Factory orchestration plan
├── dashboard_queries.sql         # 6 Databricks SQL dashboard queries
├── workflow_config.json          # Databricks Workflow job definition
├── pyproject.toml                # Python packaging (wheel build)
└── .gitignore
```

## 🛠 Getting Started

### Prerequisites
- Azure Databricks workspace with **Unity Catalog** enabled
- Azure Data Lake Storage Gen2 (`agrostorage`) with a `raw` container
- Azure AI Document Intelligence resource
- Databricks secrets scope `agroguard` with the following keys:
  - `doc-intel-endpoint` — Azure AI Document Intelligence endpoint URL
  - `doc-intel-key` — Azure AI Document Intelligence API key
  - `teams-webhook-url` — Microsoft Teams Incoming Webhook URL (for alerting)
  - `logic-app-url` — Azure Logic Apps HTTP trigger URL (for email alerting)

### 1. Deploy governance
Run `setup_unity_catalog.sql` in a Databricks SQL warehouse to create the catalog, schemas, tables, RLS, and grants.

### 2. Build & upload the wheel
```bash
pip install build
python -m build --wheel
# Upload dist/agroguard-0.1.0-py3-none-any.whl → dbfs:/libs/
databricks fs cp dist/agroguard-0.1.0-py3-none-any.whl dbfs:/libs/
```

### 3. Create the Databricks Job
Import `workflow_config.json` via the Databricks Jobs API or UI to create the daily end-to-end pipeline.

### 3b. Wire Azure Data Factory
Use ADF to trigger the Databricks workflow tasks in order: governance, global indices ingestion, OCR bronze ingestion, medallion transforms, anomaly detection, model training, alerting, and maintenance.

See [azure_data_factory_orchestration.md](azure_data_factory_orchestration.md) for the concrete orchestration mapping.

### 4. Run tests locally
```bash
pip install -e ".[dev]"
pytest tests/ -v
```

## ⚙️ Daily Pipeline (Workflow)

```
Azure Data Factory
    └── Orchestrates Databricks workflow tasks
        ├── Setup_Governance
        ├── Ingest_Global_Indices   (FAO / World Bank → Gold)
        └── Ingest_And_OCR          (ADLS images → Bronze)
            └── Transform_Silver_Gold   (Bronze→Silver→Gold)
                ├── Anomaly_Detection   (→ food_stress_alerts)
                │       └── Send_Alerts  (Teams / Logic Apps)
                └── Model_Training      (→ price_forecasts)
                    └── Table_Maintenance  (OPTIMIZE / VACUUM / ANALYZE)
```

Triggered daily, with email notifications on failure.

## 📈 Dashboard Queries

| # | Query | Description |
|---|-------|-------------|
| 1 | Active Alerts KPI | Count + peak Z-score for today |
| 2 | Price Trends | Min price vs 28-day moving avg for Tomato/Potato/Onion |
| 3 | Heatmap | Avg Z-score by commodity × market |
| 4 | Global vs Local Gap | Normalised local index vs FAO index (90 days) |
| 5 | Forecast Overview | Prophet 30-day predictions per commodity |
| 6 | Regional Summary | Alert counts and peak Z-score by region |

## Satellite flood sample

A separate pillar from the price pipeline. `agroguard/satellite/flood/` holds one synthetic Sentinel-1-like chip (VV, VH, water mask). It is not a Moroccan scene and not a Sen1Floods11 tile. Open water is the dark VH return.

| Stage | ETCI / NASA IMPACT | DLI / this repo |
|-------|-------------------|-----------------|
| Ingest | Sentinel-1 GeoTIFF, VV+VH combine | [`sample_chip.py`](agroguard/satellite/flood/sample_chip.py) → `chip.npz` |
| Clean | Swath gaps, polarimetry tiles, before/after masks | Synthetic mask on chip (demo) |
| Train | Stratified sampling, aug + TTA D4, PyTorch/timm | [`train.py --sample`](agroguard/satellite/flood/train.py), BCE+Dice U-Net |
| Infer | Probability map + **CRF** (`pydensecrf`) | [`infer.py`](agroguard/satellite/flood/infer.py) → JSON; CRF stub in [`postprocess.py`](agroguard/satellite/flood/postprocess.py) |
| Phase 2 | 66k tiles, citizen labels | [`preprocess.py`](agroguard/satellite/flood/preprocess.py), [`augment.py`](agroguard/satellite/flood/augment.py), Sen1Floods11 `gs://sen1floods11` |

References: [ETCI code](https://bit.ly/etci-code), Sen1Floods11, NVIDIA DLI geospatial flood detection, WorldFloods / UNOSAT (SOTA context in IMPACT slides).

The command center's `/0.7` Flood view reads [`web/flood_sample.json`](web/flood_sample.json) (probability grid plus **VV | VH | Combined | Mask** preview strip). Regenerate it with:

```bash
python -m agroguard.satellite.flood.infer
```

That writes a VH-threshold map. To run the U-Net sample loop (a few CPU steps, not a real training run) install the extra and pass the checkpoint through:

```bash
pip install -e ".[satellite]"
python -m agroguard.satellite.flood.train --sample
python -m agroguard.satellite.flood.infer --checkpoint agroguard/satellite/flood/checkpoints/sample.pt
```

Walk through the same flow in [`notebooks/flood_sample.ipynb`](notebooks/flood_sample.ipynb). Marketing layer: [`web/satellite.html`](web/satellite.html).

`encoder_weights` in `config.yaml` stays unset so the sample loop does not download ImageNet weights. A later full run can point at Sen1Floods11 (`gs://sen1floods11`) and set `encoder_weights: imagenet`. That download is not part of this repo.

## 📊 Monitoring & Maintenance

- **Table maintenance** (`table_maintenance.py`) runs `OPTIMIZE`, `VACUUM`, and `ANALYZE` across all Delta tables
- **Alerting** (`alerting.py`) sends Teams/email notifications when new food-stress alerts exceed configurable thresholds

## 📊 Power BI Integration

AgroGuard includes a full **star-schema BI layer** for Power BI:

| Component | File | Description |
|-----------|------|-------------|
| BI Views | [bi_views.sql](bi_views.sql) | 3 dimensions + 3 fact tables + 2 KPI aggregates in `agroguard.bi` |
| Semantic Model | [powerbi/AgroGuard_SemanticModel.bim](powerbi/AgroGuard_SemanticModel.bim) | Pre-built tabular model with DAX measures, relationships, and calendar hierarchy |
| Export Helper | [powerbi_export.py](powerbi_export.py) | Trigger refresh, push real-time alerts, verify view health |
| Setup Guide | [powerbi/README_PowerBI.md](powerbi/README_PowerBI.md) | Step-by-step connection & deployment instructions |

Connect Power BI Desktop → **Get Data** → **Azure Databricks** → select `agroguard.bi.*` views → relationships auto-detect.

See [powerbi/README_PowerBI.md](powerbi/README_PowerBI.md) for full details.
