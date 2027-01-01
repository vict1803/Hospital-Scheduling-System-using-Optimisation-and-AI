"""Team 4 - R12: fairer than a manual roster (T4-13 to T4-20).

Day 0 = Mon 1 Mar 2027. Shifts: Pagi 7 h, Petang 7 h, Malam 11 h. See team4_helpers.py for shared helpers.
"""
import copy

import pytest

from . import team4_adapter as A
from .conftest import H1, make_staff
from .team4_helpers import *  # noqa: F401,F403

@pytest.fixture(scope="module")
def r12():
    cfg = copy.deepcopy(H1)
    staff = make_staff(20)
    try:
        eng = A.generate_roster(staff, cfg, DAYS, seed=1)
    except NotImplementedError:
        pytest.skip("adapter not wired yet: generate_roster")
    return cfg, staff, solved(eng), manual_roster(staff, cfg, DAYS)


def test_T4_13_engine_sd_not_worse_than_manual(r12):
    cfg, staff, eng, man = r12
    e, m = sd(hours_by_staff(eng, cfg, staff).values()), sd(hours_by_staff(man, cfg, staff).values())
    print("SD hours: engine %.2f, manual %.2f" % (e, m))
    assert e <= m + 1e-9


def test_T4_14_four_week_sd_not_worse_than_manual():
    cfg, staff = copy.deepcopy(H1), make_staff(50)
    eng = solved(A.generate_roster(staff, cfg, 28, seed=1, time_limit=90))
    man = manual_roster(staff, cfg, 28)
    e, m = sd(hours_by_staff(eng, cfg, staff, 28).values()), sd(hours_by_staff(man, cfg, staff, 28).values())
    print("SD 28-day hours: engine %.2f, manual %.2f" % (e, m))
    assert e <= m + 1e-9


def test_T4_15_night_shift_sd(r12):
    cfg, staff, eng, man = r12
    night = lambda d, k: k in cfg["night_shifts"]
    assert sd(count_by_staff(eng, staff, night).values()) <= sd(count_by_staff(man, staff, night).values()) + 1e-9


def test_T4_16_weekend_gap(r12):
    cfg, staff, eng, man = r12
    wk = lambda d, k: d % 7 in (5, 6)
    gap = lambda r: max(count_by_staff(r, staff, wk).values()) - min(count_by_staff(r, staff, wk).values())
    assert gap(eng) <= gap(man)


def test_T4_17_fair_roster_has_no_hard_violations(r12):
    cfg, staff, eng, man = r12
    assert A.check_roster(eng, staff, cfg, days=DAYS) == []


def test_T4_18_coverage_still_met(r12):
    cfg, staff, eng, man = r12
    for d in range(DAYS):
        for k in cfg["shifts"]:
            assert sum(1 for (s, dd), (kk, w) in eng.items() if dd == d and kk == k) >= cfg["coverage"]


def test_T4_19_leave_staff_excluded_from_fairness(cfg):
    staff = make_staff(20)
    away = [p["id"] for p in staff[-3:]]
    leave = {s: set(range(DAYS)) for s in away}
    eng = solved(A.generate_roster(staff, cfg, DAYS, leave=leave, seed=1))
    man = manual_roster(staff, cfg, DAYS, leave=leave)
    e = sd(hours_by_staff(eng, cfg, staff, exclude=away).values())
    m = sd(hours_by_staff(man, cfg, staff, exclude=away).values())
    assert not any(s in away for (s, d) in eng)
    assert e <= m + 1e-9


def test_T4_20_higher_fairness_weight_not_less_fair(cfg):
    staff = make_staff(20)
    lo, hi = copy.deepcopy(cfg), copy.deepcopy(cfg)
    lo["fairness_weight"], hi["fairness_weight"] = 0, 10
    r_lo = solved(A.generate_roster(staff, lo, DAYS, seed=1))
    r_hi = solved(A.generate_roster(staff, hi, DAYS, seed=1))
    assert sd(hours_by_staff(r_hi, hi, staff).values()) <= sd(hours_by_staff(r_lo, lo, staff).values()) + 1e-9
    assert A.check_roster(r_lo, staff, lo, days=DAYS) == [] and A.check_roster(r_hi, staff, hi, days=DAYS) == []
