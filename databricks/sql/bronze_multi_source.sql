-- AgroGuard multi-source Bronze contracts (Unity Catalog).
-- Run after setup_unity_catalog.sql. Adjust catalog/schema names to match your workspace.
-- Every feed lands separately; Silver/Gold align on as_of windows (see docs/DATA_SOURCES.md).

CREATE TABLE IF NOT EXISTS agroguard.bronze.market_ocr_raw (
  source_id STRING NOT NULL,
  as_of DATE NOT NULL,
  ingested_at TIMESTAMP NOT NULL,
  market_id STRING,
  commodity_id STRING,
  price_mad_per_kg DOUBLE,
  raw_payload STRING,
  blob_path STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS agroguard.bronze.agro_morocco_quotes (
  source_id STRING NOT NULL,
  as_of DATE NOT NULL,
  ingested_at TIMESTAMP NOT NULL,
  product STRING,
  origin STRING,
  price_mad_per_kg DOUBLE,
  price_eur_per_kg DOUBLE,
  trend_pct DOUBLE,
  raw_payload STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS agroguard.bronze.fao_fpma (
  source_id STRING NOT NULL,
  as_of DATE NOT NULL,
  ingested_at TIMESTAMP NOT NULL,
  country STRING,
  commodity STRING,
  price DOUBLE,
  unit STRING,
  currency STRING,
  raw_payload STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS agroguard.bronze.world_bank_food (
  source_id STRING NOT NULL,
  as_of DATE NOT NULL,
  ingested_at TIMESTAMP NOT NULL,
  market STRING,
  product STRING,
  price DOUBLE,
  unit STRING,
  currency STRING,
  raw_payload STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS agroguard.bronze.hcp_ipc (
  source_id STRING NOT NULL,
  as_of DATE NOT NULL,
  ingested_at TIMESTAMP NOT NULL,
  coicop STRING,
  index_value DOUBLE,
  yoy_pct DOUBLE,
  raw_payload STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS agroguard.bronze.sentinel1_scenes (
  source_id STRING NOT NULL,
  as_of TIMESTAMP NOT NULL,
  ingested_at TIMESTAMP NOT NULL,
  scene_id STRING,
  bbox STRING,
  product_uri STRING,
  flooded_fraction DOUBLE,
  method STRING,
  raw_payload STRING
) USING DELTA;
