"""
Unit tests for roster_days() in src/roster_engine/generator.py.
These call the function directly (no browser, no web app).

Run from the project folder:   python -m pytest "tests/T3-Roster_Generation/test_engine_roster_days.py" -v
"""
from datetime import date

import pytest

from src.roster_engine.generator import roster_days


def test_weekly_gives_7_days():                       # R05, T3-01
    days = roster_days(date(2027, 3, 1), "Weekly")
    assert len(days) == 7
    assert days[0] == date(2027, 3, 1) and days[-1] == date(2027, 3, 7)


def test_monthly_gives_28_days():                     # R06, T3-12
    days = roster_days(date(2027, 3, 1), "Monthly")
    assert len(days) == 28
    assert days[-1] == date(2027, 3, 28)


def test_week_crossing_into_april():                  # T3-08
    days = roster_days(date(2027, 3, 29), "Weekly")
    assert days[-1] == date(2027, 4, 4)


def test_month_crossing_end_of_february():            # T3-18
    days = roster_days(date(2027, 2, 15), "Monthly")
    assert days[-1] == date(2027, 3, 14)


def test_month_crossing_new_year():                   # T3-19
    days = roster_days(date(2027, 12, 20), "Monthly")
    assert days[-1] == date(2028, 1, 16)


def test_can_start_midweek():                         # T3-56 (3 Mar 2027 is a Wednesday)
    days = roster_days(date(2027, 3, 3), "Monthly")
    assert days[0] == date(2027, 3, 3) and days[-1] == date(2027, 3, 30)


def test_missing_start_date_is_rejected():            # T3-11, T3-21
    with pytest.raises(ValueError, match="start date"):
        roster_days(None, "Weekly")


def test_missing_rotation_is_rejected():              # T3-59
    with pytest.raises(ValueError, match="rotation"):
        roster_days(date(2027, 3, 1), "")