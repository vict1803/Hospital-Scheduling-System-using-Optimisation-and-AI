"""Team 4 - R23: rules and thresholds come from config (T4-31 to T4-40).

Day 0 = Mon 1 Mar 2027. Shifts: Pagi 7 h, Petang 7 h, Malam 11 h. See team4_helpers.py for shared helpers.
"""
import copy
import re

import pytest

from . import team4_adapter as A
from .conftest import make_staff
from .team4_helpers import *  # noqa: F401,F403

CODE_PATTERNS = [r"\b(42|45|40)\b", r"\b0?7:00\b", r"\b14:00\b", r"\b21:00\b", r"\b0?8:00\b",
                 r"\b[7-9]\s*(am|pm)\b", r"['\"](Pagi|Petang|Malam)['\"]"]


def test_T4_31_no_hardcoded_rule_values():
    if not A.SRC_FILES:
        pytest.skip("no engine source found; set T4_SRC_DIR")
    hits = []
    for f in A.SRC_FILES:
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if line.strip().startswith("#"):
                continue
            for pat in CODE_PATTERNS:
                if re.search(pat, line, re.I):
                    hits.append("%s:%d: %s" % (f.name, i, line.strip()))
    assert not hits, "possible hard-coded rule values (review each):\n" + "\n".join(hits)


def _tight9():
    return make_staff(9)


def test_T4_32_limit_change_needs_no_code_change(cfg):
    before = src_hash()
    r42 = solved(A.generate_roster(_tight9(), cfg, DAYS, seed=1))
    cfg["weekly_limit"]["nurse"] = 40
    r40 = solved(A.generate_roster(_tight9(), cfg, DAYS, seed=1))
    assert max(hours_by_staff(r40, cfg, _tight9()).values()) <= 40
    assert A.check_roster(r40, _tight9(), cfg, days=DAYS) == []
    assert src_hash() == before
    assert r42 is not r40


def test_T4_33_each_role_follows_its_own_limit(cfg):
    staff = make_staff(9, "N", prefix="N") + make_staff(5, "D", role="doctor", prefix="D")
    cfg["coverage"] = 1
    roster = solved(A.generate_roster(staff, cfg, DAYS, seed=1))
    hrs = hours_by_staff(roster, cfg, staff)
    assert all(h <= 42 for s, h in hrs.items() if s.startswith("N"))
    assert all(h <= 45 for s, h in hrs.items() if s.startswith("D"))
    low_doc = copy.deepcopy(cfg); low_doc["weekly_limit"]["doctor"] = 20
    res = A.generate_roster(staff, low_doc, DAYS, seed=1)
    assert res.status == "INFEASIBLE" and "weekly" in res.message.lower()        # doctor limit is read per role
    low_nurse = copy.deepcopy(cfg); low_nurse["weekly_limit"]["nurse"] = 10
    assert A.generate_roster(staff, low_nurse, DAYS, seed=1).status == "INFEASIBLE"   # nurse limit read separately


def test_T4_34_shift_time_change_from_config(cfg):
    cfg["shifts"]["Pagi"].update(end="15:00", hours=8)
    staff = make_staff(10)
    roster = solved(A.generate_roster(staff, cfg, DAYS, seed=1))
    assert A.check_roster(roster, staff, cfg, days=DAYS) == []
    assert max(hours_by_staff(roster, cfg, staff).values()) <= 42


def test_T4_35_coverage_change_from_config(cfg):
    cfg["coverage"] = 3
    staff = make_staff(20)
    roster = solved(A.generate_roster(staff, cfg, DAYS, seed=1))
    assert A.find_shortages(roster, staff, cfg, DAYS) == []
    assert A.check_roster(roster, staff, cfg, days=DAYS) == []


def test_T4_36_published_roster_unaffected_by_later_config_change(cfg):
    staff = make_staff(20)
    published = solved(A.generate_roster(staff, cfg, DAYS, seed=1))
    snapshot = copy.deepcopy(published)
    later = copy.deepcopy(cfg); later["weekly_limit"]["nurse"] = 40
    solved(A.generate_roster(staff, later, DAYS, seed=1))
    assert published == snapshot


@pytest.mark.skip(reason="Manual/UI: staff user opens rule settings page or its URL; expect access denied, config unchanged")
def test_T4_37_staff_cannot_open_rule_settings():
    pass


@pytest.mark.parametrize("bad", ["", 0, -5, "abc"])
def test_T4_38_invalid_limit_rejected_previous_value_kept(cfg, bad):
    bad_cfg = copy.deepcopy(cfg)
    bad_cfg["weekly_limit"]["nurse"] = bad
    with pytest.raises(A.ConfigError):
        A.load_config(bad_cfg)
    assert A.load_config(cfg)["weekly_limit"]["nurse"] == 42


def test_T4_39_limit_below_one_shift_gives_no_roster(cfg):
    cfg["weekly_limit"]["nurse"] = 5
    res = A.generate_roster(make_staff(20), cfg, DAYS, seed=1)
    assert res.status == "INFEASIBLE" and res.roster == {}
    assert "weekly" in res.message.lower()


def test_T4_40_missing_role_limit_reported(cfg):
    staff = make_staff(5, "D", role="icu_doctor", prefix="D")
    with pytest.raises(A.ConfigError, match="icu_doctor"):
        A.generate_roster(staff, cfg, DAYS, seed=1)
