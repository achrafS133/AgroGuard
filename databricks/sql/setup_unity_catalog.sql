-- ===========================================================================
-- Setup Unity Catalog for AgroGuard
-- Initialises governance structure, schemas, volumes, tables, RLS, and grants.
-- ===========================================================================

CREATE CATALOG IF NOT EXISTS agroguard;
USE CATALOG agroguard;

-- ---- Schemas (Medallion Architecture) ------------------------------------
CREATE SCHEMA IF NOT EXISTS bronze    COMMENT 'Raw data and OCR outputs';
CREATE SCHEMA IF NOT EXISTS silver    COMMENT 'Cleaned and normalized market data';
CREATE SCHEMA IF NOT EXISTS gold      COMMENT 'Aggregated metrics and AI features';
CREATE SCHEMA IF NOT EXISTS ml_models COMMENT 'Registered MLflow models';
CREATE SCHEMA IF NOT EXISTS bi        COMMENT 'BI-ready star-schema views for Power BI';

-- ---- External Volume for raw uploads ------------------------------------
-- NOTE: Replace 'agrostorage' with your actual ADLS Gen2 storage account name.
CREATE EXTERNAL VOLUME IF NOT EXISTS bronze.market_uploads
LOCATION 'abfss://raw@agrostorage.dfs.core.windows.net/uploads/casablanca/';

-- ---- Bronze table --------------------------------------------------------

CREATE TABLE IF NOT EXISTS bronze.market_prices_raw (
    commodity       STRING  NOT NULL,
    min_price       DOUBLE,
    max_price       DOUBLE,
    report_date     STRING,
    market_name     STRING,
    region          STRING,
    source_file     STRING,
    ingestion_time  TIMESTAMP
) USING DELTA
COMMENT 'Raw OCR-extracted market-price rows from Autoloader + Document Intelligence';

-- ---- Silver table --------------------------------------------------------

CREATE TABLE IF NOT EXISTS silver.market_prices (
    commodity       STRING  NOT NULL,
    min_price       DOUBLE,
    max_price       DOUBLE,
    report_date     DATE,
    market_name     STRING,
    region          STRING,
    source_file     STRING,
    processing_time TIMESTAMP
) USING DELTA
COMMENT 'Cleaned and type-cast market prices (streaming append from Bronze)';

-- ---- Gold tables (created explicitly for clarity) ------------------------

-- Summary table (produced by transformation_silver_gold.py)
CREATE TABLE IF NOT EXISTS gold.food_security_summary (
    commodity        STRING  NOT NULL,
    min_price        DOUBLE,
    max_price        DOUBLE,
    report_date      DATE    NOT NULL,
    market_name      STRING  NOT NULL,
    region           STRING,
    processing_time  TIMESTAMP,
    index_value      DOUBLE,
    volatility_index DOUBLE
) USING DELTA
COMMENT 'Gold-layer summary: Silver prices + global index temporal join + volatility';

-- Global commodity indices (FAO / World Bank)
CREATE TABLE IF NOT EXISTS gold.commodity_indices (
    global_commodity STRING  NOT NULL,
    index_date       DATE    NOT NULL,
    index_value      DOUBLE,
    source           STRING
) USING DELTA
COMMENT 'Global commodity price indices from FAO FPMA and World Bank';

-- Mirror table used by the DLT pipeline (same schema)
CREATE TABLE IF NOT EXISTS gold.global_indices (
    global_commodity STRING  NOT NULL,
    index_date       DATE    NOT NULL,
    index_value      DOUBLE,
    source           STRING
) USING DELTA
COMMENT 'Alias of commodity_indices for DLT pipeline compatibility';

-- Food-stress alerts
CREATE TABLE IF NOT EXISTS gold.food_stress_alerts (
    commodity     STRING  NOT NULL,
    report_date   DATE    NOT NULL,
    min_price     DOUBLE,
    z_score       DOUBLE,
    market_name   STRING,
    region        STRING,
    moving_avg    DOUBLE,
    moving_stddev DOUBLE
) USING DELTA
COMMENT 'Anomaly-detected food-stress alert records';

-- Price forecasts from Prophet
CREATE TABLE IF NOT EXISTS gold.price_forecasts (
    commodity     STRING  NOT NULL,
    ds            DATE    NOT NULL,
    yhat          DOUBLE,
    yhat_lower    DOUBLE,
    yhat_upper    DOUBLE,
    run_timestamp TIMESTAMP
) USING DELTA
COMMENT 'Prophet 30-day price forecasts per commodity';

-- ---- Row-Level Security --------------------------------------------------
-- Filter function: only members of the group for a given region may see rows.
CREATE OR REPLACE FUNCTION silver.morocco_regional_filter(region_value STRING)
RETURNS BOOLEAN
RETURN
    IS_ACCOUNT_GROUP_MEMBER('agroguard_all_regions')
    OR IS_ACCOUNT_GROUP_MEMBER(CONCAT('agroguard_region_', LOWER(REPLACE(region_value, '-', '_'))));

ALTER TABLE silver.market_prices
SET ROW FILTER silver.morocco_regional_filter ON (region);

-- ---- Grants --------------------------------------------------------------
GRANT USAGE ON CATALOG agroguard TO `data_engineers`;
GRANT ALL PRIVILEGES ON SCHEMA bronze TO `data_engineers`;
GRANT ALL PRIVILEGES ON SCHEMA silver TO `data_engineers`;
GRANT ALL PRIVILEGES ON SCHEMA gold   TO `data_scientists`;
GRANT USAGE ON SCHEMA ml_models       TO `data_scientists`;
GRANT SELECT ON TABLE gold.food_stress_alerts TO `analysts`;
GRANT SELECT ON TABLE gold.price_forecasts    TO `analysts`;

-- BI layer
GRANT USAGE  ON SCHEMA bi TO `analysts`;
GRANT SELECT ON SCHEMA bi TO `analysts`;
GRANT USAGE  ON SCHEMA bi TO `powerbi_service_principal`;
GRANT SELECT ON SCHEMA bi TO `powerbi_service_principal`;
