"""Team 4 - R26: repair after emergency leave (T4-49 to T4-66).

Day 0 = Mon 1 Mar 2027. Shifts: Pagi 7 h, Petang 7 h, Malam 11 h. See team4_helpers.py for shared helpers.
"""
import copy
import time

import pytest

from . import team4_adapter as A
from .conftest import H1, make_staff
from .team4_helpers import *  # noqa: F401,F403

@pytest.fixture(scope="module")
def week20():
    cfg, staff = copy.deepcopy(H1), make_staff(20)
    try:
        res = A.generate_roster(staff, cfg, DAYS, seed=1)
    except NotImplementedError:
        pytest.skip("adapter not wired yet: generate_roster")
    return cfg, staff, solved(res)


def _busiest(roster, skip=()):
    counts = {}
    for (s, d) in roster:
        if s not in skip:
            counts[s] = counts.get(s, 0) + 1
    return sorted(counts, key=lambda s: (-counts[s], s))[0]


def _leave_events(roster, who, n=3):
    days = sorted(d for (s, d) in roster if s == who)[:n]
    return [{"staff": who, "start": d, "end": d} for d in days]


def _exact_cover_cells(roster, cfg, who, events):
    cells = {(e["start"], roster[(who, e["start"])][0]) for e in events}
    return {(d, k) for d, k in cells
            if sum(1 for (s, dd), (kk, w) in roster.items() if dd == d and kk == k) <= cfg["coverage"]}


def test_T4_49_conflict_detected_after_emergency_leave(week20):
    cfg, staff, pub = week20
    a = _busiest(pub); ev = _leave_events(pub, a)
    base = {k: v for k, v in pub.items() if k[1] not in leave_of(ev).get(k[0], ())}
    short = A.find_shortages(base, staff, cfg, DAYS)
    assert {(s["day"], s["shift"]) for s in short} == _exact_cover_cells(pub, cfg, a, ev) != set()


def test_T4_50_only_affected_shifts_change(week20):
    cfg, staff, pub = week20
    a = _busiest(pub); ev = _leave_events(pub, a)
    res = A.repair_roster(pub, staff, cfg, DAYS, ev)
    assert res.status == "OK"
    removed = [c for c in res.changes if c[0] == a]
    added = [c for c in res.changes if c[0] != a]
    assert len(removed) == len(ev) and all(c[3] is None for c in removed)
    assert all(c[2] is None and c[3] is not None for c in added)           # only new cover, nobody else moved
    assert len(res.changes) == len(ev) + len(_exact_cover_cells(pub, cfg, a, ev))


def test_T4_51_repaired_roster_has_no_violations(week20):
    cfg, staff, pub = week20
    a = _busiest(pub); ev = _leave_events(pub, a)
    res = A.repair_roster(pub, staff, cfg, DAYS, ev)
    assert A.check_roster(solved(res), staff, cfg, leave_of(ev), DAYS) == []


def test_T4_52_replacement_never_exceeds_weekly_limit(cfg):
    c = mini_cfg()
    staff = make_staff(3)
    pub = roster_from({"N03": [(d, "Pagi") for d in range(6)], "N01": [(6, "Pagi")]}, staff)   # N03 = 42 h
    ev = [{"staff": "N01", "start": 6, "end": 6}]
    ok = A.repair_roster(pub, staff, c, DAYS, ev)
    assert ok.status == "OK" and ("N02", 6) in ok.roster and ("N03", 6) not in ok.roster
    # N01 and N02 are away all week, so only N03 (already 42 h) could cover day 6
    away = {"N02": set(range(DAYS)), "N01": set(range(6))}
    blocked = A.repair_roster(pub, staff, c, DAYS, ev, existing_leave=away)
    assert blocked.status == "INFEASIBLE" and blocked.roster == pub


def test_T4_53_replacement_respects_night_rest_day():
    c = mini_cfg(("Pagi", "Malam"))
    staff = make_staff(3)
    spec = {"N01": [(d, "Pagi") for d in range(5)],
            "N02": [(1, "Malam"), (2, "Malam")],                  # KM rest day on day 3
            "N03": [(0, "Malam"), (3, "Malam"), (4, "Malam")]}
    pub = roster_from(spec, staff)
    assert A.check_roster(pub, staff, c, days=5) == []
    ev = [{"staff": "N01", "start": 3, "end": 3}]
    res = A.repair_roster(pub, staff, c, 5, ev)
    if res.status == "OK":                                         # a valid reshuffle may exist; the KM rule must still hold
        assert A.check_roster(res.roster, staff, c, leave_of(ev), 5) == []
    staff4 = staff + make_staff(1, prefix="X")
    res4 = A.repair_roster(pub, staff4, c, 5, ev)
    assert res4.status == "OK"
    assert A.check_roster(res4.roster, staff4, c, leave_of(ev), 5) == []
    assert ("N02", 3) not in res4.roster or ("N02", 1) not in res4.roster or ("N02", 2) not in res4.roster


def test_T4_54_repair_changes_fewer_cells_than_full_regeneration(week20):
    cfg, staff, pub = week20
    a = _busiest(pub); ev = _leave_events(pub, a)
    repaired = solved(A.repair_roster(pub, staff, cfg, DAYS, ev))
    regen = solved(A.generate_roster(staff, cfg, DAYS, leave=leave_of(ev), seed=1))
    print("changed cells: repair %d, regeneration %d" % (n_changes(pub, repaired), n_changes(pub, regen)))
    assert n_changes(pub, repaired) < n_changes(pub, regen)


def test_T4_55_surplus_shift_needs_no_replacement():
    c = mini_cfg(coverage=2)
    staff = make_staff(4)
    pub = roster_from({s: [(d, "Pagi") for d in range(3)] for s in ("N01", "N02", "N03")}, staff)
    res = A.repair_roster(pub, staff, c, 3, [{"staff": "N03", "start": 1, "end": 1}])
    assert res.status == "OK" and res.changes == [("N03", 1, "Pagi", None)]


def test_T4_56_two_leaves_same_shift_both_replaced():
    c = mini_cfg(coverage=2)
    staff = make_staff(4)
    pub = roster_from({s: [(d, "Pagi") for d in range(3)] for s in ("N01", "N02")}, staff)
    ev = [{"staff": s, "start": 1, "end": 1} for s in ("N01", "N02")]
    res = A.repair_roster(pub, staff, c, 3, ev)
    assert {ch[0] for ch in res.changes if ch[2] is None} == {"N03", "N04"}
    assert A.check_roster(solved(res), staff, c, leave_of(ev), 3) == []


def test_T4_57_second_repair_builds_on_first(week20):
    cfg, staff, pub = week20
    a = _busiest(pub); ev1 = _leave_events(pub, a)
    r1 = A.repair_roster(pub, staff, cfg, DAYS, ev1)
    assert r1.status == "OK"
    added = {(c[0], c[1]): c[3] for c in r1.changes if c[2] is None}
    b = _busiest(r1.roster, skip={a} | {s for s, d in added})
    ev2 = _leave_events(r1.roster, b, 1)
    r2 = A.repair_roster(r1.roster, staff, cfg, DAYS, ev2, existing_leave=leave_of(ev1))
    assert r2.status == "OK"
    assert A.check_roster(r2.roster, staff, cfg, {**leave_of(ev1), **leave_of(ev2)}, DAYS) == []
    assert all(r2.roster.get(k, (None,))[0] == v for k, v in added.items())      # first repair kept


def test_T4_58_repair_time_on_qmc1():
    qcfg, qstaff, qdays = A.load_qmc1()
    pub = solved(A.generate_roster(qstaff, qcfg, qdays, seed=1, time_limit=90))
    busy = sorted({s for s, d in pub}, key=lambda s: -sum(1 for k in pub if k[0] == s))[:2]
    ev = [{"staff": s, "start": 3, "end": 4} for s in busy]
    t0 = time.time()
    res = A.repair_roster(pub, qstaff, qcfg, qdays, ev, time_limit=60)
    wall = time.time() - t0
    print("QMC-1 repair: %.1f s (target <= 60 s)" % wall)
    assert res.status == "OK" and wall <= 60


def test_T4_59_infeasible_repair_not_published(week20):
    cfg, staff, pub = week20
    ev = [{"staff": p["id"], "start": 0, "end": 6} for p in staff[:17]]
    res = A.repair_roster(pub, staff, cfg, DAYS, ev)
    assert res.status == "INFEASIBLE" and "coverage" in res.message.lower()
    assert res.roster == pub and res.publication == "NONE"


def test_T4_60_solver_time_limit_leaves_no_partial_roster(week20):
    cfg, staff, pub = week20
    ev = _leave_events(pub, _busiest(pub))
    res = A.repair_roster(pub, staff, cfg, DAYS, ev, time_limit=0.001)
    if res.status != "TIMEOUT":
        pytest.skip("solver finished inside the limit; use a harder instance (e.g. 80 staff, 28 days)")
    assert res.roster == pub and res.publication == "NONE" and res.message


@pytest.mark.parametrize("events", [
    [],
    [{"staff": None, "start": 1, "end": 1}],
    [{"staff": "N01", "start": 4, "end": 2}],
], ids=["no-leave", "no-staff", "end-before-start"])
def test_T4_61_invalid_leave_form_rejected(week20, events):
    cfg, staff, pub = week20
    before, log = copy.deepcopy(pub), len(A.get_audit_log())
    with pytest.raises(ValueError):
        A.repair_roster(pub, staff, cfg, DAYS, events)
    assert pub == before and len(A.get_audit_log()) == log


@pytest.mark.skip(reason="Manual/UI: staff user tries to enter emergency leave or call its URL; expect access denied")
def test_T4_62_staff_cannot_enter_emergency_leave():
    pass


def test_T4_63_urgent_repair_goes_live_for_review(week20):
    cfg, staff, pub = week20
    ev = _leave_events(pub, _busiest(pub), 1)
    res = A.repair_roster(pub, staff, cfg, DAYS, ev, urgent=True)
    assert res.status == "OK" and res.publication == "LIVE" and res.needs_review


def test_T4_64_planned_repair_stays_draft(week20):
    cfg, staff, pub = week20
    ev = _leave_events(pub, _busiest(pub), 1)
    res = A.repair_roster(pub, staff, cfg, DAYS, ev, urgent=False)
    assert res.status == "OK" and res.publication == "DRAFT" and not res.needs_review


def test_T4_65_repair_is_logged_and_original_kept(week20):
    cfg, staff, pub = week20
    original = copy.deepcopy(pub)
    ev = _leave_events(pub, _busiest(pub))
    n = len(A.get_audit_log())
    res = A.repair_roster(pub, staff, cfg, DAYS, ev, entered_by="admin01")
    log = A.get_audit_log()
    assert len(log) == n + 1
    e = log[-1]
    assert e["entered_by"] == "admin01" and e["time"] and e["leave"] == ev and list(e["changes"]) == list(res.changes)
    assert pub == original


def test_T4_66_repair_fills_gap_from_other_ward():
    c = mini_cfg(coverage=1)
    staff = make_staff(2, "A", prefix="A") + make_staff(1, "B", prefix="B")
    pub = roster_from({"B01": [(d, "Pagi") for d in range(3)], "A01": [(d, "Pagi") for d in range(3)]}, staff)
    ev = [{"staff": "B01", "start": 1, "end": 1}]
    res = A.repair_roster(pub, staff, c, 3, ev, allow_cross_ward=True)
    assert res.status == "OK" and res.roster[("A02", 1)] == ("Pagi", "B")
    assert A.find_shortages(res.roster, staff, c, 3) == []
    assert A.check_roster(res.roster, staff, c, leave_of(ev), 3) == []
