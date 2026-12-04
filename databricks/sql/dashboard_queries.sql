-- ===========================================================================
-- Databricks SQL Dashboard Queries for AgroGuard
-- "Food Security Command Center"
-- ===========================================================================

-- 1. KPI: Active Food Stress Alerts (today)
SELECT
    COUNT(*)          AS active_alerts,
    ROUND(MAX(z_score), 2) AS peak_anomaly
FROM agroguard.gold.food_stress_alerts
WHERE report_date = CURRENT_DATE();


-- 2. Price Trends & Volatility (Time Series)
--    Shows price vs 28-day moving average for key staples.
SELECT
    report_date,
    commodity,
    min_price,
    AVG(min_price) OVER (
        PARTITION BY commodity
        ORDER BY report_date
        ROWS BETWEEN 28 PRECEDING AND CURRENT ROW
    ) AS moving_avg_28d,
    volatility_index
FROM agroguard.gold.food_security_summary
WHERE commodity IN ('Tomato', 'Potato', 'Onion')
ORDER BY report_date DESC;


-- 3. Heatmap: Price Deviation by Commodity × Market
--    Uses the market_name column now populated in the alerts table.
SELECT
    commodity,
    market_name,
    ROUND(AVG(z_score), 2) AS avg_deviation,
    COUNT(*)               AS alert_count
FROM agroguard.gold.food_stress_alerts
GROUP BY commodity, market_name
ORDER BY avg_deviation DESC;


-- 4. Global vs Local Price Gap (last 90 days)
--    Normalised local price index vs FAO global index.
SELECT
    report_date,
    commodity,
    ROUND(
        (min_price / FIRST_VALUE(min_price) OVER (
            PARTITION BY commodity ORDER BY report_date
        )) * 100,
        2
    ) AS local_index,
    index_value AS global_index
FROM agroguard.gold.food_security_summary
WHERE report_date > DATE_SUB(CURRENT_DATE(), 90)
ORDER BY report_date;


-- 5. (NEW) 30-Day Price Forecast Overview
--    Latest Prophet predictions per commodity.
SELECT
    commodity,
    ds           AS forecast_date,
    ROUND(yhat, 2)       AS predicted_price,
    ROUND(yhat_lower, 2) AS lower_bound,
    ROUND(yhat_upper, 2) AS upper_bound
FROM agroguard.gold.price_forecasts
WHERE ds > CURRENT_DATE()
ORDER BY commodity, ds;


-- 6. (NEW) Regional Alert Summary
--    Aggregate view of food-stress alerts per region.
SELECT
    region,
    COUNT(*)                   AS total_alerts,
    ROUND(AVG(z_score), 2)     AS avg_z_score,
    ROUND(MAX(z_score), 2)     AS peak_z_score,
    MAX(report_date)           AS latest_alert_date
FROM agroguard.gold.food_stress_alerts
GROUP BY region
ORDER BY total_alerts DESC;
