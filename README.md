<div align="center">

# AgroGuard

**Morocco wholesale food-price intelligence on Azure Databricks, with an optional Sentinel-1 flood analytics track.**

Lakehouse ingestion, OCR, global index fusion, anomaly detection, Prophet forecasting, Power BI, and a static command center — plus a reproducible SAR flood sample for portfolio and research alignment (NVIDIA DLI / NASA ETCI).

[![CI](https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml/badge.svg)](https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Package](https://img.shields.io/badge/package-agroguard_0.1.0-2b5945)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

<img src="food_dashboard.jpeg" alt="AgroGuard dashboard preview" width="720" />

[Quick start](#quick-start) ·
[Architecture](#architecture) ·
[Technology map](#technology-map) ·
[Deploy on Azure](#deploy-on-azure) ·
[Documentation](#documentation)

</div>

---

## Table of contents

- [Overview](#overview)
- [What this repository delivers](#what-this-repository-delivers)
- [Quick start](#quick-start)
- [Technology map](#technology-map)
- [Architecture](#architecture)
- [Data & analytics surface](#data--analytics-surface)
- [Satellite flood module](#satellite-flood-module)
- [Repository structure](#repository-structure)
- [Deploy on Azure](#deploy-on-azure)
- [Operations](#operations)
- [Documentation](#documentation)
- [Author](#author)

---

## Overview

Moroccan food markets produce **heterogeneous price signals**: paper dashboards photographed in wholesale markets, global commodity indices (FAO, World Bank), and analyst need for **early stress detection** before retail impact.

AgroGuard models an **enterprise lakehouse** answer:

| Concern | Approach |
|--------|----------|
| Ingestion | ADLS Gen2 + Autoloader; OCR via Azure AI Document Intelligence |
| Modeling | Medallion Bronze → Silver → Gold on Delta Lake, governed by Unity Catalog |
| Intelligence | Rolling Z-score anomalies; Prophet forecasts registered in MLflow |
| Delivery | Databricks SQL BI views, Power BI semantic model, Teams / Logic Apps alerts |
| Experience | Static **command center** (`web/`) for demos and stakeholder narrative |

A **second pillar** (`agroguard/satellite/flood/`) demonstrates **Sentinel-1 VV/VH** flood segmentation patterns (VH threshold or small U-Net) feeding view `/0.7` — without coupling heavy GPU dependencies into the core wheel.

---

## What this repository delivers

| Area | Status | Notes |
|------|--------|--------|
| Medallion pipelines & SQL governance | **Production-oriented** | Notebooks/scripts, `setup_unity_catalog.sql`, ADF mapping |
| Python wheel & workflow entry points | **Implemented** | `detect_anomalies`, `train_forecasts`, `ingest_global_indices` |
| Power BI layer | **Implemented** | `bi_views.sql`, `.bim`, setup guide |
| Web command center | **Demo** | Indicative KPIs; Gold tables remain source of truth |
| Satellite flood sample | **Demo / research** | Synthetic chip; Sen1Floods11 documented, not bundled |
| Cross-pillar flood × price alerts | **Roadmap** | Business logic described in architecture docs |

---

## Quick start

### Local UI (no Azure account)

```bash
git clone https://github.com/achrafS133/AgroGuard.git
cd AgroGuard/web
python -m http.server 8765
```

| Surface | URL | Design system |
|---------|-----|----------------|
| Command center | http://localhost:8765/index.html — press **7** or `#flood` for SAR view | [`DESIGN.md`](DESIGN.md) |
| Satellite vitrine | http://localhost:8765/satellite.html | [`DESIGN-NVIDIA.md`](DESIGN-NVIDIA.md) |

### Local development & tests

```bash
cd AgroGuard
pip install -e ".[dev]"
pytest tests/ -v
```

Optional satellite extra (PyTorch; not required for CI default):

```bash
pip install -e ".[dev,satellite]"
python -m agroguard.satellite.flood.infer
```

---

## Technology map

Icons summarize the **intended platform**; the table states how each item is used in AgroGuard.

### Platform logos

Logos are **committed in the repo** ([`docs/architecture/icons/`](docs/architecture/icons/)) so GitHub README and pipeline SVGs render reliably (GitHub blocks external URLs inside SVG).

<p align="center">
  <img src="docs/architecture/icons/microsoftazure.svg" width="40" height="40" alt="Azure" title="Azure" />
  <img src="docs/architecture/icons/adf.svg" width="40" height="40" alt="Azure Data Factory" />
  <img src="docs/architecture/icons/databricks.svg" width="40" height="40" alt="Databricks" />
  <img src="docs/architecture/icons/apachespark.svg" width="40" height="40" alt="Delta Lake / Spark" />
  <img src="docs/architecture/icons/mlflow.svg" width="40" height="40" alt="MLflow" />
  <img src="docs/architecture/icons/powerbi.svg" width="40" height="40" alt="Power BI" />
  <img src="docs/architecture/icons/python.svg" width="40" height="40" alt="Python" />
  <img src="docs/architecture/icons/githubactions.svg" width="40" height="40" alt="GitHub Actions" />
  <img src="docs/architecture/icons/pytorch.svg" width="40" height="40" alt="PyTorch" />
  <img src="docs/architecture/icons/nvidia.svg" width="40" height="40" alt="NVIDIA" />
  <img src="docs/architecture/icons/googlecloud.svg" width="40" height="40" alt="Google Cloud" />
  <img src="docs/architecture/icons/microsoftteams.svg" width="40" height="40" alt="Microsoft Teams" />
  <img src="docs/architecture/icons/sentinel.svg" width="40" height="40" alt="Sentinel-1" />
  <img src="docs/architecture/icons/fao.svg" width="40" height="40" alt="FAO FPMA" />
</p>

| Technology | Role in AgroGuard | Status |
|------------|-------------------|--------|
| **Azure Data Lake Storage Gen2** | Raw market images (`agrostorage`) | Production target |
| **Azure Data Factory** | Daily orchestration of Databricks workflow | Production target |
| **Azure Databricks** | Lakehouse compute, jobs, SQL warehouse | Production target |
| **Delta Lake** | Bronze / Silver / Gold tables | Production target |
| **Unity Catalog** | Catalog, grants, **RLS** on region | Production target |
| **Autoloader** | Streaming binary ingest from ADLS | Production target |
| **Azure AI Document Intelligence** | OCR for dashboard images | Production target |
| **FAO FPMA & World Bank APIs** | Global commodity indices → Gold | Production target |
| **Prophet** | Multi-commodity 30-day forecasts | Production target |
| **MLflow** | Experiment tracking & model registry | Production target |
| **Azure Logic Apps / Microsoft Teams** | Downstream alerting webhooks | Production target |
| **Power BI** | Star-schema semantic model & dashboards | Production target |
| **GitHub Actions** | Lint, test, wheel build | Implemented |
| **Sentinel-1 (VV/VH)** | Flood extent semantics | Demo chip |
| **PyTorch + U-Net (ResNet34)** | Sample segmentation loop | Optional extra |
| **Sen1Floods11 (`gs://sen1floods11`)** | Full training dataset | Documented / phase 2 |
| **NASA ETCI / NVIDIA DLI** | Pipeline design references | Patterns & stubs |
| **rasterio / GDAL** | GeoTIFF preprocess | [`preprocess.py`](agroguard/satellite/flood/preprocess.py) stub |
| **pydensecrf** | CRF post-processing | [`postprocess.py`](agroguard/satellite/flood/postprocess.py) stub |

Editable **white-mode** architecture exports: [`docs/eraser-agroguard-prompts.md`](docs/eraser-agroguard-prompts.md) (Eraser).

---

## Architecture

Two pillars share product story but **different install surfaces** (`pip install -e .` vs `.[satellite]`).

<p align="center">
  <img src="docs/architecture/agroguard-overview.svg" alt="Dual-pillar overview with tool logos" width="100%" />
</p>

<p align="center">
  <img src="docs/architecture/agroguard-lakehouse-pipeline.svg" alt="Lakehouse pipeline with Azure, Databricks, Delta, MLflow, Power BI logos" width="100%" />
</p>

<p align="center">
  <img src="docs/architecture/agroguard-satellite-pipeline.svg" alt="Satellite flood pipeline with ESA, NVIDIA, PyTorch, GCS logos" width="100%" />
</p>

### Pillar A — Food-price lakehouse

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#f7f7f7', 'primaryTextColor': '#1e2124', 'primaryBorderColor': '#cccccc', 'lineColor': '#767676', 'secondaryColor': '#ffffff'}}}%%
flowchart TB
  subgraph src [Sources]
    FAO[FAO FPMA]
    WB[World Bank]
    IMG[Market images]
  end
  subgraph az [Azure]
    ADLS[(ADLS Gen2)]
    ADF[Data Factory]
    DBX[Databricks]
    OCR[Document Intelligence]
  end
  subgraph med [Medallion]
    B[Bronze]
    S[Silver]
    G[Gold]
  end
  subgraph intel [Intelligence]
    AN[Anomalies]
    FC[Forecasts]
  end
  subgraph cons [Consumers]
    PBI[Power BI]
    WEB[Command center]
    ALR[Alerts]
  end
  FAO --> G
  WB --> G
  IMG --> ADLS
  ADF --> DBX
  ADLS --> DBX
  DBX --> OCR --> B --> S --> G
  G --> AN --> ALR
  G --> FC
  G --> PBI
  G --> WEB
```

**Daily workflow (conceptual):** governance → global indices → OCR bronze → Silver/Gold transform → anomaly detection → alerting → Prophet training → table maintenance. See [`workflow_config.json`](workflow_config.json) and [`azure_data_factory_orchestration.md`](azure_data_factory_orchestration.md).

### Pillar B — Flood SAR (sample)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#f7f7f7', 'primaryTextColor': '#1e2124', 'primaryBorderColor': '#cccccc', 'lineColor': '#767676'}}}%%
flowchart LR
  S1[VV / VH] --> P[Preprocess]
  P --> T[Tiles / chip]
  T --> M[Train U-Net]
  T --> I[Infer]
  I --> J[flood_sample.json]
  J --> U["/0.7 UI"]
```

---

## Data & analytics surface

### Gold-layer outcomes (target)

| Artifact | Purpose |
|----------|---------|
| `food_security_summary` | Joined local prices, volatility, global gap |
| `commodity_indices` | FAO / World Bank merged indices |
| `food_stress_alerts` | Deduplicated Z-score alerts |
| `price_forecasts` | Prophet 30-day horizons per commodity |
| `agroguard.bi.*` | Star-schema views for Power BI |

### SQL dashboard pack

Six warehouse queries in [`dashboard_queries.sql`](dashboard_queries.sql) — alerts KPI, trends, heatmap, global gap, forecast overview, regional summary.

---

## Satellite flood module

Package path: [`agroguard/satellite/flood/`](agroguard/satellite/flood/).

| Stage | Reference pipeline (ETCI / DLI) | This repo |
|-------|----------------------------------|-----------|
| Ingest | Sentinel-1 GeoTIFF, dual-pol | [`sample_chip.py`](agroguard/satellite/flood/sample_chip.py) |
| Train | Stratified tiles, aug, TTA | [`train.py --sample`](agroguard/satellite/flood/train.py) |
| Infer | Probability + optional CRF | [`infer.py`](agroguard/satellite/flood/infer.py) |
| UI | Polarimetry strip + map | [`web/flood_sample.json`](web/flood_sample.json), [`web/app.js`](web/app.js) |

**Regenerate map (VH threshold):**

```bash
python -m agroguard.satellite.flood.infer
```

**U-Net sample path:**

```bash
pip install -e ".[satellite]"
python -m agroguard.satellite.flood.train --sample
python -m agroguard.satellite.flood.infer \
  --checkpoint agroguard/satellite/flood/checkpoints/sample.pt
```

Notebook walkthrough: [`notebooks/flood_sample.ipynb`](notebooks/flood_sample.ipynb).  
External references: [ETCI code](https://bit.ly/etci-code), Sen1Floods11, NVIDIA DLI geospatial materials.

---

## Repository structure

```
AgroGuard/
├── agroguard/                    # Installable package (wheel)
│   ├── anomaly_detection.py
│   ├── ml_forecasting.py
│   ├── ingestion_global_indices.py
│   └── satellite/flood/          # SAR sample (optional [satellite] extra)
├── web/                          # Command center + satellite vitrine
├── notebooks/
├── docs/architecture/            # Versioned white-mode SVG diagrams
├── powerbi/
├── tests/
├── setup_unity_catalog.sql
├── dashboard_queries.sql
├── bi_views.sql
├── workflow_config.json
└── azure_data_factory_orchestration.md
```

---

## Deploy on Azure

### Prerequisites

- Databricks workspace with **Unity Catalog**
- ADLS Gen2 account (`agrostorage`, container `raw`)
- Azure AI **Document Intelligence** resource
- Databricks secret scope `agroguard`:

| Secret key | Purpose |
|------------|---------|
| `doc-intel-endpoint` | Document Intelligence URL |
| `doc-intel-key` | API key |
| `teams-webhook-url` | Teams incoming webhook |
| `logic-app-url` | Logic App HTTP trigger (email) |

### Steps

1. **Governance** — execute [`setup_unity_catalog.sql`](setup_unity_catalog.sql) in a SQL warehouse.
2. **Package** — `python -m build --wheel` and upload to `dbfs:/libs/`.
3. **Jobs** — import [`workflow_config.json`](workflow_config.json) into Databricks Workflows.
4. **Orchestration** — wire ADF activities per [`azure_data_factory_orchestration.md`](azure_data_factory_orchestration.md).
5. **BI** — follow [`powerbi/README_PowerBI.md`](powerbi/README_PowerBI.md).

Never commit `.env`, keys, or PEM files; see [`.gitignore`](.gitignore).

---

## Operations

| Concern | Module |
|---------|--------|
| Table housekeeping | [`table_maintenance.py`](table_maintenance.py) — OPTIMIZE, VACUUM, ANALYZE |
| Alert fan-out | [`alerting.py`](alerting.py) — Teams / Logic Apps |
| Power BI refresh | [`powerbi_export.py`](powerbi_export.py) |

Failures in the Databricks job should surface via your workspace notification settings; ADF provides the scheduling boundary.

---

## Documentation

| Document | Description |
|----------|-------------|
| [`DESIGN.md`](DESIGN.md) | Command center visual system (ops UI) |
| [`DESIGN-NVIDIA.md`](DESIGN-NVIDIA.md) | Satellite vitrine tokens |
| [`docs/eraser-agroguard-prompts.md`](docs/eraser-agroguard-prompts.md) | Eraser diagram prompts (light theme) |
| [`azure_data_factory_orchestration.md`](azure_data_factory_orchestration.md) | ADF ↔ Databricks mapping |
| [`powerbi/README_PowerBI.md`](powerbi/README_PowerBI.md) | Semantic model deployment |

---

## Author

**Achraf** — [github.com/achrafS133/AgroGuard](https://github.com/achrafS133/AgroGuard)

AgroGuard is structured as a **senior portfolio / PFE-grade** data platform: production patterns on Azure, clear separation between lakehouse delivery and geospatial ML experiments, and CI-tested Python packaging.

If this work informs your own deployment, consider starring the repository and citing the ETCI / Sen1Floods11 references when extending the SAR pillar.