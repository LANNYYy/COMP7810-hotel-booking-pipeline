-- =============================================================
-- Hotel Booking Data Warehouse — Schema Definition
-- Engine: DuckDB (analytical / OLAP)
-- =============================================================

-- ---------------------------------------------------------------
-- FACT TABLE: bookings
-- One row per hotel reservation
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bookings (
    -- identifiers & status
    hotel                           VARCHAR        NOT NULL,   -- 'City Hotel' | 'Resort Hotel'
    is_canceled                     INTEGER        NOT NULL,   -- 1 = canceled
    reservation_status              VARCHAR,                    -- Check-Out | Canceled | No-Show
    reservation_status_date         DATE,

    -- booking lead & timing
    lead_time                       INTEGER,                    -- days between booking and arrival
    arrival_date                    DATE,
    arrival_date_year               INTEGER,
    arrival_date_month              VARCHAR,
    arrival_date_week_number        INTEGER,
    arrival_date_day_of_month       INTEGER,

    -- length of stay
    stays_in_weekend_nights         INTEGER,
    stays_in_week_nights            INTEGER,
    total_nights                    INTEGER,                    -- derived

    -- guest composition
    adults                          INTEGER,
    children                        INTEGER,
    babies                          INTEGER,
    total_guests                    DOUBLE,                     -- derived
    is_family                       INTEGER,                    -- derived flag

    -- source & segment
    country                         VARCHAR,
    market_segment                  VARCHAR,
    distribution_channel            VARCHAR,
    agent                           INTEGER,                    -- -1 = unknown
    company                         INTEGER,                    -- -1 = unknown
    is_repeated_guest               INTEGER,
    customer_type                   VARCHAR,

    -- room
    meal                            VARCHAR,
    reserved_room_type              VARCHAR,
    assigned_room_type              VARCHAR,
    is_room_upgraded                INTEGER,                    -- derived flag
    required_car_parking_spaces     INTEGER,

    -- history & changes
    previous_cancellations          INTEGER,
    previous_bookings_not_canceled  INTEGER,
    booking_changes                 INTEGER,
    days_in_waiting_list            INTEGER,
    deposit_type                    VARCHAR,
    total_of_special_requests       INTEGER,

    -- revenue
    adr                             DOUBLE,                     -- Average Daily Rate (USD)
    revenue_per_stay                DOUBLE                      -- derived: adr × total_nights
);

-- ---------------------------------------------------------------
-- DIMENSION: dim_hotel
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dim_hotel (
    hotel          VARCHAR PRIMARY KEY,
    booking_count  INTEGER,
    cancel_rate    DOUBLE,
    avg_adr        DOUBLE
);

-- ---------------------------------------------------------------
-- DIMENSION: dim_country
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dim_country (
    country        VARCHAR PRIMARY KEY,
    booking_count  INTEGER,
    cancel_rate    DOUBLE
);
