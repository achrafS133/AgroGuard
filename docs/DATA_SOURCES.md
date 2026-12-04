# AgroGuard data sources

How to combine Morocco wholesale signals, global indices, official CPI, and Sentinel-1 **without mixing cadences** or corrupting Gold.

> Demo UI (`web/data.js`) stays indicative until you wire a SQL / REST read from Gold.

## Source registry

Canonical machine-readable copy: [`../databricks/config/sources.json`](../databricks/config/sources.json).

| ID | Layer | Cadence | Bronze landing | Join key |
|----|-------|---------|----------------|----------|
| `market_ocr` | Local wholesale | On upload / daily | `bronze.market_ocr_raw` | `as_of`, `market_id`, `commodity_id` |
| `agro_morocco` | Export / wholesale board | Weekly (+ daily WhatsApp if approved) | `bronze.agro_morocco_quotes` | `week_start`, `product`, `origin` |
| `fao_fpma` | Global / domestic food prices | Daily–weekly refresh | `bronze.fao_fpma` | `date`, `country`, `commodity` |
| `world_bank` | Commodity / food estimates | Monthly series | `bronze.world_bank_food` | `month`, `market`, `product` |
| `hcp_ipc` | Morocco CPI (official) | Monthly | `bronze.hcp_ipc` | `month`, `coicop` |
| `sentinel1` | Flood SAR | ~6–12 day revisit | `bronze.sentinel1_scenes` | `acquisition_time`, `bbox` / tile |

Never write two sources into the same Bronze table without a `source_id` column.

## Alignment rules (anti-décalage)

1. Every row carries `source_id`, `as_of` (event time), `ingested_at` (load time).
2. Silver converts units to **MAD/kg** where applicable; keep original amount + unit.
3. Gold joins only inside an explicit window:
   - Local vs FAO: same ISO week (or ±3 days).
   - Local vs HCP: same calendar month (validation, not alert trigger).
   - Flood × prices: flood `acquisition_time` within N days of price `as_of` (roadmap).
4. Stress alerts (`food_stress_alerts`) compute on **one homogeneous series** (prefer `market_ocr` / local Silver). FAO gap is a separate feature, not mixed into the same σ without labeling.
5. UI must show **As of &lt;date&gt;** per panel; reserve “LIVE” for a verified streaming feed.

## Recommended enable order

1. `fao_fpma` + existing `ingestion_global_indices` (already scaffolded).
2. `market_ocr` (ADLS images + Document Intelligence) — primary local signal.
3. `hcp_ipc` monthly from [HCP](https://www.hcp.ma/) / [data.gov.ma](https://www.data.gov.ma/).
4. `agro_morocco` after B2B approval + ToS-compliant access ([prices](https://agromorocco.com/prices)).
5. `sentinel1` via [Copernicus Data Space APIs](https://dataspace.copernicus.eu/analyse/apis).

## What you must do (human / accounts)

Only you can open accounts and drop secrets into Azure Key Vault / Databricks secrets — not the repo.

| Step | Action | Why |
|------|--------|-----|
| 1 | Azure subscription + ADLS Gen2 container for `raw/` market images | OCR path |
| 2 | Azure AI Document Intelligence resource + key in Key Vault | `ocr_utility` |
| 3 | Databricks workspace, Unity Catalog, run `databricks/sql/setup_unity_catalog.sql` | Governance |
| 4 | Confirm FAO FPMA / World Bank access from job cluster (network) | Global indices |
| 5 | Optional: register on Agro Morocco wholesale; store credentials in Key Vault | Weekly board |
| 6 | Optional: Copernicus Data Space account + Sentinel Hub OAuth client → local `.env` (`SH_CLIENT_ID` / `SH_CLIENT_SECRET`) | Flood pillar — verify: `python -m agroguard.satellite.sentinel_hub` |
| 7 | Point ADF / job schedule (daily OCR + indices; weekly Agro Morocco; S1 on new scene) | Cadence |
| 8 | Replace `web/data.js` consumers with Databricks SQL Warehouse HTTP path when Gold is populated | Real UI |

Do **not** commit API keys, WhatsApp tokens, or scraped credentials.

## Pipeline mapping

| Source | Existing code | Next implementation |
|--------|---------------|---------------------|
| FAO / WB | `agroguard/ingestion_global_indices.py`, notebook wrapper | Keep; stamp `source_id` |
| OCR | `databricks/notebooks/ingestion_bronze.py`, `agroguard/ocr_utility.py` | Keep |
| Agro Morocco | — | New notebook under `databricks/notebooks/` after access |
| HCP / data.gov.ma | — | Periodic file drop → Autoloader |
| Sentinel-1 | `fetch_s1.py` + `databricks/config/s1_cities.json` | One city: `infer --live --city casa` · All listed AOIs: `infer --all-cities` |

Orchestration: [`../databricks/jobs/workflow_config.json`](../databricks/jobs/workflow_config.json) — add tasks only when the source is authenticated.
