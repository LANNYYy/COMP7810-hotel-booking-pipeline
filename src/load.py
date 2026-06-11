"""
load.py
-------
Load the transformed DataFrame into a DuckDB analytical database.

DuckDB is chosen because:
  - Zero-infrastructure setup (file-based or in-memory)
  - Columnar storage ideal for analytical queries
  - Compatible with the PyArrow / Parquet ecosystem
  - SQL-first interface familiar to data engineers

Schema
------
  bookings       – core fact table
  dim_hotel      – hotel type dimension
  dim_country    – country dimension
"""

import logging
import duckdb
import pandas as pd
from pathlib import Path

logger = logging.getLogger(__name__)

FACT_TABLE = "bookings"
DB_PATH = "data/hotel_bookings.duckdb"


def load(df: pd.DataFrame, db_path: str = DB_PATH, mode: str = "replace") -> None:
    """
    Load transformed data into DuckDB.

    Args:
        df:       Cleaned DataFrame from transform().
        db_path:  Path to DuckDB file. Pass ':memory:' for in-memory.
        mode:     'replace' (full refresh) or 'append' (incremental).
    """
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(db_path)

    _create_schema(con)

    if mode == "replace":
        logger.info(f"Full refresh: loading {len(df):,} rows into '{FACT_TABLE}'")
        con.execute(f"DELETE FROM {FACT_TABLE}")
    else:
        logger.info(f"Append mode: inserting {len(df):,} rows into '{FACT_TABLE}'")

    con.execute(f"INSERT INTO {FACT_TABLE} SELECT * FROM df")

    _refresh_dimensions(con)
    _log_summary(con)
    con.close()


def _create_schema(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {FACT_TABLE} (
            hotel                           VARCHAR,
            is_canceled                     INTEGER,
            lead_time                       INTEGER,
            arrival_date                    DATE,
            arrival_date_year               INTEGER,
            arrival_date_month              VARCHAR,
            arrival_date_week_number        INTEGER,
            arrival_date_day_of_month       INTEGER,
            stays_in_weekend_nights         INTEGER,
            stays_in_week_nights            INTEGER,
            adults                          INTEGER,
            children                        INTEGER,
            babies                          INTEGER,
            meal                            VARCHAR,
            country                         VARCHAR,
            market_segment                  VARCHAR,
            distribution_channel            VARCHAR,
            is_repeated_guest               INTEGER,
            previous_cancellations          INTEGER,
            previous_bookings_not_canceled  INTEGER,
            reserved_room_type              VARCHAR,
            assigned_room_type              VARCHAR,
            booking_changes                 INTEGER,
            deposit_type                    VARCHAR,
            agent                           INTEGER,
            company                         INTEGER,
            days_in_waiting_list            INTEGER,
            customer_type                   VARCHAR,
            adr                             DOUBLE,
            required_car_parking_spaces     INTEGER,
            total_of_special_requests       INTEGER,
            reservation_status              VARCHAR,
            reservation_status_date         DATE,
            total_nights                    INTEGER,
            total_guests                    DOUBLE,
            revenue_per_stay                DOUBLE,
            is_room_upgraded                INTEGER,
            is_family                       INTEGER
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS dim_hotel (
            hotel        VARCHAR PRIMARY KEY,
            booking_count INTEGER,
            cancel_rate  DOUBLE,
            avg_adr      DOUBLE
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS dim_country (
            country       VARCHAR PRIMARY KEY,
            booking_count INTEGER,
            cancel_rate   DOUBLE
        )
    """)


def _refresh_dimensions(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("DELETE FROM dim_hotel")
    con.execute(f"""
        INSERT INTO dim_hotel
        SELECT
            hotel,
            COUNT(*)                              AS booking_count,
            AVG(is_canceled)                      AS cancel_rate,
            AVG(adr)                              AS avg_adr
        FROM {FACT_TABLE}
        GROUP BY hotel
    """)

    con.execute("DELETE FROM dim_country")
    con.execute(f"""
        INSERT INTO dim_country
        SELECT
            country,
            COUNT(*)         AS booking_count,
            AVG(is_canceled) AS cancel_rate
        FROM {FACT_TABLE}
        GROUP BY country
    """)


def _log_summary(con: duckdb.DuckDBPyConnection) -> None:
    total = con.execute(f"SELECT COUNT(*) FROM {FACT_TABLE}").fetchone()[0]
    hotels = con.execute("SELECT hotel, booking_count, ROUND(cancel_rate*100,1) AS cancel_pct FROM dim_hotel").fetchall()
    logger.info(f"Database summary — total rows: {total:,}")
    for row in hotels:
        logger.info(f"  {row[0]}: {row[1]:,} bookings, {row[2]}% cancellation rate")
