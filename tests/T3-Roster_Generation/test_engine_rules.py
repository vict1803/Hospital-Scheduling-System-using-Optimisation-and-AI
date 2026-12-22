"""
Unit tests for the 4 extra hard rules in src/roster_engine/constraints.py:
42 h weekly limit, HK rest day, KM rest day, no Pagi after Malam.
These call the engine directly (no browser, no web app).

Run from the project folder:   python -m pytest "tests/T3-Roster_Generation/test_engine_rules.py" -v
"""
from collections import Counter
from datetime import date, timedelta

from src.roster_engine.generator import generate_roster, roster_days
from src.roster_engine.inputs import RosterInput


def make_input(staff_count=20, rotation="Weekly", limit=42):
    """Helper: 'Staff 01', 'Staff 02', ... starting 1 Mar 2027, coverage 2."""
    return RosterInput(
        days=roster_days(date(2027, 3, 1), rotation),
        staff=[f"Staff {i:02d}" for i in range(1, staff_count + 1)],
        leave=set(),
        coverage=2,
        weekly_hours_limit=limit,
    )


def weekly_hours(result, inp):
    """{(staff, week number): hours}, counting each shift in the week it starts."""
    totals = Counter()
    for s, d, sh in result.assignments:
        week = (d - inp.days[0]).days // 7
        totals[(s, week)] += inp.shifts[sh]
    return totals


def test_no_one_over_42_hours_weekly():                # T3-40
    inp = make_input()
    result = generate_roster(inp)
    assert result.ok
    assert max(weekly_hours(result, inp).values()) <= 42


def test_no_one_over_42_hours_in_any_week_of_a_month(): # T3-41
    inp = make_input(staff_count=50, rotation="Monthly")
    result = generate_roster(inp)
    assert result.ok
    assert max(weekly_hours(result, inp).values()) <= 42


def test_changed_limit_of_40_hours_is_followed():      # T3-43
    inp = make_input(limit=40)
    result = generate_roster(inp)
    assert result.ok
    assert max(weekly_hours(result, inp).values()) <= 40


def test_no_one_has_4_night_shifts_in_a_week():        # T3-61: 4 x 11 h = 44 h > 42 h
    result = generate_roster(make_input())
    nights = Counter(s for s, _, sh in result.assignments if sh == "Malam")
    assert max(nights.values()) <= 3


def test_rest_day_in_every_7_day_window():             # T3-05, T3-14 (HK)
    inp = make_input(staff_count=50, rotation="Monthly")
    result = generate_roster(inp)
    worked = {(s, d) for s, d, _ in result.assignments}
    for s in inp.staff:
        for i in range(len(inp.days) - 6):
            window = inp.days[i:i + 7]
            assert sum((s, d) in worked for d in window) <= 6


def test_rest_day_after_two_nights():                  # T3-06, T3-15 (KM)
    inp = make_input(staff_count=50, rotation="Monthly")
    result = generate_roster(inp)
    nights = {(s, d) for s, d, sh in result.assignments if sh == "Malam"}
    worked = {(s, d) for s, d, _ in result.assignments}
    for s, d in nights:
        if (s, d + timedelta(days=1)) in nights:
            assert (s, d + timedelta(days=2)) not in worked


def test_no_pagi_straight_after_malam():               # T3-31 (Malam ends 8am, Pagi starts 7am)
    result = generate_roster(make_input())
    shifts = {(s, d, sh) for s, d, sh in result.assignments}
    for s, d, sh in shifts:
        if sh == "Malam":
            assert (s, d + timedelta(days=1), "Pagi") not in shifts


def test_hours_limit_makes_roster_impossible():        # T3-48: 7 nurses x 42 h < 350 h needed
    result = generate_roster(make_input(staff_count=7))
    assert not result.ok and result.assignments == []
    assert "hour" in result.message.lower()