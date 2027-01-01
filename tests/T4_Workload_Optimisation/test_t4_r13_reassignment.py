"""Team 4 - R13: reassign underworked staff to a short-staffed ward (T4-21 to T4-30).

Day 0 = Mon 1 Mar 2027. Shifts: Pagi 7 h, Petang 7 h, Malam 11 h. See team4_helpers.py for shared helpers.
"""
import copy

from . import team4_adapter as A
from .conftest import make_staff
from .team4_helpers import *  # noqa: F401,F403

def _two_wards(a=4, b=2):
    return make_staff(a, "A", prefix="A") + make_staff(b, "B", prefix="B")


def _short(roster, staff, cfg, ward, day, shift):
    return [s for s in A.find_shortages(roster, staff, cfg, DAYS)
            if (s["ward"], s["day"], s["shift"]) == (ward, day, shift)]


def _scenario_21(cfg):
    """Ward B has nobody on Petang day 1. A1 (21 h) and A2 (28 h) are off; A3, A4 are Ward A's own cover."""
    staff = _two_wards()
    spec = {"A01": [(d, "Pagi") for d in (2, 3, 4)],
            "A02": [(d, "Pagi") for d in (2, 3, 4, 5)],
            "A03": [(1, "Petang")], "A04": [(1, "Petang")]}
    roster = roster_from(spec, staff)
    return staff, roster, _short(roster, staff, cfg, "B", 1, "Petang")


def test_T4_21_shortage_filled_from_other_ward(cfg):
    staff, roster, short = _scenario_21(cfg)
    assert short and short[0]["needed"] == 2
    res = A.propose_reassignment(roster, staff, cfg, short)
    assert {p["staff"] for p in res.proposals} == {"A01", "A02"}
    assert all(p["to_ward"] == "B" and p["day"] == 1 and p["shift"] == "Petang" for p in res.proposals)
    assert res.unresolved == []


def test_T4_22_donor_ward_keeps_coverage(cfg):
    staff, roster, short = _scenario_21(cfg)
    new = A.apply_proposals(roster, A.propose_reassignment(roster, staff, cfg, short).proposals)
    in_a = [1 for (s, d), (k, w) in new.items() if d == 1 and k == "Petang" and w == "A"]
    assert len(in_a) >= cfg["coverage"]


def test_T4_23_donor_limit_and_least_worked_first(cfg):
    staff = make_staff(3, "A", prefix="A") + make_staff(1, "B", prefix="B")
    spec = {"A01": [(d, "Pagi") for d in (2, 3, 4)],        # 21 h
            "A02": [(d, "Pagi") for d in (2, 3, 4, 5)],     # 28 h
            "A03": [(d, "Pagi") for d in range(6)]}         # 42 h
    roster = roster_from(spec, staff)
    sh = {"ward": "B", "day": 6, "shift": "Petang", "needed": 2}
    res = A.propose_reassignment(roster, staff, cfg, [sh])
    assert {p["staff"] for p in res.proposals} == {"A01", "A02"}            # A3 would reach 49 h
    one = A.propose_reassignment(roster, staff, cfg, [{**sh, "needed": 1}])
    assert [p["staff"] for p in one.proposals] == ["A01"]                  # least-worked first


def test_T4_24_skills_respected(cfg):
    staff = [{"id": "A01", "role": "nurse", "ward": "A", "skills": set()},
             {"id": "A02", "role": "nurse", "ward": "A", "skills": {"icu"}},
             {"id": "B01", "role": "nurse", "ward": "B", "skills": {"icu"}}]
    roster = roster_from({"A01": [(0, "Pagi"), (1, "Pagi")], "A02": [(0, "Pagi"), (1, "Pagi"), (2, "Pagi")]}, staff)
    sh = {"ward": "B", "day": 4, "shift": "Pagi", "needed": 2, "skill": "icu"}
    res = A.propose_reassignment(roster, staff, cfg, [sh])
    assert [p["staff"] for p in res.proposals] == ["A02"]
    assert res.unresolved and res.unresolved[0]["needed"] == 1


def test_T4_25_rest_rule_and_leave_respected(cfg):
    staff = make_staff(2, "A", prefix="A") + make_staff(1, "B", prefix="B")
    roster = roster_from({"A01": [(0, "Malam"), (1, "Malam")]}, staff)          # KM rest day = day 2
    sh = {"ward": "B", "day": 2, "shift": "Pagi", "needed": 1}
    res = A.propose_reassignment(roster, staff, cfg, [sh], leave={"A02": {2}})
    assert res.proposals == [] and res.unresolved[0]["needed"] == 1


def test_T4_26_proposal_needs_admin_decision(cfg):
    staff, roster, short = _scenario_21(cfg)
    before = copy.deepcopy(roster)
    res = A.propose_reassignment(roster, staff, cfg, short)
    assert roster == before                                            # reject path: nothing changed by proposing
    new = A.apply_proposals(roster, res.proposals)                     # accept path
    assert new[("A01", 1)] == ("Petang", "B") and new[("A02", 1)] == ("Petang", "B")
    assert A.check_roster(new, staff, cfg, days=DAYS, skip=("coverage",)) == []


def test_T4_27_donor_ward_at_minimum_is_not_used(cfg):
    staff = make_staff(2, "A", prefix="A") + make_staff(1, "B", prefix="B")
    roster = roster_from({"A01": [(1, "Petang")], "A02": [(1, "Petang")]}, staff)      # exactly 2 = minimum
    sh = {"ward": "B", "day": 1, "shift": "Petang", "needed": 1}
    res = A.propose_reassignment(roster, staff, cfg, [sh])
    assert res.proposals == [] and res.unresolved[0]["needed"] == 1


def test_T4_28_partial_fill_reports_remaining(cfg):
    staff = make_staff(2, "A", prefix="A") + make_staff(1, "B", prefix="B")
    sh = {"ward": "B", "day": 1, "shift": "Petang", "needed": 3}
    res = A.propose_reassignment({}, staff, cfg, [sh])
    assert len(res.proposals) == 2 and res.unresolved[0]["needed"] == 1


def test_T4_29_no_donor_reports_shortage(cfg):
    staff = make_staff(2, "A", prefix="A") + make_staff(2, "B", prefix="B")
    roster = roster_from({"A01": [(1, "Petang")], "A02": [(1, "Petang")]}, staff)
    sh = {"ward": "B", "day": 1, "shift": "Petang", "needed": 2}
    before = copy.deepcopy(roster)
    res = A.propose_reassignment(roster, staff, cfg, [sh])
    assert res.proposals == [] and res.unresolved[0]["needed"] == 2
    assert roster == before


def test_T4_30_one_donor_not_double_booked(cfg):
    staff = make_staff(1, "A", prefix="A")                      # the only possible donor
    shorts = [{"ward": "B", "day": 1, "shift": "Petang", "needed": 1},
              {"ward": "C", "day": 1, "shift": "Petang", "needed": 1}]
    res = A.propose_reassignment({}, staff, cfg, shorts)
    assert len(res.proposals) == 1 and res.proposals[0]["staff"] == "A01"
    assert sum(u["needed"] for u in res.unresolved) == 1
