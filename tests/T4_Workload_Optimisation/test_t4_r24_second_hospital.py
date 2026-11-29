"""Team 4 - R24: same engine, second hospital config (T4-41 to T4-48).

Day 0 = Mon 1 Mar 2027. Shifts: Pagi 7 h, Petang 7 h, Malam 11 h. See team4_helpers.py for shared helpers.
"""
import copy

import pytest

from . import team4_adapter as A
from .conftest import make_staff
from .team4_helpers import *  # noqa: F401,F403

def test_T4_41_second_hospital_config(cfg2):
    staff = make_staff(30, "W01", prefix="H")
    res = A.generate_roster(staff, cfg2, DAYS, seed=1)
    roster = solved(res)
    assert {k for k, w in roster.values()} <= set(cfg2["shifts"])
    assert A.check_roster(roster, staff, cfg2, days=DAYS) == []
    assert res.solve_seconds <= 90


def test_T4_42_checker_uses_second_hospital_limit(cfg2):
    staff = make_staff(1)
    roster = roster_from({"N01": [(d, "Early") for d in range(6)]}, staff)      # 6 x 8 h = 48 h
    ok = A.check_roster(roster, staff, cfg2, days=DAYS, skip=("coverage",))
    assert not [v for v in ok if v[0] == "hours"]
    strict = copy.deepcopy(cfg2); strict["weekly_limit"]["nurse"] = 42
    assert [v for v in A.check_roster(roster, staff, strict, days=DAYS, skip=("coverage",)) if v[0] == "hours"]


def test_T4_43_no_code_change_between_hospitals(cfg2):
    if not A.SRC_FILES:
        pytest.skip("no engine source found; set T4_SRC_DIR")
    before = src_hash()
    solved(A.generate_roster(make_staff(30, "W01", prefix="H"), cfg2, DAYS, seed=1))
    assert src_hash() == before


def test_T4_44_two_shift_hospital(cfg):
    cfg["shifts"] = {"Day": {"start": "07:00", "end": "19:00", "hours": 12},
                     "Night": {"start": "19:00", "end": "07:00", "hours": 12}}
    cfg["night_shifts"] = ["Night"]
    staff = make_staff(20)
    roster = solved(A.generate_roster(staff, cfg, DAYS, seed=1))
    assert {k for k, w in roster.values()} <= {"Day", "Night"}
    assert A.check_roster(roster, staff, cfg, days=DAYS) == []


def test_T4_45_qmc1_as_second_config():
    qcfg, qstaff, qdays = A.load_qmc1()
    res = A.generate_roster(qstaff, qcfg, qdays, seed=1, time_limit=90)
    roster = solved(res)
    assert A.check_roster(roster, qstaff, qcfg, days=qdays) == []
    print("QMC-1 solve time: %.1f s (target <= 90 s)" % res.solve_seconds)
    assert res.solve_seconds <= 90


def test_T4_46_hospital1_unchanged_after_hospital2(cfg, cfg2):
    staff = make_staff(20)
    first = solved(A.generate_roster(staff, cfg, DAYS, seed=1))
    solved(A.generate_roster(make_staff(30, "W01", prefix="H"), cfg2, DAYS, seed=1))
    again = solved(A.generate_roster(staff, cfg, DAYS, seed=1))
    assert first == again


def test_T4_47_incomplete_config_rejected(cfg2):
    del cfg2["shifts"]["Early"]["start"]
    with pytest.raises(A.ConfigError, match="start|shifts"):
        A.load_config(cfg2)


@pytest.mark.skip(reason="Manual/UI: open the roster view with Hospital 2 loaded; shift/ward/role names must come from its config")
def test_T4_48_names_come_from_config():
    pass
