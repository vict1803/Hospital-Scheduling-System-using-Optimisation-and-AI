"""
Unit tests for quick_feasibility_check() in src/roster_engine/generator.py.
These call the function directly (no browser, no web app).

Run from the project folder:   python -m pytest "tests/T3-Roster_Generation/test_engine_feasibility.py" -v
"""
from datetime import date

from src.roster_engine.generator import quick_feasibility_check, roster_days
from src.roster_engine.inputs import RosterInput


def make_input(staff_count, rotation="Weekly", coverage=2, limit=42, leave=None):
    """Helper: build a RosterInput with 'Staff 01', 'Staff 02', ... starting 1 Mar 2027."""
    return RosterInput(
        days=roster_days(date(2027, 3, 1), rotation),
        staff=[f"Staff {i:02d}" for i in range(1, staff_count + 1)],
        leave=leave or set(),
        coverage=coverage,
        weekly_hours_limit=limit,
    )


def test_20_staff_is_possible():                       # normal case (T3-01 setup)
    assert quick_feasibility_check(make_input(20)) is None


def test_too_few_staff_weekly():                       # T3-10: 6 needed a day, only 3
    message = quick_feasibility_check(make_input(3))
    assert "coverage" in message.lower()
    assert "6" in message and "3" in message           # states the shortfall


def test_too_few_staff_monthly():                      # T3-20
    message = quick_feasibility_check(make_input(3, rotation="Monthly"))
    assert "coverage" in message.lower()


def test_hours_limit_makes_it_impossible():            # T3-48: 350 h needed, 7 x 42 = 294 h
    message = quick_feasibility_check(make_input(7))
    assert "hour" in message.lower()
    assert "350" in message and "294" in message


def test_leave_counts_against_coverage():              # 6 staff, 1 on leave on 3 Mar -> only 5 that day
    message = quick_feasibility_check(make_input(6, leave={("Staff 01", date(2027, 3, 3))}))
    assert "coverage" in message.lower() and "2027-03-03" in message


def test_leave_but_still_enough_staff():               # T3-04: 20 staff, 3 on leave 3-5 Mar
    leave = {(f"Staff {i:02d}", date(2027, 3, d)) for i in (1, 2, 3) for d in (3, 4, 5)}
    assert quick_feasibility_check(make_input(20, leave=leave)) is None