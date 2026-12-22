"""
Unit tests for speed and repeatability (R22) of generate_roster().
These call the engine directly (no browser, no web app).

Run from the project folder:   python -m pytest "tests/T3-Roster_Generation/test_engine_speed.py" -v -s
(-s shows the printed solve times, so you can record them in the report)
"""
from datetime import date

from src.roster_engine.generator import generate_roster, roster_days
from src.roster_engine.inputs import RosterInput

TIME_LIMIT_S = 90        # report Table 4.4


def make_input(staff_count, rotation, seed=42, time_limit_s=TIME_LIMIT_S, leave=None):
    """Helper: 'Staff 01', 'Staff 02', ... starting 1 Mar 2027, coverage 2."""
    return RosterInput(
        days=roster_days(date(2027, 3, 1), rotation),
        staff=[f"Staff {i:02d}" for i in range(1, staff_count + 1)],
        leave=leave or set(),
        coverage=2,
        seed=seed,
        time_limit_s=time_limit_s,
    )


def test_50_staff_weekly_within_90_seconds():          # T3-49
    result = generate_roster(make_input(50, "Weekly"))
    print(f"\n50 staff weekly: {result.solve_time_s} s")
    assert result.ok and result.solve_time_s <= TIME_LIMIT_S


def test_50_staff_monthly_within_90_seconds():         # T3-50
    result = generate_roster(make_input(50, "Monthly"))
    print(f"\n50 staff monthly: {result.solve_time_s} s")
    assert result.ok and result.solve_time_s <= TIME_LIMIT_S


def test_80_staff_times_are_recorded():                # T3-54, T3-63 (reported, no pass/fail on time)
    for rotation in ("Weekly", "Monthly"):
        result = generate_roster(make_input(80, rotation))
        print(f"\n80 staff {rotation.lower()}: {result.solve_time_s} s")
        assert result.ok


def test_same_seed_gives_same_roster():                # T3-52: run 3 times, compare
    rosters = [sorted(generate_roster(make_input(50, "Weekly", seed=42)).assignments) for _ in range(3)]
    assert rosters[0] == rosters[1] == rosters[2]


def test_leave_does_not_push_past_90_seconds():        # T3-64: 10 of 50 staff on leave 3-5 Mar
    leave = {(f"Staff {i:02d}", date(2027, 3, d)) for i in range(1, 11) for d in (3, 4, 5)}
    result = generate_roster(make_input(50, "Weekly", leave=leave))
    assert result.ok and result.solve_time_s <= TIME_LIMIT_S


def test_time_limit_reached_saves_no_roster():         # T3-55: a tiny limit forces a time-out
    result = generate_roster(make_input(80, "Monthly", time_limit_s=0.0001))
    assert not result.ok
    assert result.assignments == []                    # nothing partial is returned
    assert "time limit" in result.message.lower()