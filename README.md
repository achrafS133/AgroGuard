<p align="center">
  <img src="food_dashboard.jpeg" alt="AgroGuard dashboard preview" width="720" />
</p>

<h1 align="center">AgroGuard</h1>
<p align="center"><strong>AI-driven food security for Morocco</strong> — lakehouse analytics, early stress alerts, and geospatial flood intelligence.</p>

<p align="center">
  <a href="https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml"><img src="https://github.com/achrafS133/AgroGuard/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python" /></a>
  <a href="docs/eraser-agroguard-prompts.md"><img src="https://img.shields.io/badge/diagrams-Eraser_light_mode-000000?style=flat-square" alt="Eraser prompts" /></a>
</p>

---

## Live demo (no cloud required)

```bash
cd web && python -m http.server 8765
```

| Surface | URL | Role |
|---------|-----|------|
| **Command center** | [index.html](http://localhost:8765/index.html) · `#flood` for `/0.7` | Palantir-style ops UI ([`DESIGN.md`](DESIGN.md)) |
| **Satellite vitrine** | [satellite.html](http://localhost:8765/satellite.html) | NVIDIA DLI marketing layer ([`DESIGN-NVIDIA.md`](DESIGN-NVIDIA.md)) |

---

## Technology stack

Official and planned tooling. **Solid** = implemented or wired in repo · **Outline** = roadmap / phase 2.

### Cloud, data & orchestration

<p align="center">
  <img src="https://cdn.simpleicons.org/microsoftazure/0078D4" alt="Azure" title="Azure" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/databricks/FF3621" alt="Databricks" title="Azure Databricks" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/apachespark/E25A1C" alt="Apache Spark" title="Delta Lake / Spark" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/Azure_Data_Factory-0078D4?style=flat-square&logo=microsoftazure&logoColor=white" alt="Azure Data Factory" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/ADLS_Gen2-0078D4?style=flat-square&logo=microsoftazure&logoColor=white" alt="ADLS Gen2" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/Unity_Catalog-FF3621?style=flat-square&logo=databricks&logoColor=white" alt="Unity Catalog" height="44" />
</p>

### AI, ML & analytics

<p align="center">
  <img src="https://cdn.simpleicons.org/microsoftazure/0078D4" alt="Azure AI" title="Azure AI Document Intelligence" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/meta/0866FF" alt="Prophet" title="Prophet forecasting" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/mlflow/0194E2" alt="MLflow" title="MLflow" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/powerbi/F2C811" alt="Power BI" title="Power BI" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/pytorch/EE4C2C" alt="PyTorch" title="PyTorch (satellite extra)" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/nvidia/76B900" alt="NVIDIA" title="NVIDIA DLI / ETCI patterns" height="44" />
</p>

### Geospatial & SAR (pillar B)

<p align="center">
  <img src="https://img.shields.io/badge/Sentinel--1-003247?style=flat-square" alt="Sentinel-1" title="Sentinel-1 SAR" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/googlecloud/4285F4" alt="Google Cloud" title="Sen1Floods11 on GCS" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/NASA_IMPACT_ETCI-0B3D91?style=flat-square" alt="ETCI" title="NASA IMPACT ETCI" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/rasterio-GDAL-5CA794?style=flat-square" alt="rasterio" title="GeoTIFF preprocess (phase 2)" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/CRF-pydensecrf-6C6C6C?style=flat-square" alt="CRF" title="Dense CRF post-process" height="44" />
</p>

### Integrations, delivery & quality

<p align="center">
  <img src="https://cdn.simpleicons.org/python/3776AB" alt="Python" title="Python package" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/githubactions/2088FF" alt="GitHub Actions" title="CI" height="44" />
  &nbsp;
  <img src="https://cdn.simpleicons.org/microsoftteams/6264A7" alt="Microsoft Teams" title="Teams webhooks" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/Azure_Logic_Apps-0066B8?style=flat-square&logo=microsoftazure&logoColor=white" alt="Logic Apps" title="Email / workflow alerting" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/FAO_FPMA-009FDA?style=flat-square" alt="FAO" title="FAO FPMA indices" height="44" />
  &nbsp;
  <img src="https://img.shields.io/badge/World_Bank-002244?style=flat-square" alt="World Bank" title="World Bank commodity API" height="44" />
</p>

---

## Architecture

AgroGuard splits **operations** (Moroccan wholesale prices on Databricks) from **satellite flood SAR** (Sentinel-1 sample, command-center `/0.7`). Both share the same product narrative but different runtimes (`pip install -e .` vs `.[satellite]`).

<p align="center">
  <img src="docs/architecture/agroguard-overview.svg" alt="AgroGuard dual-pillar architecture" width="100%" />
</p>

<p align="center">
  <img src="docs/architecture/agroguard-lakehouse-pipeline.svg" alt="AgroGuard daily lakehouse pipeline" width="100%" />
</p>

<p align="center">
  <sub>White-mode diagram (repo). For editable Eraser exports, see <a href="docs/eraser-agroguard-prompts.md">docs/eraser-agroguard-prompts.md</a>.</sub>
</p>

### Medallion lakehouse (pillar A)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#f7f7f7', 'primaryTextColor': '#1e2124', 'primaryBorderColor': '#aaaaaa', 'lineColor': '#767676', 'secondaryColor': '#ffffff', 'tertiaryColor': '#f7f7f7'}}}%%
flowchart LR
  subgraph sources [Sources]
    FAO[FAO FPMA API]
    WB[World Bank API]
    IMG[Market dashboard images]
  end
  subgraph storage [Azure storage]
    ADLS[(ADLS Gen2 raw)]
  end
  subgraph orch [Orchestration]
    ADF[Azure Data Factory]
  end
  subgraph lake [Databricks lakehouse]
    AL[Autoloader]
    OCR[Document Intelligence OCR]
    B[Bronze Delta]
    S[Silver Delta]
    G[Gold summary + indices]
    UC[Unity Catalog]
    AN[Anomaly Z-score]
    PR[Prophet + MLflow]
  end
  subgraph out [Consumers]
    PBI[Power BI]
    SQL[Databricks SQL / BI views]
    WEB[Web command center]
    ALR[Teams / Logic Apps]
  end
  FAO --> G
  WB --> G
  IMG --> ADLS
  ADF --> AL
  ADLS --> AL
  AL --> OCR --> B --> S --> G
  UC --- S
  UC --- G
  G --> AN --> ALR
  G --> PR
  G --> PBI
  G --> SQL
  G --> WEB
```

### Satellite flood pipeline (pillar B)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#f7f7f7', 'primaryTextColor': '#1e2124', 'primaryBorderColor': '#aaaaaa', 'lineColor': '#767676'}}}%%
flowchart LR
  S1[Sentinel-1 VV/VH] --> PRE[preprocess]
  PRE --> CHIP[chip / tiles]
  CHIP --> AUG[augment + stratified sample]
  AUG --> UNET[U-Net ResNet34]
  UNET --> INF[infer]
  INF --> CRF[CRF optional]
  CRF --> JSON[flood_sample.json]
  JSON --> UI[/0.7 Flood UI/]
  JSON --> VIT[satellite.html]
```

| Stage | ETCI / NASA IMPACT | This repository |
|-------|-------------------|-----------------|
| Ingest | GeoTIFF VV+VH | [`sample_chip.py`](agroguard/satellite/flood/sample_chip.py) |
| Clean | Gaps, masks | Synthetic demo mask |
| Train | Aug + TTA D4 | [`train.py --sample`](agroguard/satellite/flood/train.py) |
| Infer + post | CRF | [`infer.py`](agroguard/satellite/flood/infer.py), [`postprocess.py`](agroguard/satellite/flood/postprocess.py) |
| Dataset (prod) | Citizen labels | Sen1Floods11 `gs://sen1floods11` (documented, not bundled) |

References: [ETCI code](https://bit.ly/etci-code), Sen1Floods11, NVIDIA DLI flood detection, [`notebooks/flood_sample.ipynb`](notebooks/flood_sample.ipynb).

Regenerate the web map:

```bash
python -m agroguard.satellite.flood.infer
# U-Net sample:
pip install -e ".[satellite]"
python -m agroguard.satellite.flood.train --sample
python -m agroguard.satellite.flood.infer --checkpoint agroguard/satellite/flood/checkpoints/sample.pt
```

---

## Capabilities

| Capability | Summary |
|------------|---------|
| OCR ingestion | Autoloader + Azure AI Document Intelligence → Bronze |
| Global indices | FAO & World Bank MERGE into Gold for local vs global gap |
| Anomaly detection | 30-day Z-score → `food_stress_alerts` |
| Forecasting | Prophet per commodity, MLflow, `price_forecasts` |
| Governance | Unity Catalog, region RLS on Silver |
| Orchestration | ADF + Databricks Workflow (`workflow_config.json`) |
| BI | Star schema in `bi_views.sql`, semantic model, Power BI guide |
| Command center | Static web KPIs `/0.1–/0.7` (indicative + flood sample) |
| CI | GitHub Actions — lint, test, wheel build |

---

## Repository layout

```
AgroGuard/
├── agroguard/                 # Wheel package (anomaly, forecasting, ingestion, satellite/flood)
├── web/                       # Command center + satellite vitrine + flood_sample.json
├── notebooks/                 # flood_sample.ipynb
├── docs/architecture/         # White-mode SVG diagrams
├── powerbi/                   # Semantic model + setup guide
├── tests/                     # pytest (incl. flood sample tests)
├── setup_unity_catalog.sql
├── dashboard_queries.sql
├── workflow_config.json
└── azure_data_factory_orchestration.md
```

---

## Getting started (Azure)

**Prerequisites:** Databricks (Unity Catalog), ADLS Gen2 (`agrostorage`), Document Intelligence, secrets scope `agroguard` (`doc-intel-endpoint`, `doc-intel-key`, Teams webhook, Logic App URL).

1. Run [`setup_unity_catalog.sql`](setup_unity_catalog.sql) in a SQL warehouse.  
2. Build and upload the wheel: `python -m build --wheel` → `dbfs:/libs/`.  
3. Import [`workflow_config.json`](workflow_config.json) as a Databricks Job.  
4. Map ADF activities per [`azure_data_factory_orchestration.md`](azure_data_factory_orchestration.md).  
5. Local quality gate: `pip install -e ".[dev]" && pytest tests/ -v`

---

## Dashboards & operations

| # | Query (see `dashboard_queries.sql`) | Purpose |
|---|-------------------------------------|---------|
| 1 | Active alerts KPI | Count + peak Z |
| 2 | Price trends | Min vs 28-day MA |
| 3 | Heatmap | Z by commodity × market |
| 4 | Global vs local gap | FAO comparison |
| 5 | Forecast overview | Prophet 30-day |
| 6 | Regional summary | Stress by region |

**Maintenance:** `table_maintenance.py` (OPTIMIZE / VACUUM / ANALYZE). **Alerting:** `alerting.py` → Teams / Logic Apps.

**Power BI:** [`powerbi/README_PowerBI.md`](powerbi/README_PowerBI.md) — connect to `agroguard.bi.*`.

---

## Design system

| Layer | File | Use |
|-------|------|-----|
| Ops UI | [`DESIGN.md`](DESIGN.md) | Command center (`web/index.html`) |
| Satellite vitrine | [`DESIGN-NVIDIA.md`](DESIGN-NVIDIA.md) | `web/satellite.html`, README figures |

---

## Author & links

**Repository:** [github.com/achrafS133/AgroGuard](https://github.com/achrafS133/AgroGuard)

Built as a portfolio-grade **PFE / data platform** showcase: production patterns on Azure, with an optional geospatial ML track for flood extent demos.