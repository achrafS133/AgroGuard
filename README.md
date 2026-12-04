<div align="center">

# AgroGuard

**Morocco wholesale food-price intelligence on Azure Databricks, with an optional Sentinel-1 flood analytics track.**

Lakehouse ingestion, OCR, global index fusion, anomaly detection, Prophet forecasting, Power BI, and a static command center — plus a reproducible SAR flood sample for portfolio and research alignment (NVIDIA DLI / NASA ETCI).

[![CI](https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml/badge.svg)](https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Package](https://img.shields.io/badge/package-agroguard_0.1.0-2b5945)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

<img src="docs/architecture/agroguard-hero.jpg" alt="AgroGuard — Food Security Lakehouse and Geospatial" width="900" />

<br/>



[Quick start](#quick-start) ·
[Product UI](#product-ui) ·
[Architecture](docs/ARCHITECTURE.md) ·
[Technology map](#technology-map) ·
[Deploy on Azure](#deploy-on-azure) ·
[Documentation](#documentation)

</div>

---

## Table of contents

- [Overview](#overview)
- [What this repository delivers](#what-this-repository-delivers)
- [Product UI](#product-ui)
- [Quick start](#quick-start)
- [Technology map](#technology-map)
- [Architecture](docs/ARCHITECTURE.md)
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
| Medallion pipelines & SQL governance | **Production-oriented** | `databricks/notebooks`, `databricks/sql`, ADF mapping |
| Python wheel & workflow entry points | **Implemented** | `detect_anomalies`, `train_forecasts`, `ingest_global_indices` |
| Power BI layer | **Implemented** | `databricks/sql/bi_views.sql`, `.bim`, setup guide |
| Web command center | **Demo** | Indicative KPIs; Gold tables remain source of truth |
| Satellite flood sample | **Demo / research** | Live CDSE Sentinel-1 multi-city AOIs + synthetic sample; Sen1Floods11 documented, not bundled |
| Cross-pillar flood × price alerts | **Roadmap** | Business logic described in architecture docs |

---

## Product UI

NVIDIA DLI-inspired command center (`web/`) — black canvas, `#76B900` accents. Screenshots below are the **demo** surface; KPIs come from a Gold-shaped snapshot in `web/data.js` until you wire live warehouse / market feeds.

<p align="center">
  <img src="docs/screenshots/command-center-alerts.png" alt="Command center — Alerts (/0.1)" width="900" />
  <br/><em>Alerts — wholesale stress σ across Moroccan markets</em>
</p>

<p align="center">
  <img src="docs/screenshots/command-center-flood.png" alt="Command center — Flood SAR (/0.7)" width="900" />
  <br/><em>Flood — Sentinel-1 VV / VH / Combined / mask + probability map</em>
</p>

<p align="center">
  <img src="docs/screenshots/satellite-vitrine.png" alt="Satellite geospatial vitrine" width="900" />
  <br/><em>Satellite vitrine — geospatial pillar landing</em>
</p>

### Live Sentinel-1 AOIs (Morocco)

Each city loads its own CDSE chip + VH water-line mask in `/0.7 Flood` (switch via the AOI rail). Screenshots captured from the command center with live `flood_live_*.json`.

| AOI | Flooded (VH proxy) | Screenshot |
|-----|--------------------|------------|
| Sebou / Gharb (Kénitra) | 42.0% | [flood-aoi-sebou.png](docs/screenshots/flood-aoi-sebou.png) |
| Casablanca | 29.7% | [flood-aoi-casa.png](docs/screenshots/flood-aoi-casa.png) |
| Rabat–Salé | 52.3% | [flood-aoi-rabat.png](docs/screenshots/flood-aoi-rabat.png) |
| Marrakech | 49.1% | [flood-aoi-marrakech.png](docs/screenshots/flood-aoi-marrakech.png) |
| Fès | 61.5% | [flood-aoi-fes.png](docs/screenshots/flood-aoi-fes.png) |
| Agadir / Souss | 49.3% | [flood-aoi-agadir.png](docs/screenshots/flood-aoi-agadir.png) |
| Tanger | 44.9% | [flood-aoi-tanger.png](docs/screenshots/flood-aoi-tanger.png) |
| Oujda | 60.6% | [flood-aoi-oujda.png](docs/screenshots/flood-aoi-oujda.png) |
| Meknès | 58.5% | [flood-aoi-meknes.png](docs/screenshots/flood-aoi-meknes.png) |

<p align="center">
  <img src="docs/screenshots/flood-aoi-sebou.png" alt="Flood AOI — Sebou / Gharb" width="440" />
  <img src="docs/screenshots/flood-aoi-casa.png" alt="Flood AOI — Casablanca" width="440" />
</p>
<p align="center">
  <img src="docs/screenshots/flood-aoi-rabat.png" alt="Flood AOI — Rabat–Salé" width="440" />
  <img src="docs/screenshots/flood-aoi-marrakech.png" alt="Flood AOI — Marrakech" width="440" />
</p>
<p align="center">
  <img src="docs/screenshots/flood-aoi-fes.png" alt="Flood AOI — Fès" width="440" />
  <img src="docs/screenshots/flood-aoi-agadir.png" alt="Flood AOI — Agadir / Souss" width="440" />
</p>
<p align="center">
  <img src="docs/screenshots/flood-aoi-tanger.png" alt="Flood AOI — Tanger" width="440" />
  <img src="docs/screenshots/flood-aoi-oujda.png" alt="Flood AOI — Oujda" width="440" />
</p>
<p align="center">
  <img src="docs/screenshots/flood-aoi-meknes.png" alt="Flood AOI — Meknès" width="440" />
</p>

Local preview: `cd web && python -m http.server 8765` → [index.html](http://localhost:8765/index.html) · [satellite.html](http://localhost:8765/satellite.html)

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
| Command center | http://localhost:8765/index.html — press **7** or `#flood` for SAR view | [`docs/DESIGN-NVIDIA.md`](docs/DESIGN-NVIDIA.md) |
| Satellite vitrine | http://localhost:8765/satellite.html | [`docs/DESIGN-NVIDIA.md`](docs/DESIGN-NVIDIA.md) |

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

### Stack (badges — visible on GitHub dark mode)

| Cloud & lakehouse | ML & BI | Geospatial & delivery |
|-------------------|---------|------------------------|
| ![Azure](https://img.shields.io/badge/Azure-0078D4?style=flat-square&logo=microsoftazure&logoColor=white) ![Databricks](https://img.shields.io/badge/Databricks-FF3621?style=flat-square&logo=databricks&logoColor=white) ![Delta](https://img.shields.io/badge/Delta_Lake-E25A1C?style=flat-square&logo=apachespark&logoColor=white) | ![MLflow](https://img.shields.io/badge/MLflow-0194E2?style=flat-square&logo=mlflow&logoColor=white) ![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=flat-square&logo=powerbi&logoColor=black) ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) | ![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white) ![NVIDIA](https://img.shields.io/badge/NVIDIA-76B900?style=flat-square&logo=nvidia&logoColor=white) ![GCS](https://img.shields.io/badge/Sen1Floods11-4285F4?style=flat-square&logo=googlecloud&logoColor=white) |
| ![ADF](https://img.shields.io/badge/Data_Factory-0078D4?style=flat-square&logo=microsoftazure&logoColor=white) ![Teams](https://img.shields.io/badge/Teams-6264A7?style=flat-square&logo=microsoftteams&logoColor=white) ![GH Actions](https://img.shields.io/badge/CI-2088FF?style=flat-square&logo=githubactions&logoColor=white) | ![Prophet](https://img.shields.io/badge/Prophet-0866FF?style=flat-square&logo=meta&logoColor=white) ![Doc Intel](https://img.shields.io/badge/Document_Intelligence-0078D4?style=flat-square&logo=microsoftazure&logoColor=white) | ![Sentinel-1](https://img.shields.io/badge/Sentinel--1-003247?style=flat-square) ![FAO](https://img.shields.io/badge/FAO_FPMA-009FDA?style=flat-square) |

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

---

## Architecture

**Architecture docs (start here):** [**docs/ARCHITECTURE.md**](docs/ARCHITECTURE.md)

**Azure platform architecture** (official Azure icons — generated in-repo):

<p align="center">
  <img src="docs/architecture/agroguard-azure-architecture.png" alt="AgroGuard Azure architecture" width="100%" />
</p>

- Regenerate: `python scripts/generate_azure_architecture.py`
- Blueprint for [Azure Diagrams](https://azurediagrams.com/): [`docs/architecture/azure-diagrams-blueprint.md`](docs/architecture/azure-diagrams-blueprint.md)
- Icons pack: [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/icons/)

| Figure | Content |
|--------|---------|
| [System context](docs/architecture/agroguard-system-context.png) | Two pillars overview |
| [Lakehouse architecture](docs/architecture/agroguard-lakehouse-architecture.png) | Sources → medallion → consumption |
| [Orchestration pipeline](docs/architecture/agroguard-orchestration-pipeline.png) | `workflow_config.json` task DAG |
| [Satellite architecture](docs/architecture/agroguard-satellite-architecture.png) | SAR module phases |

Export from Azure Diagrams → save as `docs/architecture/agroguard-azure-architecture.png` when ready.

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

Six warehouse queries in [`databricks/sql/dashboard_queries.sql`](databricks/sql/dashboard_queries.sql) — alerts KPI, trends, heatmap, global gap, forecast overview, regional summary.

---

## Satellite flood module

Package path: [`agroguard/satellite/flood/`](agroguard/satellite/flood/).  
Live Morocco AOIs (Sebou, Casa, Rabat, Marrakech, Fès, Agadir, Tanger, Oujda, Meknès): screenshots in [Product UI](#live-sentinel-1-aois-morocco); regenerate with `infer.py --live --all-cities` after CDSE OAuth in `.env`.

| Stage | Reference pipeline (ETCI / DLI) | This repo |
|-------|----------------------------------|-----------|
| Ingest | Sentinel-1 GeoTIFF, dual-pol | CDSE Process API + [`sample_chip.py`](agroguard/satellite/flood/sample_chip.py) |
| Train | Stratified tiles, aug, TTA | [`train.py --sample`](agroguard/satellite/flood/train.py) |
| Infer | Probability + optional CRF | [`infer.py`](agroguard/satellite/flood/infer.py) (`--live`, `--city`, `--all-cities`) |
| UI | Polarimetry strip + map | `web/flood_live_*.json`, [`web/app.js`](web/app.js) |

**Regenerate map (VH threshold / sample):**

```bash
python -m agroguard.satellite.flood.infer
```

**Live multi-city chips (CDSE):**

```bash
python -m agroguard.satellite.flood.infer --live --all-cities
# optional: python scripts/shot_flood_aois.py   # refresh docs/screenshots/flood-aoi-*.png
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
├── agroguard/                 # Python package (wheel) — OCR, ML, satellite
├── databricks/
│   ├── notebooks/             # Job sources (ingest, transform, alerts, DLT)
│   ├── sql/                   # Unity Catalog, BI views, dashboard queries
│   └── jobs/workflow_config.json
├── web/                       # Command center + satellite vitrine
├── docs/                      # Architecture, design, ADF, Power BI guides
├── assets/                    # Sample images / dashboard PNG
├── scripts/                   # Local tooling (architecture PNG, Power BI helpers)
├── notebooks/                 # flood_sample.ipynb
├── powerbi/                   # Semantic model (.bim)
└── tests/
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

1. **Governance** — execute [`databricks/sql/setup_unity_catalog.sql`](databricks/sql/setup_unity_catalog.sql) in a SQL warehouse.
2. **Package** — `python -m build --wheel` and upload to `dbfs:/libs/`.
3. **Jobs** — import [`databricks/jobs/workflow_config.json`](databricks/jobs/workflow_config.json) into Databricks Workflows.
4. **Orchestration** — wire ADF activities per [`docs/azure_data_factory_orchestration.md`](docs/azure_data_factory_orchestration.md).
5. **BI** — follow [`docs/README_PowerBI.md`](docs/README_PowerBI.md).

Never commit `.env`, keys, or PEM files; see [`.gitignore`](.gitignore).

---

## Operations

| Concern | Module |
|---------|--------|
| Table housekeeping | [`databricks/notebooks/table_maintenance.py`](databricks/notebooks/table_maintenance.py) |
| Alert fan-out | [`databricks/notebooks/alerting.py`](databricks/notebooks/alerting.py) |
| Power BI refresh | [`scripts/powerbi_export.py`](scripts/powerbi_export.py) |

Failures in the Databricks job should surface via your workspace notification settings; ADF provides the scheduling boundary.

---

## Documentation

All guides live under [`docs/`](docs/README.md).

| Document | Description |
|----------|-------------|
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Pipeline architectures (lakehouse, orchestration, satellite) |
| [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) | Multi-source feeds, cadence rules, account checklist |
| [`docs/DESIGN-NVIDIA.md`](docs/DESIGN-NVIDIA.md) | Full web UI visual system (ops + satellite) |
| [`docs/DESIGN.md`](docs/DESIGN.md) | Historical Palantir analysis (archive) |
| [`docs/DESIGN-NVIDIA.md`](docs/DESIGN-NVIDIA.md) | Satellite vitrine tokens |
| [`docs/eraser-agroguard-prompts.md`](docs/eraser-agroguard-prompts.md) | Eraser / Azure Diagrams prompts |
| [`docs/azure_data_factory_orchestration.md`](docs/azure_data_factory_orchestration.md) | ADF ↔ Databricks mapping |
| [`docs/README_PowerBI.md`](docs/README_PowerBI.md) | Power BI semantic model deployment |

---

## Author

**ER-RAHOUTI ACHRAF** — Data & AI Engineer

<p align="center">
  <a href="https://www.linkedin.com/in/achraf-errahouti/">
    <img src="docs/architecture/agroguard-linkedin-qr.png" alt="QR code — LinkedIn Achraf Errahouti" width="180" />
  </a>
</p>
