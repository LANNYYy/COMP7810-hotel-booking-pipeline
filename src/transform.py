"""
transform.py
------------
Clean and enrich raw hotel booking data.

Transformations applied:
  1. Parse arrival_date into a proper datetime column.
  2. Derive total_nights, total_guests, revenue_per_stay.
  3. Standardise nulls in agent / company to -1 (unknown).
  4. Drop obvious duplicates.
  5. Flag room-type upgrades (reserved != assigned).
  6. Validate non-negative ADR.
"""

import logging
import pandas as pd

logger = logging.getLogger(__name__)

MONTH_MAP = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12,
}


def _parse_arrival_date(df: pd.DataFrame) -> pd.DataFrame:
    month_num = df["arrival_date_month"].map(MONTH_MAP)
    df["arrival_date"] = pd.to_datetime(
        dict(
            year=df["arrival_date_year"],
            month=month_num,
            day=df["arrival_date_day_of_month"],
        ),
        errors="coerce",
    )
    return df


def _derive_columns(df: pd.DataFrame) -> pd.DataFrame:
    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["total_guests"] = df["adults"] + df["children"].fillna(0) + df["babies"]
    df["revenue_per_stay"] = df["adr"] * df["total_nights"]
    df["is_room_upgraded"] = (
        df["reserved_room_type"] != df["assigned_room_type"]
    ).astype(int)
    df["is_family"] = (
        ((df["children"].fillna(0) > 0) | (df["babies"] > 0))
    ).astype(int)
    return df


def _clean_nulls(df: pd.DataFrame) -> pd.DataFrame:
    df["agent"] = df["agent"].fillna(-1).astype(int)
    df["company"] = df["company"].fillna(-1).astype(int)
    df["children"] = df["children"].fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown")
    return df


def _remove_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    # Drop rows with negative or unrealistically high ADR
    df = df[(df["adr"] >= 0) & (df["adr"] < 10_000)]
    # Drop rows where total guests == 0
    df = df[df["total_guests"] > 0]
    # Drop exact duplicates
    df = df.drop_duplicates()
    logger.info(f"Removed {before - len(df):,} anomalous / duplicate rows")
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all cleaning and enrichment steps.

    Args:
        df: Raw DataFrame from extract().

    Returns:
        Cleaned and enriched DataFrame.
    """
    logger.info("Starting transformation pipeline...")
    df = _parse_arrival_date(df)
    df = _clean_nulls(df)
    df = _derive_columns(df)
    df = _remove_anomalies(df)
    logger.info(f"Transformation complete. Output: {len(df):,} rows")
    return df
