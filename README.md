# Hotel Booking Data Pipeline

An end-to-end **ETL data pipeline** built in Python, demonstrating core Data Engineering skills — data ingestion, schema validation, transformation, analytical modelling, and SQL-driven business insights.

> **Dataset:** [Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) — 119,390 reservations across a City Hotel and a Resort Hotel (2015–2017).

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Data Processing | pandas |
| Analytical DB | DuckDB (columnar OLAP) |
| SQL Analysis | DuckDB-flavoured SQL |
| Testing | pytest |
| Version Control | Git |

---

## Project Structure

```
hotel-booking-pipeline/
├── src/
│   ├── extract.py          # Ingest CSV, validate schema
│   ├── transform.py        # Clean, enrich, derive features
│   ├── load.py             # Load to DuckDB (fact + dim tables)
│   └── pipeline.py         # ETL orchestration entry point
├── sql/
│   ├── schema.sql          # Data warehouse schema
│   └── analysis/
│       ├── 01_cancellation_analysis.sql
│       ├── 02_revenue_analysis.sql
│       ├── 03_seasonality_analysis.sql
│       └── 04_customer_segmentation.sql
├── tests/
│   └── test_transform.py   # Unit tests for transformation logic
├── data/                   # Place raw CSV here (not tracked by Git)
├── requirements.txt
└── .gitignore
```

---

## Pipeline Design

```
[CSV Source]
     │
     ▼
 extract.py  ── schema validation, null handling, ingestion logging
     │
     ▼
 transform.py ── date parsing, feature engineering, anomaly removal
     │           • arrival_date (parsed datetime)
     │           • total_nights, total_guests, revenue_per_stay
     │           • is_room_upgraded, is_family (flags)
     ▼
  load.py ── writes to DuckDB
     │        • bookings (fact table)
     │        • dim_hotel, dim_country (dimension tables)
     ▼
 sql/analysis/ ── SQL queries for BI / reporting layer
```

---

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/hotel-booking-pipeline.git
cd hotel-booking-pipeline

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add the raw CSV
# Download from Kaggle and place at: data/hotel_bookings.csv

# 4. Run the full pipeline
python -m src.pipeline --source data/hotel_bookings.csv

# 5. Run tests
pytest tests/ -v
```

---

## Key Transformations

| Step | Detail |
|---|---|
| Date parsing | Combined `arrival_date_year/month/day` → `arrival_date` (DATE) |
| Null handling | `agent`, `company` → `-1`; `children` → `0`; `country` → `"Unknown"` |
| Feature engineering | `total_nights`, `total_guests`, `revenue_per_stay`, `is_room_upgraded`, `is_family` |
| Data quality | Removed rows with negative ADR, zero guests, and exact duplicates |

---

## SQL Analysis Highlights

### 1. Cancellation Analysis (`01_cancellation_analysis.sql`)
- Cancellation rate by hotel type, lead-time bucket, deposit type, and market segment
- Finding: bookings made **>180 days in advance** have significantly higher cancellation rates

### 2. Revenue Analysis (`02_revenue_analysis.sql`)
- Monthly ADR trends by hotel type
- Revenue by market segment and top source countries
- Estimated lost revenue from cancellations

### 3. Seasonality (`03_seasonality_analysis.sql`)
- Weekly arrival volume by year
- Average lead time and ADR by season
- Year-over-year booking growth

### 4. Customer Segmentation (`04_customer_segmentation.sql`)
- Customer type profiling (Transient, Group, Contract, Transient-Party)
- Family vs. non-family spend patterns
- High-value guest identification (top 10% by revenue_per_stay)
- Distribution channel effectiveness

---

## Data Model

```
bookings (fact)
 ├── hotel          ──▶  dim_hotel
 └── country        ──▶  dim_country
```

The schema is defined in `sql/schema.sql` and enforced on load.

---

## Skills Demonstrated

- **ETL pipeline design** — modular Extract / Transform / Load separation
- **Data modelling** — star schema with fact and dimension tables
- **Data quality** — schema validation, anomaly detection, null strategy
- **Analytical SQL** — window functions (`NTILE`, `OVER/PARTITION BY`), CTEs, conditional aggregation
- **Software engineering** — logging, CLI argument parsing, unit testing, `.gitignore`
- **Columnar databases** — DuckDB for OLAP workloads
