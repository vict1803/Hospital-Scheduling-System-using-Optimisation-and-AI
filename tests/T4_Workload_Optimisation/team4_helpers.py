"""Shared helpers for the Team 4 tests (not tests themselves).

Roster = {(staff_id, day_index): (shift, ward)}; day 0 = Mon 1 Mar 2027.
"""
import copy
import hashlib
import statistics

from . import team4_adapter as A
from .conftest import H1

DAYS = 7


def roster_from(spec, staff):
    """spec = {staff_id: [(day, shift), ...]} -> roster dict."""
    ward = {p["id"]: p["ward"] for p in staff}
    return {(s, d): (k, ward[s]) for s, items in spec.items() for d, k in items}


def hours_by_staff(roster, cfg, staff, days=DAYS, exclude=()):
    out = {p["id"]: 0 for p in staff if p["id"] not in exclude}
    for (s, d), (k, w) in roster.items():
        if s in out and d < days:
            out[s] += cfg["shifts"][k]["hours"]
    return out


def count_by_staff(roster, staff, pred, exclude=()):
    out = {p["id"]: 0 for p in staff if p["id"] not in exclude}
    for (s, d), (k, w) in roster.items():
        if s in out and pred(d, k):
            out[s] += 1
    return out


def sd(values):
    return statistics.pstdev(list(values))


def manual_roster(staff, cfg, days, leave=None):
    """A hand-style baseline: always picks the first free staff in list order (deliberately uneven)."""
    leave = leave or {}
    night = set(cfg.get("night_shifts", []))
    R, hrs = {}, {}
    for d in range(days):
        for k in cfg["shifts"]:
            picked = 0
            for p in staff:
                s = p["id"]
                if picked == cfg["coverage"]:
                    break
                if (s, d) in R or d in leave.get(s, ()):
                    continue
                wk = d // 7
                if hrs.get((s, wk), 0) + cfg["shifts"][k]["hours"] > cfg["weekly_limit"][p["role"]]:
                    continue
                if sum(1 for dd in range(wk * 7, min(days, wk * 7 + 7)) if (s, dd) in R) >= 6:
                    continue
                if d >= 2 and all((s, dd) in R and R[(s, dd)][0] in night for dd in (d - 2, d - 1)):
                    continue
                R[(s, d)] = (k, p["ward"])
                hrs[(s, wk)] = hrs.get((s, wk), 0) + cfg["shifts"][k]["hours"]
                picked += 1
    return R


def mini_cfg(shifts=("Pagi",), coverage=1):
    c = copy.deepcopy(H1)
    c["shifts"] = {k: c["shifts"][k] for k in shifts}
    c["night_shifts"] = [k for k in c["night_shifts"] if k in shifts]
    c["coverage"] = coverage
    return c


def n_changes(a, b):
    return sum(1 for k in set(a) | set(b) if a.get(k, (None,))[0] != b.get(k, (None,))[0])


def src_hash():
    h = hashlib.sha256()
    for f in sorted(A.SRC_FILES):
        h.update(f.read_bytes())
    return h.hexdigest()


def leave_of(events):
    out = {}
    for e in events:
        out.setdefault(e["staff"], set()).update(range(e["start"], e["end"] + 1))
    return out


def solved(res):
    assert res.status == "OK", res.message
    return res.roster
