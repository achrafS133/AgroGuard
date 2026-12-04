# Databricks assets

| Path | Contents |
|------|----------|
| [`notebooks/`](notebooks/) | Job notebook sources (OCR, medallion, alerts, maintenance, DLT) |
| [`sql/`](sql/) | Unity Catalog, BI views, dashboard queries, multi-source Bronze |
| [`config/sources.json`](config/sources.json) | Source registry (cadence, tables, auth) |
| [`jobs/workflow_config.json`](jobs/workflow_config.json) | Databricks Workflow definition |

Multi-source rules: [`../docs/DATA_SOURCES.md`](../docs/DATA_SOURCES.md).

Workspace paths assume a Databricks Repo mounted at `/AgroGuard`.
