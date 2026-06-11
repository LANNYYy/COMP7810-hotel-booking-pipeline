"""
Tests for transform.py
Run with: pytest tests/
"""

import pandas as pd
import pytest
from src.transform import transform


def _sample_df(**overrides) -> pd.DataFrame:
    """Return a minimal valid raw booking row."""
    base = {
        "hotel": "City Hotel",
        "is_canceled": 0,
        "lead_time": 14,
        "arrival_date_year": 2017,
        "arrival_date_month": "July",
        "arrival_date_week_number": 27,
        "arrival_date_day_of_month": 1,
        "stays_in_weekend_nights": 1,
        "stays_in_week_nights": 3,
        "adults": 2,
        "children": None,
        "babies": 0,
        "meal": "BB",
        "country": "PRT",
        "market_segment": "Online TA",
        "distribution_channel": "TA/TO",
        "is_repeated_guest": 0,
        "previous_cancellations": 0,
        "previous_bookings_not_canceled": 0,
        "reserved_room_type": "A",
        "assigned_room_type": "C",
        "booking_changes": 0,
        "deposit_type": "No Deposit",
        "agent": None,
        "company": None,
        "days_in_waiting_list": 0,
        "customer_type": "Transient",
        "adr": 120.0,
        "required_car_parking_spaces": 0,
        "total_of_special_requests": 1,
        "reservation_status": "Check-Out",
        "reservation_status_date": "2017-07-05",
    }
    base.update(overrides)
    return pd.DataFrame([base])


class TestTransform:

    def test_arrival_date_parsed(self):
        df = transform(_sample_df())
        assert pd.api.types.is_datetime64_any_dtype(df["arrival_date"])
        assert df["arrival_date"].iloc[0] == pd.Timestamp("2017-07-01")

    def test_total_nights_derived(self):
        df = transform(_sample_df(stays_in_weekend_nights=2, stays_in_week_nights=3))
        assert df["total_nights"].iloc[0] == 5

    def test_revenue_per_stay_derived(self):
        df = transform(_sample_df(adr=100.0, stays_in_weekend_nights=1, stays_in_week_nights=2))
        assert df["revenue_per_stay"].iloc[0] == pytest.approx(300.0)

    def test_children_null_filled(self):
        df = transform(_sample_df(children=None))
        assert df["children"].iloc[0] == 0

    def test_agent_null_filled(self):
        df = transform(_sample_df(agent=None))
        assert df["agent"].iloc[0] == -1

    def test_country_null_filled(self):
        df = transform(_sample_df(country=None))
        assert df["country"].iloc[0] == "Unknown"

    def test_room_upgrade_flagged(self):
        df = transform(_sample_df(reserved_room_type="A", assigned_room_type="C"))
        assert df["is_room_upgraded"].iloc[0] == 1

    def test_no_upgrade_when_same_room(self):
        df = transform(_sample_df(reserved_room_type="A", assigned_room_type="A"))
        assert df["is_room_upgraded"].iloc[0] == 0

    def test_negative_adr_removed(self):
        bad = _sample_df(adr=-10.0)
        good = _sample_df(adr=100.0)
        combined = pd.concat([bad, good], ignore_index=True)
        result = transform(combined)
        assert len(result) == 1
        assert result["adr"].iloc[0] == 100.0

    def test_zero_guest_removed(self):
        bad = _sample_df(adults=0, children=0, babies=0)
        result = transform(bad)
        assert len(result) == 0

    def test_is_family_flagged(self):
        df = transform(_sample_df(children=1, babies=0))
        assert df["is_family"].iloc[0] == 1

    def test_non_family(self):
        df = transform(_sample_df(children=0, babies=0))
        assert df["is_family"].iloc[0] == 0
