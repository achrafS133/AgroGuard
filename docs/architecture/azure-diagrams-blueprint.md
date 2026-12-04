# AgroGuard on [Azure Diagrams](https://azurediagrams.com/)

Use **[Azure Diagrams](https://azurediagrams.com/)** (or draw.io + [official Azure Architecture Icons](https://learn.microsoft.com/en-us/azure/architecture/icons/)) to draw the **platform architecture** — not a logo collage.

Follow Microsoft guidance: [Architecture design diagrams](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-diagrams) — official icons, product names next to icons, consistent borders/arrows, no cropped/recolored marks.

## How to rebuild (5 minutes)

1. Open [azurediagrams.com](https://azurediagrams.com/) → new diagram (white canvas).
2. Place a large box: **Subscription** → nested **Resource group: `rg-agroguard-prod`**.
3. Drop icons from the inventory below (search by product name).
4. Connect with solid arrows for data flow; dashed for control / orchestration.
5. Export **PNG/SVG** → save as `docs/architecture/agroguard-azure-architecture.png` and link from [`ARCHITECTURE.md`](../ARCHITECTURE.md).

## Icon inventory (Pillar A — production)

| Azure / Microsoft product | Role in AgroGuard | Place near |
|---------------------------|-------------------|------------|
| **Azure Data Lake Storage Gen2** | Raw market images (`agrostorage` / `raw`) | Landing zone |
| **Azure Data Factory** | Daily schedule; triggers Databricks job | Orchestration |
| **Azure Databricks** | Lakehouse compute, Autoloader, Jobs, SQL warehouse | Core compute |
| **Azure AI Document Intelligence** | OCR on dashboard images | Next to Autoloader |
| **Azure Key Vault** *(recommended)* | Secrets for Doc Intel / webhooks (or Databricks secret scope) | Security |
| **Azure Logic Apps** | Email / downstream alert fan-out | Alerts |
| **Microsoft Teams** | Incoming webhook notifications | Alerts |
| **Power BI** | Star-schema semantic model on `agroguard.bi` | Consumption |
| **Azure Monitor** *(optional)* | Job failure signals, ADF metrics | Ops |
| **Microsoft Entra ID** *(assumed)* | Workspace & UC identity | Governance |

**Non-Azure but label as external:**

| Component | Note |
|-----------|------|
| FAO FPMA API | External REST → Gold indices |
| World Bank API | External REST → Gold indices |
| GitHub Actions | CI for wheel / tests (outside subscription) |

**Databricks-native (draw as Databricks subgraph, not separate Azure icons):**

| Concept | Note |
|---------|------|
| Delta Lake | Bronze / Silver / Gold |
| Unity Catalog | Catalog, grants, region RLS |
| MLflow | Prophet registry |
| Databricks SQL | Dashboard queries / BI views |

## Layout suggestion (Azure Diagrams / Architecture Center)

```
[External] FAO · World Bank · Analyst uploads
        │
        ▼
┌──────────────────── Azure subscription ────────────────────┐
│  RG: rg-agroguard-prod                                     │
│                                                            │
│  [ADLS Gen2] ──Autoloader──► [Databricks]                    │
│       ▲                        │                           │
│       │                        ├─ Doc Intelligence (OCR)  │
│  [Data Factory] ───────────────┤                           │
│  (daily trigger)               ├─ Bronze → Silver → Gold   │
│                                ├─ Unity Catalog            │
│                                ├─ Anomaly + Prophet/MLflow │
│                                └─ Databricks SQL           │
│                                                            │
│  [Logic Apps] ◄── alerts ── [Teams]                        │
│  [Key Vault] ◄── secrets                                   │
└───────────────────────────────┬────────────────────────────┘
                                │
                    [Power BI] · [Web command center demo]
```

## Pillar B (optional box — outside daily ADF job)

Draw a separate dashed frame **“Satellite flood (portfolio / phase 2)”**:

- Sentinel-1 / Sen1Floods11 (external)
- Local Python / PyTorch (not Azure-hosted in current repo)
- Output: `flood_sample.json` → static web `/0.7`

Do **not** mix Pillar B icons into the ADF → Databricks daily path unless you later host training on Azure ML / Databricks GPU.

## Export checklist

- [ ] White background  
- [ ] Official Azure icons + product names  
- [ ] Subscription / RG boundaries  
- [ ] Legend: solid = data, dashed = control  
- [ ] Version / date in corner  
- [ ] PNG committed under `docs/architecture/`  

## Official icon pack

Download SVGs: [Azure Architecture Icons (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/architecture/icons/)  
Also useful: [Power Platform icons](https://learn.microsoft.com/en-us/power-platform/guidance/icons) for Power BI.