"""
pipeline.py
-----------
Main ETL entry point.

Usage:
    python -m src.pipeline --source data/hotel_bookings.csv
    python -m src.pipeline --source data/hotel_bookings.csv --db data/hotel.duckdb --mode append
"""

import argparse
import logging
import sys
import time

from src.extract import extract
from src.transform import transform
from src.load import load

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s – %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("pipeline.log"),
    ],
)
logger = logging.getLogger("pipeline")


def run(source: str, db_path: str, mode: str) -> None:
    start = time.time()
    logger.info("=" * 60)
    logger.info("Hotel Booking ETL Pipeline — START")
    logger.info("=" * 60)

    try:
        logger.info("[1/3] EXTRACT")
        raw = extract(source)

        logger.info("[2/3] TRANSFORM")
        clean = transform(raw)

        logger.info("[3/3] LOAD")
        load(clean, db_path=db_path, mode=mode)

        elapsed = time.time() - start
        logger.info(f"Pipeline completed successfully in {elapsed:.2f}s")

    except Exception as exc:
        logger.exception(f"Pipeline failed: {exc}")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Hotel Booking ETL Pipeline")
    parser.add_argument("--source", default="data/hotel_bookings.csv",
                        help="Path to raw CSV file")
    parser.add_argument("--db", default="data/hotel_bookings.duckdb",
                        help="Path to DuckDB output file")
    parser.add_argument("--mode", choices=["replace", "append"], default="replace",
                        help="Load mode: full refresh or incremental append")
    args = parser.parse_args()

    run(source=args.source, db_path=args.db, mode=args.mode)


if __name__ == "__main__":
    main()
