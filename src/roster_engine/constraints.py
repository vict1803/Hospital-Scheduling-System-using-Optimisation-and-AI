"""
constraints.py: the HARD RULES, one function each.

Work in progress. The solver (OR-Tools CP-SAT) must obey every rule here.
x[(s, d, sh)] = 1 means staff s works shift sh on day d, otherwise 0.
Done: all 7 hard rules
"""


def works(x, inp, s, d):
    """1 if staff s works ANY shift on day d, else 0 (Pagi + Petang + Malam)."""
    return sum(x[(s, d, sh)] for sh in inp.shifts)


def one_shift_per_day(model, x, inp):
    """No double booking: at most 1 shift per person per day.         (T3-03, T3-13)"""
    for s in inp.staff:
        for d in inp.days:
            # Pagi + Petang + Malam for this person on this day must be 0 or 1
            model.Add(sum(x[(s, d, sh)] for sh in inp.shifts) <= 1)


def coverage(model, x, inp):
    """Every shift has enough staff, e.g. 2 per shift.                 (T3-01, T3-02, T3-04, T3-16)"""
    for d in inp.days:
        for sh in inp.shifts:
            # number of people on this shift on this day must be at least the coverage
            model.Add(sum(x[(s, d, sh)] for s in inp.staff) >= inp.coverage)


def approved_leave(model, x, inp):
    """Nobody works on a day they have approved leave.                (T3-04, T3-09, T3-16)"""
    for (s, d) in inp.leave:
        if s in inp.staff and d in inp.days:      # ignore leave outside this roster
            for sh in inp.shifts:
                model.Add(x[(s, d, sh)] == 0)     # every shift that day is switched OFF


def weekly_hours(model, x, inp):
    """Nobody goes over the weekly hours limit, e.g. 42 h.           (T3-40 to T3-43, T3-45, T3-60, T3-61)"""
    # Weeks of 7 days from the roster start (week 1 = days 1-7, week 2 = days 8-14 ...)   (T3-41)
    # A shift counts in the week of the day it STARTS, so Malam 9pm Sun -> 8am Mon
    # is counted once only                                                                  (T3-46)
    # (this also stops 4 x Malam = 44 h, T3-61)
    for start in range(0, len(inp.days), 7):
        week = inp.days[start:start + 7]
        for s in inp.staff:
            hours_this_week = sum(x[(s, d, sh)] * hours
                                  for d in week for sh, hours in inp.shifts.items())
            model.Add(hours_this_week <= inp.weekly_hours_limit)


def rest_day_hk(model, x, inp):
    """HK: at least 1 day off in EVERY 7-day window.                  (T3-05, T3-14, T3-56)"""
    # For each staff and EVERY 7-day window (days 1-7, 2-8, 3-9 ...): days worked <= 6
    # Windows slide one day at a time, so week boundaries are covered too.
    for s in inp.staff:
        for i in range(len(inp.days) - 6):
            window = inp.days[i:i + 7]
            model.Add(sum(works(x, inp, s, d) for d in window) <= 6)


def rest_day_km(model, x, inp):
    """KM: after 2 Malam nights in a row, the next day is off.        (T3-06, T3-15)"""
    # If Malam on day d AND Malam on day d+1, then NO shift on day d+2.
    # Written as one sum:  Malam(d) + Malam(d+1) + works(d+2) <= 2
    #   both nights (1 + 1) -> works(d+2) must be 0
    #   only one night       -> working on d+2 is still allowed
    if "Malam" not in inp.shifts:
        return
    for s in inp.staff:
        for i in range(len(inp.days) - 2):
            d0, d1, d2 = inp.days[i], inp.days[i + 1], inp.days[i + 2]
            model.Add(x[(s, d0, "Malam")] + x[(s, d1, "Malam")] + works(x, inp, s, d2) <= 2)


def no_pagi_after_malam(model, x, inp):
    """Malam ends 8am, Pagi starts 7am: they overlap, so not allowed.  (T3-31)"""
    # Malam on day d and Pagi on day d+1 cannot BOTH be on
    if "Malam" not in inp.shifts or "Pagi" not in inp.shifts:
        return
    for s in inp.staff:
        for i in range(len(inp.days) - 1):
            d0, d1 = inp.days[i], inp.days[i + 1]
            model.Add(x[(s, d0, "Malam")] + x[(s, d1, "Pagi")] <= 1)


# The rules the engine uses. Add each new rule to this list.
ALL_HARD_RULES = [one_shift_per_day, coverage, approved_leave, weekly_hours,
                  rest_day_hk, rest_day_km, no_pagi_after_malam]