"""
constraints.py: the HARD RULES, one function each.

Skeleton only. The solver (OR-Tools CP-SAT) must obey every rule here.
x[(s, d, sh)] = 1 means staff s works shift sh on day d, otherwise 0.
"""


def one_shift_per_day(model, x, inp):
    """No double booking: at most 1 shift per person per day.         (T3-03, T3-13)"""
    # for each staff s and day d:  sum of x[s, d, every shift] <= 1
    raise NotImplementedError


def coverage(model, x, inp):
    """Every shift has enough staff, e.g. 2 per shift.                 (T3-01, T3-02, T3-04, T3-16)"""
    # for each day d and shift sh:  sum of x[every staff, d, sh] >= inp.coverage
    raise NotImplementedError


def approved_leave(model, x, inp):
    """Nobody works on a day they have approved leave.                (T3-04, T3-09, T3-16)"""
    # for each (s, d) in inp.leave:  x[s, d, every shift] = 0
    raise NotImplementedError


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


ALL_HARD_RULES = [one_shift_per_day, coverage, approved_leave, weekly_hours,
                  rest_day_hk, rest_day_km, no_pagi_after_malam]
