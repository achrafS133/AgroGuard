# AgroGuard — architecture & pipelines

This document describes **how the project is wired**: data sources, Databricks medallion flow, orchestration, ML, consumption, and the **optional** satellite flood module. It maps 1:1 to code and [`../databricks/jobs/workflow_config.json`](../databricks/jobs/workflow_config.json).

**Draw / export the Azure platform view with:**

| Tool | Link |
|------|------|
| **Azure Diagrams** (interactive, recommended) | [azurediagrams.com](https://azurediagrams.com/) |
| Official Azure icons | [Microsoft Learn — Azure Architecture Icons](https://learn.microsoft.com/en-us/azure/architecture/icons/) |
| Blueprint (icons + layout for AgroGuard) | [`architecture/azure-diagrams-blueprint.md`](architecture/azure-diagrams-blueprint.md) |

---

## Azure platform architecture (official Azure icons)

Generated with Python [`diagrams`](https://diagrams.mingrammer.com/) + Graphviz (same icon set used by Azure Architecture Center tooling). Regenerate:

```bash
# once: Graphviz on PATH (or use .tools/graphviz after unzip)
pip install diagrams
python scripts/generate_azure_architecture.py
```

<p align="center">
  <img src="architecture/agroguard-azure-architecture.png" alt="AgroGuard Azure platform architecture with official Azure icons" width="100%" />
</p>

**Optional editors (no official azurediagrams.com MCP):**

| Option | Notes |
|--------|--------|
| [Azure Diagrams](https://azurediagrams.com/) | Interactive UI — rebuild from [`azure-diagrams-blueprint.md`](architecture/azure-diagrams-blueprint.md) |
| Community MCP | [dminkovski/azure-diagram-mcp](https://github.com/dminkovski/azure-diagram-mcp) — *not* affiliated with azurediagrams.com |
| Mermaid source | [`agroguard-azure-architecture.mmd`](architecture/agroguard-azure-architecture.mmd) |

<p align="center">
  <img src="architecture/agroguard-system-context.png" alt="System context" width="900" />
</p>

---

## 1. System context

AgroGuard has **two independent pipelines** that share product narrative only:

| Pillar | Goal | Runtime | Primary artifacts |
|--------|------|---------|-------------------|
| **A — Food security lakehouse** | Morocco wholesale prices, stress alerts, forecasts | Azure Databricks + ADF | Delta Gold tables, Power BI, `web/` demo UI |
| **B — Flood SAR (sample)** | Sentinel-1-style flood extent demo | Local / optional `torch` | `chip.npz`, `web/flood_sample.json`, `/0.7` view |

Install boundary: `pip install -e .` (pillar A wheel) vs `pip install -e ".[satellite]"` (pillar B).

---

## 2. Pillar A — Lakehouse architecture

### 2.1 Layered view

<p align="center">
  <img src="architecture/agroguard-lakehouse-architecture.png" alt="Lakehouse layered architecture with logos" width="100%" />
</p>

| Layer | Technologies | Repository |
|-------|----------------|------------|
| **Sources** | FAO FPMA, World Bank APIs; market dashboard **images** on ADLS Gen2 | `ingestion_global_indices.py`, ADLS `raw/` |
| **Orchestration** | Azure Data Factory daily trigger → Databricks Job | [`azure_data_factory_orchestration.md`](azure_data_factory_orchestration.md) |
| **Ingest** | Autoloader (binary stream); Azure AI **Document Intelligence** OCR | `databricks/notebooks/ingestion_bronze.py`, `agroguard/ocr_utility.py` |
| **Governance** | Unity Catalog — catalog, grants, **RLS** on `region` | `databricks/sql/setup_unity_catalog.sql` |
| **Medallion** | **Bronze** → **Silver** → **Gold** | `databricks/notebooks/transformation_silver_gold.py` |
| **Analytics** | Z-score alerts; **Prophet** + **MLflow** | `agroguard/anomaly_detection.py`, `agroguard/ml_forecasting.py` |
| **Consumption** | `agroguard.bi.*`; Power BI; command center | `databricks/sql/bi_views.sql`, `powerbi/`, `web/` |
| **Operations** | Teams / Logic Apps; Delta OPTIMIZE/VACUUM | `databricks/notebooks/alerting.py`, `table_maintenance.py` |

### 2.2 Medallion data flow

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#f3f4f6', 'primaryTextColor': '#111827', 'primaryBorderColor': '#9ca3af', 'lineColor': '#6b7280'}}}%%
flowchart LR
  subgraph sources [Sources]
    FAO[FAO FPMA API]
    WB[World Bank API]
    IMG[Market images]
  end
  subgraph landing [Landing]
    ADLS[(ADLS Gen2 raw)]
  end
  subgraph ingest [Ingest]
    AL[Autoloader]
    OCR[Document Intelligence]
  end
  subgraph delta [Delta Lake]
    B[(Bronze)]
    S[(Silver)]
    G[(Gold)]
  end
  subgraph uc [Governance]
    UC[Unity Catalog RLS]
  end
  IMG --> ADLS
  ADLS --> AL
  AL --> OCR --> B
  B --> S --> G
  FAO --> G
  WB --> G
  UC -.-> S
  UC -.-> G
```

**Gold outputs (target tables):**

- `food_security_summary` — local prices, volatility, gap vs global indices  
- `commodity_indices` — merged FAO / World Bank series  
- `food_stress_alerts` — deduplicated Z-score alerts (threshold 2.0, 30-day window)  
- `price_forecasts` — Prophet 30-day horizon per commodity  

### 2.3 Orchestration pipeline (Databricks Job)

ADF triggers the job defined in [`databricks/jobs/workflow_config.json`](../databricks/jobs/workflow_config.json). Task dependency graph:

<p align="center">
  <img src="architecture/agroguard-orchestration-pipeline.png" alt="Databricks job orchestration DAG" width="800" />
</p>

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#eff6ff', 'primaryBorderColor': '#3b82f6'}}}%%
flowchart TD
  T[Daily trigger ADF / Databricks] --> G[Setup_Governance]
  G --> I1[Ingest_Global_Indices]
  G --> I2[Ingest_And_OCR]
  I1 --> TSG[Transform_Silver_Gold]
  I2 --> TSG
  TSG --> AD[Anomaly_Detection]
  TSG --> MT[Model_Training]
  AD --> SA[Send_Alerts]
  AD --> TM[Table_Maintenance]
  MT --> TM
```

| Task key | Entry | Output |
|----------|--------|--------|
| `Setup_Governance` | `databricks/sql/setup_unity_catalog.sql` | Catalog + schemas |
| `Ingest_Global_Indices` | `databricks/notebooks/ingestion_global_indices.py` | Gold indices |
| `Ingest_And_OCR` | `databricks/notebooks/ingestion_bronze.py` | Bronze |
| `Transform_Silver_Gold` | `databricks/notebooks/transformation_silver_gold.py` | Silver, Gold summary |
| `Anomaly_Detection` | wheel `detect_anomalies` | `food_stress_alerts` |
| `Model_Training` | `databricks/notebooks/ml_forecasting.py` | `price_forecasts`, MLflow |
| `Send_Alerts` | `databricks/notebooks/alerting.py` | Teams / Logic Apps |
| `Table_Maintenance` | `databricks/notebooks/table_maintenance.py` | OPTIMIZE / VACUUM |

### 2.4 Consumption & demo UI

```mermaid
flowchart LR
  G[(Gold Delta)] --> BI[agroguard.bi views]
  G --> SQL[Databricks SQL]
  BI --> PBI[Power BI semantic model]
  G --> WEB[web/index.html indicative KPIs]
  AL[food_stress_alerts] --> WEB
```

Gold remains **source of truth**; the command center uses indicative client-side data for portfolio demos ([`DESIGN.md`](DESIGN.md)).

---

## 3. Pillar B — Satellite flood architecture

Sample module — **not** on the Databricks daily job. Aligned with NVIDIA DLI / NASA ETCI **patterns**; production dataset documented as Sen1Floods11 on GCS.

<p align="center">
  <img src="architecture/agroguard-satellite-architecture.png" alt="Satellite flood pipeline architecture" width="100%" />
</p>

| Phase | Tools | Code |
|-------|--------|------|
| **Data** | Sentinel-1 VV/VH; Sen1Floods11 (`gs://sen1floods11`) prod path | `preprocess.py` (phase 2) |
| **Sample** | Deterministic `chip.npz` for CI/offline | `sample_chip.py` |
| **Prepare** | Tiles, stratified sampling, D4 aug / TTA | `augment.py`, `dataset.py` |
| **Model** | PyTorch U-Net ResNet34, BCE+Dice | `model.py`, `train.py --sample` |
| **Infer** | VH threshold or checkpoint; optional CRF | `infer.py`, `postprocess.py` |
| **Serve** | `flood_sample.json` → command center `/0.7`; vitrine | `web/app.js`, `satellite.html` |

```mermaid
flowchart LR
  S1[Sentinel-1 VV/VH] --> PRE[Preprocess]
  PRE --> CHIP[chip / tiles]
  CHIP --> TR[Train U-Net]
  CHIP --> INF[Infer]
  INF --> PP[CRF optional]
  PP --> JSON[flood_sample.json]
  JSON --> UI[Command center /0.7]
```

Notebook: [`../notebooks/flood_sample.ipynb`](../notebooks/flood_sample.ipynb).

---

## 4. Technology legend

| | | |
|:--:|:--:|:--:|
| ![Azure](https://img.shields.io/badge/Azure-0078D4?style=flat-square&logo=microsoftazure&logoColor=white) | ![Databricks](https://img.shields.io/badge/Databricks-FF3621?style=flat-square&logo=databricks&logoColor=white) | ![Delta](https://img.shields.io/badge/Delta-Spark-E25A1C?style=flat-square&logo=apachespark&logoColor=white) |
| ![MLflow](https://img.shields.io/badge/MLflow-0194E2?style=flat-square&logo=mlflow&logoColor=white) | ![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=flat-square&logo=powerbi&logoColor=black) | ![Teams](https://img.shields.io/badge/Teams-6264A7?style=flat-square&logo=microsoftteams&logoColor=white) |
| ![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white) | ![NVIDIA](https://img.shields.io/badge/NVIDIA-76B900?style=flat-square&logo=nvidia&logoColor=white) | ![GCS](https://img.shields.io/badge/GCS-4285F4?style=flat-square&logo=googlecloud&logoColor=white) |

---

## 5. Regenerating diagrams

PNG figures (layered architecture + orchestration DAG) are generated from the repo so logos stay colored on GitHub:

```bash
pip install pillow
python scripts/render_pipeline_diagrams.py
```

For editable cloud diagrams (Eraser / draw.io), use [`eraser-agroguard-prompts.md`](eraser-agroguard-prompts.md) and replace the PNGs under `docs/architecture/`.

---

## 6. Related documents

| Document | Content |
|----------|---------|
| [`README.md`](../README.md) | Product overview & quick start |
| [`azure_data_factory_orchestration.md`](azure_data_factory_orchestration.md) | ADF ↔ Databricks mapping |
| [`../databricks/sql/dashboard_queries.sql`](../databricks/sql/dashboard_queries.sql) | Six SQL dashboard queries |
| [`README_PowerBI.md`](README_PowerBI.md) | BI deployment |