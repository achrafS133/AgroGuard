# AgroGuard documentation

All project documentation lives in this folder.

## Index

| Document | Description |
|----------|-------------|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Pipeline architectures (lakehouse, orchestration, satellite) |
| [`DATA_SOURCES.md`](DATA_SOURCES.md) | Multi-source registry, cadence rules, your checklist |
| [`DESIGN.md`](DESIGN.md) | Historical Palantir analysis (archive) |
| [`DESIGN-NVIDIA.md`](DESIGN-NVIDIA.md) | Full web UI tokens (ops + satellite) |
| [`screenshots/`](screenshots/) | README product UI captures |
| [`azure_data_factory_orchestration.md`](azure_data_factory_orchestration.md) | ADF ↔ Databricks mapping |
| [`README_PowerBI.md`](README_PowerBI.md) | Power BI semantic model deployment |
| [`eraser-agroguard-prompts.md`](eraser-agroguard-prompts.md) | Eraser / Azure Diagrams prompts |
| [`architecture/`](architecture/) | PNG diagrams, icons, blueprints |

## Architecture figures

| Asset | Description |
|-------|-------------|
| [`architecture/agroguard-azure-architecture.png`](architecture/agroguard-azure-architecture.png) | Azure platform (official icons) |
| [`architecture/agroguard-system-context.png`](architecture/agroguard-system-context.png) | Two pillars overview |
| [`architecture/agroguard-lakehouse-architecture.png`](architecture/agroguard-lakehouse-architecture.png) | Medallion layers |
| [`architecture/agroguard-orchestration-pipeline.png`](architecture/agroguard-orchestration-pipeline.png) | Databricks job DAG |
| [`architecture/agroguard-satellite-architecture.png`](architecture/agroguard-satellite-architecture.png) | SAR flood module |
| [`architecture/azure-diagrams-blueprint.md`](architecture/azure-diagrams-blueprint.md) | Rebuild on [Azure Diagrams](https://azurediagrams.com/) |
| [`architecture/mcp-azure-diagrams.md`](architecture/mcp-azure-diagrams.md) | MCP notes |

## Related code paths

| Path | Audience |
|------|----------|
| [`../databricks/jobs/workflow_config.json`](../databricks/jobs/workflow_config.json) | Job owners |
| [`../databricks/sql/setup_unity_catalog.sql`](../databricks/sql/setup_unity_catalog.sql) | Databricks admins |
| [`../databricks/`](../databricks/) | Notebooks + SQL + jobs |
| [`../notebooks/flood_sample.ipynb`](../notebooks/flood_sample.ipynb) | ML / remote sensing |
| [`../powerbi/`](../powerbi/) | `.bim` semantic model file |
