-- =============================================================
-- Seasonality & Occupancy Analysis
-- Goal: identify peak/off-peak periods and booking patterns
-- =============================================================

-- 1. Arrival volume by week number across years
SELECT
    arrival_date_year               AS year,
    arrival_date_week_number        AS week,
    COUNT(*)                        AS arrivals,
    ROUND(AVG(adr), 2)              AS avg_adr
FROM bookings
WHERE is_canceled = 0
GROUP BY year, week
ORDER BY year, week;

-- ---------------------------------------------------------------
-- 2. Booking lead time distribution by season
-- ---------------------------------------------------------------
SELECT
    CASE
        WHEN arrival_date_month IN ('December', 'January', 'February') THEN 'Winter'
        WHEN arrival_date_month IN ('March', 'April', 'May')           THEN 'Spring'
        WHEN arrival_date_month IN ('June', 'July', 'August')          THEN 'Summer'
        ELSE 'Autumn'
    END                             AS season,
    hotel,
    COUNT(*)                        AS bookings,
    ROUND(AVG(lead_time), 1)        AS avg_lead_days,
    ROUND(AVG(adr), 2)              AS avg_adr
FROM bookings
WHERE is_canceled = 0
GROUP BY season, hotel
ORDER BY season, hotel;

-- ---------------------------------------------------------------
-- 3. Average length of stay by month
-- ---------------------------------------------------------------
SELECT
    arrival_date_month,
    hotel,
    ROUND(AVG(total_nights), 2)     AS avg_total_nights,
    ROUND(AVG(stays_in_weekend_nights), 2) AS avg_weekend_nights,
    ROUND(AVG(stays_in_week_nights), 2)    AS avg_weekday_nights
FROM bookings
WHERE is_canceled = 0 AND total_nights > 0
GROUP BY arrival_date_month, hotel
ORDER BY hotel,
         CASE arrival_date_month
             WHEN 'January' THEN 1 WHEN 'February' THEN 2 WHEN 'March'    THEN 3
             WHEN 'April'   THEN 4 WHEN 'May'      THEN 5 WHEN 'June'     THEN 6
             WHEN 'July'    THEN 7 WHEN 'August'   THEN 8 WHEN 'September' THEN 9
             WHEN 'October' THEN 10 WHEN 'November' THEN 11 WHEN 'December' THEN 12
         END;

-- ---------------------------------------------------------------
-- 4. Year-over-year booking growth
-- ---------------------------------------------------------------
SELECT
    arrival_date_year,
    COUNT(*)                                AS total_bookings,
    SUM(is_canceled)                        AS canceled,
    COUNT(*) - SUM(is_canceled)             AS confirmed,
    ROUND(AVG(adr), 2)                      AS avg_adr
FROM bookings
GROUP BY arrival_date_year
ORDER BY arrival_date_year;
