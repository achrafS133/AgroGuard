# AgroGuard documentation index

Supplement to the root [`README.md`](../README.md).

## Primary reference

**[`ARCHITECTURE.md`](ARCHITECTURE.md)** — project pipeline architectures (lakehouse, orchestration, satellite), aligned with `workflow_config.json`.

**Azure Diagrams:** rebuild the platform view on [azurediagrams.com](https://azurediagrams.com/) using [`architecture/azure-diagrams-blueprint.md`](architecture/azure-diagrams-blueprint.md) + [official Azure icons](https://learn.microsoft.com/en-us/azure/architecture/icons/).

## Architecture figures

| Asset | Description |
|-------|-------------|
| [`architecture/agroguard-lakehouse-pipeline.png`](architecture/agroguard-lakehouse-pipeline.png) | **README pipeline** — lakehouse + logos (preferred) |
| [`architecture/agroguard-satellite-pipeline.png`](architecture/agroguard-satellite-pipeline.png) | **README pipeline** — SAR + logos (preferred) |
| [`../scripts/render_pipeline_diagrams.py`](../scripts/render_pipeline_diagrams.py) | Regenerate PNGs |
| `architecture/*.svg` | Legacy vector source (optional) |
| [`eraser-agroguard-prompts.md`](eraser-agroguard-prompts.md) | Copy-paste prompts for Eraser (light theme exports) |

## Product design

| Asset | Audience |
|-------|----------|
| [`../DESIGN.md`](../DESIGN.md) | Engineers & designers on the command center |
| [`../DESIGN-NVIDIA.md`](../DESIGN-NVIDIA.md) | Satellite / GitHub vitrine |

## Platform deployment

| Asset | Audience |
|-------|----------|
| [`../setup_unity_catalog.sql`](../setup_unity_catalog.sql) | Databricks admins |
| [`../azure_data_factory_orchestration.md`](../azure_data_factory_orchestration.md) | Data engineers |
| [`../workflow_config.json`](../workflow_config.json) | Job owners |
| [`../powerbi/README_PowerBI.md`](../powerbi/README_PowerBI.md) | BI developers |

## Geospatial module

| Asset | Audience |
|-------|----------|
| [`../notebooks/flood_sample.ipynb`](../notebooks/flood_sample.ipynb) | ML / remote sensing reviewers |
| [`../agroguard/satellite/flood/`](../agroguard/satellite/flood/) | Package source |

When adding new diagrams, prefer **SVG in `architecture/`** for diff-friendly review, or PNG exports committed alongside Eraser source links.