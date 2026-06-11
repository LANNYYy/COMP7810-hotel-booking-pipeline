-- =============================================================
-- Customer Segmentation Analysis
-- Goal: profile guest types to support targeted strategies
-- =============================================================

-- 1. Guest composition overview
SELECT
    customer_type,
    hotel,
    COUNT(*)                                AS bookings,
    ROUND(AVG(is_canceled) * 100, 2)       AS cancel_rate_pct,
    ROUND(AVG(adr), 2)                      AS avg_adr,
    ROUND(AVG(total_nights), 1)             AS avg_stay_nights,
    ROUND(AVG(total_of_special_requests), 2) AS avg_special_requests
FROM bookings
WHERE is_canceled = 0
GROUP BY customer_type, hotel
ORDER BY customer_type, hotel;

-- ---------------------------------------------------------------
-- 2. Family vs. non-family bookings
-- ---------------------------------------------------------------
SELECT
    CASE WHEN is_family = 1 THEN 'Family' ELSE 'Non-Family' END AS guest_type,
    hotel,
    COUNT(*)                                AS bookings,
    ROUND(AVG(adr), 2)                      AS avg_adr,
    ROUND(AVG(total_nights), 1)             AS avg_stay_nights,
    ROUND(AVG(is_room_upgraded) * 100, 1)  AS upgrade_rate_pct
FROM bookings
WHERE is_canceled = 0
GROUP BY is_family, hotel
ORDER BY hotel, guest_type;

-- ---------------------------------------------------------------
-- 3. Meal plan preference by market segment
-- ---------------------------------------------------------------
SELECT
    market_segment,
    meal,
    COUNT(*)                                AS bookings,
    ROUND(COUNT(*) * 100.0
        / SUM(COUNT(*)) OVER (PARTITION BY market_segment), 2)
                                            AS segment_share_pct
FROM bookings
WHERE is_canceled = 0
GROUP BY market_segment, meal
ORDER BY market_segment, bookings DESC;

-- ---------------------------------------------------------------
-- 4. High-value guest identification
--    (top 10% by revenue_per_stay, non-canceled)
-- ---------------------------------------------------------------
WITH ranked AS (
    SELECT
        country,
        customer_type,
        market_segment,
        adr,
        total_nights,
        revenue_per_stay,
        NTILE(10) OVER (ORDER BY revenue_per_stay DESC) AS revenue_decile
    FROM bookings
    WHERE is_canceled = 0 AND revenue_per_stay > 0
)
SELECT
    country,
    customer_type,
    market_segment,
    COUNT(*)                                AS guests,
    ROUND(AVG(adr), 2)                      AS avg_adr,
    ROUND(AVG(total_nights), 1)             AS avg_nights
FROM ranked
WHERE revenue_decile = 1    -- top 10%
GROUP BY country, customer_type, market_segment
ORDER BY guests DESC
LIMIT 20;

-- ---------------------------------------------------------------
-- 5. Booking channel effectiveness
-- ---------------------------------------------------------------
SELECT
    distribution_channel,
    COUNT(*)                                AS total_bookings,
    ROUND(AVG(is_canceled) * 100, 2)       AS cancel_rate_pct,
    ROUND(AVG(adr), 2)                      AS avg_adr,
    ROUND(AVG(is_repeated_guest) * 100, 2) AS repeat_guest_rate_pct
FROM bookings
GROUP BY distribution_channel
ORDER BY total_bookings DESC;
