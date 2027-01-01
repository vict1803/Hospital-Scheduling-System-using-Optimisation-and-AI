"""
Unit tests for generate_roster() in src/roster_engine/generator.py.
These call the engine directly (no browser, no web app).

Run from the project folder:   python -m pytest "tests/T3-Roster_Generation/test_engine_generate.py" -v
"""
from collections import Counter
from datetime import date

from src.roster_engine.generator import generate_roster, roster_days
from src.roster_engine.inputs import RosterInput


def make_input(staff_count=20, rotation="Weekly", coverage=2, leave=None):
    """Helper: 'Staff 01', 'Staff 02', ... starting 1 Mar 2027."""
    return RosterInput(
        days=roster_days(date(2027, 3, 1), rotation),
        staff=[f"Staff {i:02d}" for i in range(1, staff_count + 1)],
        leave=leave or set(),
        coverage=coverage,
    )


def test_weekly_roster_is_made():                      # R05, T3-01
    inp = make_input()
    result = generate_roster(inp)
    assert result.ok
    assert {d for _, d, _ in result.assignments} == set(inp.days)     # exactly 1-7 Mar


def test_every_shift_has_2_staff():                    # T3-01, T3-02
    inp = make_input()
    result = generate_roster(inp)
    per_shift = Counter((d, sh) for _, d, sh in result.assignments)
    assert all(per_shift[(d, sh)] >= 2 for d in inp.days for sh in inp.shifts)


def test_no_double_booking():                          # T3-03
    result = generate_roster(make_input())
    per_person_day = Counter((s, d) for s, d, _ in result.assignments)
    assert max(per_person_day.values()) == 1


def test_staff_on_leave_get_no_shifts():               # T3-04: 3 staff on leave 3-5 Mar
    leave = {(f"Staff {i:02d}", date(2027, 3, d)) for i in (1, 2, 3) for d in (3, 4, 5)}
    result = generate_roster(make_input(leave=leave))
    assert result.ok
    assert [(s, d) for s, d, _ in result.assignments if (s, d) in leave] == []


def test_monthly_roster_is_made():                     # R06, T3-12
    inp = make_input(staff_count=50, rotation="Monthly")
    result = generate_roster(inp)
    assert result.ok and len({d for _, d, _ in result.assignments}) == 28


def test_too_few_staff_gives_message_and_no_roster():  # T3-10
    result = generate_roster(make_input(staff_count=3))
    assert not result.ok
    assert result.assignments == []
    assert "coverage" in result.message.lower()