# AgroGuard documentation index

Supplement to the root [`README.md`](../README.md).

## Architecture

| Asset | Description |
|-------|-------------|
| [`architecture/agroguard-overview.svg`](architecture/agroguard-overview.svg) | Dual-pillar system view (white background) |
| [`architecture/agroguard-lakehouse-pipeline.svg`](architecture/agroguard-lakehouse-pipeline.svg) | Daily medallion flow (vendor logos) |
| [`architecture/agroguard-satellite-pipeline.svg`](architecture/agroguard-satellite-pipeline.svg) | SAR flood track (vendor logos) |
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