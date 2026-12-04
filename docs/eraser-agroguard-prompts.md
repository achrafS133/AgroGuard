# Diagram prompts (Azure Diagrams · Eraser · light mode)

**Preferred for Azure platform view:** [Azure Diagrams](https://azurediagrams.com/) — follow [`architecture/azure-diagrams-blueprint.md`](architecture/azure-diagrams-blueprint.md) and [official Azure icons](https://learn.microsoft.com/en-us/azure/architecture/icons/).

Optional: [Eraser](https://app.eraser.io) when you have quota. Set **theme: light** and **background: on** for PNG export into `docs/architecture/`.

## 1 — Lakehouse pipeline

```
Cloud architecture, light theme, white background. AgroGuard Morocco food security.

External: FAO FPMA API, World Bank API, market dashboard images → ADLS Gen2.
Azure Data Factory orchestrates Databricks Jobs daily.
Databricks: Autoloader, Azure AI Document Intelligence OCR, Bronze/Silver/Gold Delta Lake,
Unity Catalog RLS, FAO/World Bank commodity_indices Gold, food_security_summary,
Z-score anomaly → food_stress_alerts, Prophet + MLflow → price_forecasts, OPTIMIZE/VACUUM.
Consumers: Power BI (agroguard.bi), Databricks SQL, static web command center.
Alerting: Azure Logic Apps, Microsoft Teams.
Icons: Azure, Databricks, Delta Lake, Unity Catalog, Power BI, Teams, MLflow, Python, GitHub Actions.
```

## 2 — Satellite + dual pillar

```
Cloud architecture, light theme, white background. AgroGuard two pillars side by side.

Pillar A: ADF → Databricks medallion → Power BI + web /0.1–/0.6.
Pillar B: Sentinel-1 VV/VH, Sen1Floods11 on GCS, ETCI citizen-science steps,
PyTorch U-Net ResNet34, infer → flood_sample.json, /0.7 Flood UI, NVIDIA DLI vitrine.
Future: cross flood mask with Gold regional stress.
Icons: NVIDIA, PyTorch, ESA Sentinel, Google Cloud, NASA, Azure, Databricks.
```

After export, commit PNG/SVG and link from `README.md` architecture section.