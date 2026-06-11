"""
extract.py
----------
Extract raw hotel booking data from CSV source.
Validates schema and logs ingestion stats.
"""

import logging
import pandas as pd
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

EXPECTED_COLUMNS = {
    "hotel", "is_canceled", "lead_time",
    "arrival_date_year", "arrival_date_month", "arrival_date_week_number",
    "arrival_date_day_of_month", "stays_in_weekend_nights", "stays_in_week_nights",
    "adults", "children", "babies", "meal", "country",
    "market_segment", "distribution_channel", "is_repeated_guest",
    "previous_cancellations", "previous_bookings_not_canceled",
    "reserved_room_type", "assigned_room_type", "booking_changes",
    "deposit_type", "agent", "company", "days_in_waiting_list",
    "customer_type", "adr", "required_car_parking_spaces",
    "total_of_special_requests", "reservation_status", "reservation_status_date"
}


def extract(source_path: str) -> pd.DataFrame:
    """
    Load raw hotel bookings CSV into a DataFrame.

    Args:
        source_path: Path to the CSV file.

    Returns:
        Raw DataFrame.

    Raises:
        FileNotFoundError: If the source file does not exist.
        ValueError: If the schema does not match expectations.
    """
    path = Path(source_path)
    if not path.exists():
        raise FileNotFoundError(f"Source file not found: {path}")

    logger.info(f"Reading data from: {path}")
    df = pd.read_csv(path, na_values=["NULL", ""])

    # Schema validation
    missing = EXPECTED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")

    logger.info(f"Extracted {len(df):,} rows, {len(df.columns)} columns")
    logger.info(f"Hotels: {df['hotel'].value_counts().to_dict()}")
    logger.info(
        f"Date range: {df['arrival_date_year'].min()} – {df['arrival_date_year'].max()}"
    )

    return df


if __name__ == "__main__":
    import sys
    src = sys.argv[1] if len(sys.argv) > 1 else "data/hotel_bookings.csv"
    df = extract(src)
    print(df.head())
