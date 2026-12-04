# Azure Data Factory Orchestration for AgroGuard

This document captures the Azure Data Factory orchestration layer for AgroGuard's Databricks lakehouse.

## Purpose

Azure Data Factory acts as the control plane for the daily AgroGuard pipeline. It triggers the Databricks jobs and notebook tasks that implement the medallion flow, without duplicating the transformation logic inside ADF itself.

## Orchestration Flow

```mermaid
graph TD
    T[ADF Schedule Trigger<br/>Daily] --> G[Setup_Governance]
    G --> I1[Ingest_Global_Indices]
    G --> I2[Ingest_And_OCR]
    I1 --> T1[Transform_Silver_Gold]
    I2 --> T1
    T1 --> A[Anomaly_Detection]
    T1 --> M[Model_Training]
    A --> S[Send_Alerts]
    A --> MT[Table_Maintenance]
    M --> MT
```

## Task Mapping

| ADF step | Databricks asset | Responsibility |
|---|---|---|
| `Setup_Governance` | `databricks/sql/setup_unity_catalog.sql` | Create catalog, schemas, tables, row filters, and grants |
| `Ingest_Global_Indices` | `databricks/notebooks/ingestion_global_indices.py` | Load FAO and World Bank commodity indices |
| `Ingest_And_OCR` | `databricks/notebooks/ingestion_bronze.py` | AutoLoader ingestion from ADLS Gen2 and OCR extraction |
| `Transform_Silver_Gold` | `databricks/notebooks/transformation_silver_gold.py` | Clean Bronze rows and enrich Gold with global indices |
| `Anomaly_Detection` | `agroguard.anomaly_detection` | Detect food-stress anomalies and write alerts |
| `Model_Training` | `databricks/notebooks/ml_forecasting.py` | Train forecasting models and persist predictions |
| `Send_Alerts` | `databricks/notebooks/alerting.py` | Notify Teams or Logic Apps on critical alerts |
| `Table_Maintenance` | `databricks/notebooks/table_maintenance.py` | Optimize, vacuum, and analyze Delta tables |

## Recommended ADF Components

- Schedule trigger: daily
- Linked service: Azure Databricks workspace
- Linked service: Azure Key Vault for secrets, if ADF stores credentials centrally
- Linked service: ADLS Gen2 for raw image landing zone
- Pipeline activities: Databricks notebook, Python wheel, and SQL execution activities

## Implementation Notes

- Keep business logic in Databricks notebooks and Python modules.
- Use ADF only for orchestration, dependency control, retries, and operational visibility.
- Preserve Unity Catalog as the governance layer for access control and schema management.
- Keep [`databricks/jobs/workflow_config.json`](../databricks/jobs/workflow_config.json) as the Databricks job definition used by the orchestrated run.
