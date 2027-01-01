"""Team 4 - R11: flag overloaded / underworked staff (T4-01 to T4-12).

Day 0 = Mon 1 Mar 2027. Shifts: Pagi 7 h, Petang 7 h, Malam 11 h. See team4_helpers.py for shared helpers.
"""
import pytest

from . import team4_adapter as A
from .conftest import make_staff
from .team4_helpers import *  # noqa: F401,F403

def _base20():
    staff = make_staff(20)
    spec = {p["id"]: [(d, "Pagi") for d in range((4, 5, 6)[i % 3])] for i, p in enumerate(staff)}  # 28/35/42 h
    return staff, spec


def _flags(staff, spec, cfg, leave=None, days=DAYS):
    r = A.flag_workload(roster_from(spec, staff), staff, cfg, leave=leave, days=days)
    return {(f["staff"], f["week"]): f for f in r}


def test_T4_01_overloaded_flagged(cfg):
    staff, spec = _base20()
    spec["N01"] = [(d, "Pagi") for d in range(5)] + [(5, "Malam")]            # 46 h
    f = _flags(staff, spec, cfg)
    assert set(f) == {("N01", 0)}
    assert f[("N01", 0)]["flag"] == "overloaded" and f[("N01", 0)]["hours"] == 46


def test_T4_02_underworked_flagged(cfg):
    staff, spec = _base20()
    spec["N02"] = [(0, "Pagi"), (1, "Pagi")]                                   # 14 h
    f = _flags(staff, spec, cfg)
    assert set(f) == {("N02", 0)}
    assert f[("N02", 0)]["flag"] == "underworked" and f[("N02", 0)]["hours"] == 14


def test_T4_03_exactly_42h_not_overloaded(cfg):
    staff, spec = _base20()
    spec["N03"] = [(d, "Pagi") for d in range(6)]                              # 42 h
    assert ("N03", 0) not in _flags(staff, spec, cfg)


def test_T4_04_43h_is_overloaded(cfg):
    staff, spec = _base20()
    spec["N04"] = [(0, "Malam"), (2, "Malam"), (3, "Pagi"), (4, "Pagi"), (5, "Pagi")]   # 43 h
    f = _flags(staff, spec, cfg)
    assert f[("N04", 0)]["flag"] == "overloaded" and f[("N04", 0)]["hours"] == 43


def test_T4_05_exactly_28h_not_underworked(cfg):
    staff, spec = _base20()
    spec["N05"] = [(d, "Pagi") for d in range(4)]                              # 28 h
    assert ("N05", 0) not in _flags(staff, spec, cfg)


def test_T4_06_21h_is_underworked(cfg):
    staff, spec = _base20()
    spec["N06"] = [(d, "Pagi") for d in range(3)]                              # 21 h
    f = _flags(staff, spec, cfg)
    assert f[("N06", 0)]["flag"] == "underworked" and f[("N06", 0)]["hours"] == 21


def test_T4_07_even_roster_no_flags(cfg):
    staff, spec = _base20()
    assert _flags(staff, spec, cfg) == {}


def test_T4_08_approved_leave_not_flagged_underworked(cfg):
    staff = make_staff(1, prefix="G")
    spec = {"G01": [(0, "Pagi"), (1, "Pagi")]}                                 # 14 h, leave on days 2-4
    f = _flags(staff, spec, cfg, leave={"G01": {2, 3, 4}})
    assert ("G01", 0) not in f


def test_T4_09_zero_shifts_flagged_underworked(cfg):
    staff = make_staff(1, prefix="H")
    f = _flags(staff, {"H01": []}, cfg)
    assert f[("H01", 0)]["flag"] == "underworked" and f[("H01", 0)]["hours"] == 0


def test_T4_10_hours_checked_per_week_not_averaged(cfg):
    staff = make_staff(1, prefix="J")
    ok_week = [(0, "Malam"), (2, "Malam"), (3, "Pagi"), (4, "Pagi")]           # 36 h
    bad_week = [(d, "Pagi") for d in range(5)] + [(5, "Malam")]                # 46 h
    spec = {"J01": [(d + 7 * w, k) for w in range(3) for d, k in ok_week] + [(d + 21, k) for d, k in bad_week]}
    f = _flags(staff, spec, cfg, days=28)
    assert set(f) == {("J01", 3)} and f[("J01", 3)]["flag"] == "overloaded"


def test_T4_11_flags_update_after_edit(cfg):
    staff, spec = _base20()
    spec["N01"] = [(d, "Pagi") for d in range(5)] + [(5, "Malam")]             # 46 h
    assert ("N01", 0) in _flags(staff, spec, cfg)
    spec["N01"] = spec["N01"][2:]                                              # two 7 h shifts removed -> 32 h
    f = _flags(staff, spec, cfg)
    assert ("N01", 0) not in f


@pytest.mark.skip(reason="Manual/UI: log in as staff, open the workload flags page or its URL; expect access denied")
def test_T4_12_staff_cannot_open_workload_flags():
    pass
