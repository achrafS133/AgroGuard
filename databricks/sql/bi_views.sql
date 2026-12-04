-- ===========================================================================
-- AgroGuard — BI-Optimized Views (Star Schema)
-- ===========================================================================
-- These views sit in the `agroguard.bi` schema and are designed for
-- Power BI DirectQuery / Import via the Databricks SQL Connector.
-- They follow a star-schema pattern (dim_ + fact_) so Power BI can
-- auto-detect relationships and build efficient DAX measures.
-- ===========================================================================

USE CATALOG agroguard;

-- ---- Schema ---------------------------------------------------------------
CREATE SCHEMA IF NOT EXISTS bi COMMENT 'BI-ready star-schema views for Power BI';

-- ===========================================================================
-- DIMENSION VIEWS
-- ===========================================================================

-- dim_commodity: one row per commodity with static attributes
CREATE OR REPLACE VIEW bi.dim_commodity AS
SELECT DISTINCT
    commodity                                       AS commodity_name,
    -- derive a category bucket (extend as needed)
    CASE
        WHEN commodity IN ('Tomato', 'Potato', 'Onion', 'Carrot', 'Pepper') THEN 'Vegetables'
        WHEN commodity IN ('Wheat', 'Maize', 'Rice', 'Barley')              THEN 'Cereals'
        WHEN commodity IN ('Olive Oil', 'Sunflower Oil')                     THEN 'Oils'
        WHEN commodity IN ('Sugar')                                          THEN 'Sweeteners'
        ELSE 'Other'
    END                                             AS category,
    md5(commodity)                                  AS commodity_key
FROM agroguard.gold.food_security_summary;


-- dim_market: one row per market + region
CREATE OR REPLACE VIEW bi.dim_market AS
SELECT DISTINCT
    market_name,
    region,
    md5(CONCAT(market_name, '|', region))           AS market_key
FROM agroguard.gold.food_security_summary
WHERE market_name IS NOT NULL;


-- dim_date: calendar spine covering all dates in the data
CREATE OR REPLACE VIEW bi.dim_date AS
SELECT DISTINCT
    report_date                                     AS date_key,
    report_date                                     AS full_date,
    YEAR(report_date)                               AS year,
    QUARTER(report_date)                            AS quarter,
    MONTH(report_date)                              AS month_num,
    DATE_FORMAT(report_date, 'MMMM')                AS month_name,
    WEEKOFYEAR(report_date)                         AS week_of_year,
    DAYOFWEEK(report_date)                          AS day_of_week,
    DATE_FORMAT(report_date, 'EEEE')                AS day_name,
    CASE WHEN DAYOFWEEK(report_date) IN (1, 7)
         THEN 'Weekend' ELSE 'Weekday' END          AS day_type
FROM agroguard.gold.food_security_summary;


-- ===========================================================================
-- FACT VIEWS
-- ===========================================================================

-- fact_prices: daily commodity prices with volatility and global comparison
CREATE OR REPLACE VIEW bi.fact_prices AS
SELECT
    fs.report_date                                  AS date_key,
    md5(fs.commodity)                               AS commodity_key,
    md5(CONCAT(fs.market_name, '|', fs.region))     AS market_key,
    fs.commodity,
    fs.market_name,
    fs.region,
    fs.min_price,
    fs.max_price,
    ROUND((fs.min_price + fs.max_price) / 2, 2)     AS avg_price,
    fs.volatility_index,
    fs.index_value                                  AS global_index_value,
    CASE
        WHEN fs.index_value IS NOT NULL AND fs.index_value > 0
        THEN ROUND(fs.min_price / fs.index_value, 4)
        ELSE NULL
    END                                             AS price_to_global_ratio
FROM agroguard.gold.food_security_summary fs;


-- fact_alerts: food-stress anomaly events
CREATE OR REPLACE VIEW bi.fact_alerts AS
SELECT
    fsa.report_date                                 AS date_key,
    md5(fsa.commodity)                              AS commodity_key,
    md5(CONCAT(fsa.market_name, '|', fsa.region))   AS market_key,
    fsa.commodity,
    fsa.market_name,
    fsa.region,
    fsa.min_price,
    fsa.z_score,
    fsa.moving_avg,
    fsa.moving_stddev,
    CASE
        WHEN fsa.z_score >= 3.0 THEN 'Critical'
        WHEN fsa.z_score >= 2.5 THEN 'High'
        ELSE 'Elevated'
    END                                             AS severity
FROM agroguard.gold.food_stress_alerts fsa;


-- fact_forecasts: Prophet predictions
CREATE OR REPLACE VIEW bi.fact_forecasts AS
SELECT
    pf.ds                                           AS date_key,
    md5(pf.commodity)                               AS commodity_key,
    pf.commodity,
    pf.ds                                           AS forecast_date,
    ROUND(pf.yhat, 2)                               AS predicted_price,
    ROUND(pf.yhat_lower, 2)                         AS lower_bound,
    ROUND(pf.yhat_upper, 2)                         AS upper_bound,
    ROUND(pf.yhat_upper - pf.yhat_lower, 2)         AS confidence_width,
    pf.run_timestamp
FROM agroguard.gold.price_forecasts pf;


-- ===========================================================================
-- AGGREGATE / KPI VIEWS  (for Power BI dashboard tiles)
-- ===========================================================================

-- kpi_daily_summary: one row per (commodity, date) with all key metrics
CREATE OR REPLACE VIEW bi.kpi_daily_summary AS
SELECT
    fs.report_date,
    fs.commodity,
    fs.min_price,
    fs.max_price,
    fs.volatility_index,
    fs.index_value                                  AS global_index,
    COALESCE(a.z_score, 0)                          AS z_score,
    CASE WHEN a.z_score IS NOT NULL THEN 1 ELSE 0 END AS is_alert,
    pf.yhat                                         AS forecast_price
FROM agroguard.gold.food_security_summary fs
LEFT JOIN agroguard.gold.food_stress_alerts a
    ON  fs.commodity   = a.commodity
    AND fs.report_date = a.report_date
    AND fs.market_name = a.market_name
LEFT JOIN agroguard.gold.price_forecasts pf
    ON  fs.commodity   = pf.commodity
    AND fs.report_date = pf.ds;


-- kpi_monthly_trends: monthly aggregation for executive overview
CREATE OR REPLACE VIEW bi.kpi_monthly_trends AS
SELECT
    DATE_TRUNC('month', report_date)                AS month_start,
    commodity,
    ROUND(AVG(min_price), 2)                        AS avg_min_price,
    ROUND(AVG(max_price), 2)                        AS avg_max_price,
    ROUND(AVG(volatility_index), 4)                 AS avg_volatility,
    COUNT(*)                                        AS observation_count
FROM agroguard.gold.food_security_summary
GROUP BY DATE_TRUNC('month', report_date), commodity;


-- ===========================================================================
-- GRANTS — give BI service principal / analysts read access
-- ===========================================================================
GRANT USAGE  ON SCHEMA bi TO `analysts`;
GRANT SELECT ON SCHEMA bi TO `analysts`;
GRANT USAGE  ON SCHEMA bi TO `powerbi_service_principal`;
GRANT SELECT ON SCHEMA bi TO `powerbi_service_principal`;
