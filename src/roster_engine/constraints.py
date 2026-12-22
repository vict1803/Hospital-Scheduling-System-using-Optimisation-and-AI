"""
constraints.py: the HARD RULES, one function each.

Work in progress. The solver (OR-Tools CP-SAT) must obey every rule here.
x[(s, d, sh)] = 1 means staff s works shift sh on day d, otherwise 0.
Done: one_shift_per_day, coverage, approved_leave
"""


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
    # split the days into weeks of 7 (week 1 = days 1-7, week 2 = days 8-14 ...)   (T3-41)
    # for each staff s and week w:  sum of (x[s, d, sh] * hours of sh) <= limit
    # a shift counts in the week of the day it STARTS, so Malam 9pm Sun to 8am Mon
    #   is counted once only                                                        (T3-46)
    # (this also stops 4 x Malam = 44 h, T3-61)
    raise NotImplementedError


def rest_day_hk(model, x, inp):
    """HK: at least 1 day off in EVERY 7-day window.                  (T3-05, T3-14, T3-56)"""
    # for each staff s and every 7-day window (days 1-7, 2-8, 3-9 ...):
    #   number of days worked <= 6
    raise NotImplementedError


def rest_day_km(model, x, inp):
    """KM: after 2 Malam nights in a row, the next day is off.        (T3-06, T3-15)"""
    # for each staff s and day d:
    #   if Malam on d AND Malam on d+1  ->  no shift at all on d+2
    raise NotImplementedError


def no_pagi_after_malam(model, x, inp):
    """Malam ends 8am, Pagi starts 7am: they overlap, so not allowed.  (T3-31)"""
    # for each staff s and day d:  Malam on d + Pagi on d+1 <= 1
    raise NotImplementedError


# The rules the engine uses. Add each rule here once it is coded.
# TODO: weekly_hours, rest_day_hk, rest_day_km, no_pagi_after_malam (Step 5)
ALL_HARD_RULES = [one_shift_per_day, coverage, approved_leave]