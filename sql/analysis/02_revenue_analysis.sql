-- =============================================================
-- Revenue Analysis
-- Metric: ADR (Average Daily Rate) and revenue_per_stay
-- Only considers non-canceled, checked-out bookings
-- =============================================================

-- 1. Monthly revenue trend (all years combined)
SELECT
    arrival_date_month,
    hotel,
    COUNT(*)                                        AS bookings,
    ROUND(AVG(adr), 2)                              AS avg_adr,
    ROUND(SUM(revenue_per_stay), 0)                 AS total_revenue
FROM bookings
WHERE is_canceled = 0
GROUP BY arrival_date_month, hotel
ORDER BY hotel,
         -- sort months chronologically
         CASE arrival_date_month
             WHEN 'January'   THEN 1  WHEN 'February'  THEN 2
             WHEN 'March'     THEN 3  WHEN 'April'     THEN 4
             WHEN 'May'       THEN 5  WHEN 'June'      THEN 6
             WHEN 'July'      THEN 7  WHEN 'August'    THEN 8
             WHEN 'September' THEN 9  WHEN 'October'   THEN 10
             WHEN 'November'  THEN 11 WHEN 'December'  THEN 12
         END;

-- ---------------------------------------------------------------
-- 2. Revenue by market segment
-- ---------------------------------------------------------------
SELECT
    market_segment,
    COUNT(*)                                        AS bookings,
    ROUND(AVG(adr), 2)                              AS avg_adr,
    ROUND(SUM(revenue_per_stay), 0)                 AS total_revenue,
    ROUND(AVG(total_nights), 1)                     AS avg_stay_nights
FROM bookings
WHERE is_canceled = 0
GROUP BY market_segment
ORDER BY total_revenue DESC;

-- ---------------------------------------------------------------
-- 3. Revenue by country (top 15)
-- ---------------------------------------------------------------
SELECT
    country,
    COUNT(*)                                        AS bookings,
    ROUND(SUM(revenue_per_stay), 0)                 AS total_revenue,
    ROUND(AVG(adr), 2)                              AS avg_adr
FROM bookings
WHERE is_canceled = 0
GROUP BY country
ORDER BY total_revenue DESC
LIMIT 15;

-- ---------------------------------------------------------------
-- 4. Room-type pricing comparison
-- ---------------------------------------------------------------
SELECT
    assigned_room_type,
    COUNT(*)                                        AS bookings,
    ROUND(AVG(adr), 2)                              AS avg_adr,
    ROUND(MIN(adr), 2)                              AS min_adr,
    ROUND(MAX(adr), 2)                              AS max_adr
FROM bookings
WHERE is_canceled = 0 AND adr > 0
GROUP BY assigned_room_type
ORDER BY avg_adr DESC;

-- ---------------------------------------------------------------
-- 5. Revenue impact of cancellations (lost revenue)
-- ---------------------------------------------------------------
SELECT
    hotel,
    ROUND(SUM(CASE WHEN is_canceled = 1 THEN revenue_per_stay ELSE 0 END), 0)
        AS lost_revenue_estimate,
    ROUND(SUM(CASE WHEN is_canceled = 0 THEN revenue_per_stay ELSE 0 END), 0)
        AS realized_revenue,
    ROUND(
        SUM(CASE WHEN is_canceled = 1 THEN revenue_per_stay ELSE 0 END) * 100.0
        / NULLIF(SUM(revenue_per_stay), 0),
    2) AS lost_revenue_pct
FROM bookings
GROUP BY hotel;
