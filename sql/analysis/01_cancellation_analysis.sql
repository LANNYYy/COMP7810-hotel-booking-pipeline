-- =============================================================
-- Cancellation Analysis
-- Goal: understand which bookings are most at risk of cancellation
-- =============================================================

-- 1. Overall cancellation rate by hotel type
SELECT
    hotel,
    COUNT(*)                                        AS total_bookings,
    SUM(is_canceled)                                AS canceled,
    ROUND(AVG(is_canceled) * 100, 2)               AS cancel_rate_pct
FROM bookings
GROUP BY hotel
ORDER BY cancel_rate_pct DESC;

-- ---------------------------------------------------------------
-- 2. Cancellation rate by lead-time bucket
--    Hypothesis: longer lead time → higher cancellation risk
-- ---------------------------------------------------------------
SELECT
    CASE
        WHEN lead_time <= 7   THEN '0–7 days'
        WHEN lead_time <= 30  THEN '8–30 days'
        WHEN lead_time <= 90  THEN '31–90 days'
        WHEN lead_time <= 180 THEN '91–180 days'
        ELSE '> 180 days'
    END                                             AS lead_time_bucket,
    COUNT(*)                                        AS total_bookings,
    ROUND(AVG(is_canceled) * 100, 2)               AS cancel_rate_pct
FROM bookings
GROUP BY lead_time_bucket
ORDER BY MIN(lead_time);

-- ---------------------------------------------------------------
-- 3. Cancellation by deposit type
-- ---------------------------------------------------------------
SELECT
    deposit_type,
    COUNT(*)                                        AS total_bookings,
    ROUND(AVG(is_canceled) * 100, 2)               AS cancel_rate_pct
FROM bookings
GROUP BY deposit_type
ORDER BY cancel_rate_pct DESC;

-- ---------------------------------------------------------------
-- 4. Cancellation by market segment
-- ---------------------------------------------------------------
SELECT
    market_segment,
    COUNT(*)                                        AS total_bookings,
    ROUND(AVG(is_canceled) * 100, 2)               AS cancel_rate_pct
FROM bookings
GROUP BY market_segment
ORDER BY cancel_rate_pct DESC;

-- ---------------------------------------------------------------
-- 5. Repeat vs. new guest cancellation comparison
-- ---------------------------------------------------------------
SELECT
    is_repeated_guest,
    COUNT(*)                                        AS total_bookings,
    ROUND(AVG(is_canceled) * 100, 2)               AS cancel_rate_pct
FROM bookings
GROUP BY is_repeated_guest;
