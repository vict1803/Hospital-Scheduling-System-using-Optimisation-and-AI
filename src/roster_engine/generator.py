"""
generator.py: HOW a roster is built. This is the main file to explain.

Work in progress. Requirements: R05 (weekly), R06 (monthly), R07 (rotation per role),
R21 (hours limit, via constraints.py), R22 (time limit).
Tool: Google OR-Tools CP-SAT (as in the report).
Done: roster_days(), quick_feasibility_check()
"""
from datetime import timedelta

from .constraints import ALL_HARD_RULES
from .inputs import RosterInput, RosterResult

ROTATION_DAYS = {"Weekly": 7, "Monthly": 28}      # R05 = 7 days, R06 = 28 days


# =============================================================== R07: how many days?
def roster_days(start_date, rotation_length):
    """Turn a start date + the role's rotation setting into the list of days.

    Tests: T3-08, T3-11, T3-18, T3-19, T3-21 to T3-23, T3-25, T3-56, T3-59
    """
    # Step 1: no start date -> stop with a clear message                      (T3-11, T3-21)
    if start_date is None:
        raise ValueError("Please choose a start date.")

    # Step 2: role has no rotation set -> stop with a clear message          (T3-59)
    if rotation_length not in ROTATION_DAYS:
        raise ValueError("Set a rotation length (Weekly or Monthly) for this role first.")

    # Step 3: Weekly -> 7 days, Monthly -> 28 days                           (T3-22, T3-23, T3-25)
    number_of_days = ROTATION_DAYS[rotation_length]

    # Step 4: build the dates. timedelta handles month/year changes for us,
    #         and the start can be any weekday                               (T3-08, T3-18, T3-19, T3-56)
    return [start_date + timedelta(days=i) for i in range(number_of_days)]


# =============================================================== quick check before solving
def quick_feasibility_check(inp: RosterInput):
    """Catch obvious impossible cases fast, with a clear message.

    Returns None if the roster MIGHT be possible (the solver then decides),
    or a message saying which rule makes it impossible.

    Tests: T3-10, T3-20, T3-48
    """
    shifts_per_day = len(inp.shifts)                          # 3 (Pagi, Petang, Malam)
    people_needed = inp.coverage * shifts_per_day             # e.g. 2 x 3 = 6 people a day

    # Step 1: enough PEOPLE on every day?                                     (T3-10, T3-20)
    #         (each person works at most 1 shift a day, and people on leave can't work)
    for day in inp.days:
        on_leave = sum(1 for person in inp.staff if (person, day) in inp.leave)
        available = len(inp.staff) - on_leave
        if available < people_needed:
            return (f"Not enough staff for coverage on {day}: "
                    f"{people_needed} needed, only {available} available.")

    # Step 2: enough HOURS in every week?                                    (T3-48)
    #         needed per day = coverage x hours of each shift, e.g. 2x7 + 2x7 + 2x11 = 50 h
    hours_needed_per_day = sum(inp.coverage * hours for hours in inp.shifts.values())
    hours_available_per_week = len(inp.staff) * inp.weekly_hours_limit    # e.g. 7 x 42 = 294 h

    for start in range(0, len(inp.days), 7):                  # week 1 = days 1-7, week 2 = days 8-14 ...
        week = inp.days[start:start + 7]
        hours_needed = hours_needed_per_day * len(week)       # e.g. 50 x 7 = 350 h
        if hours_available_per_week < hours_needed:
            return (f"Weekly hours limit makes this roster impossible: "
                    f"{hours_needed} h needed in the week from {week[0]}, "
                    f"only {hours_available_per_week} h available "
                    f"({len(inp.staff)} staff x {inp.weekly_hours_limit} h).")
            # NEVER break the limit to force a roster (R21)

    return None                                               # no obvious problem found


# =============================================================== R05, R06, R21, R22: build it
def generate_roster(inp: RosterInput) -> RosterResult:
    """Build one roster with CP-SAT.

    Tests: T3-01 to T3-06, T3-12 to T3-16, T3-40 to T3-43, T3-49 to T3-55, T3-60 to T3-61, T3-63 to T3-65
    """
    # Step 1: quick_feasibility_check(inp); if it fails, return ok=False + message

    # Step 2: create the model and the yes/no variables
    #         x[(s, d, sh)] = 1 if staff s works shift sh on day d

    # Step 3: add every hard rule from constraints.py
    #         for rule in ALL_HARD_RULES: rule(model, x, inp)

    # Step 4: solver settings
    #         time limit = inp.time_limit_s (90 s)       (T3-49, T3-50, T3-55)
    #         random seed = inp.seed                      (T3-52: same seed -> same roster)

    # Step 5: solve and time it

    # Step 6: no solution / time ran out
    #         -> return ok=False, NO roster, message naming the blocking rule   (T3-55)

    # Step 7: solution found
    #         -> read every x = 1 into (staff, day, shift)
    #         -> return ok=True, assignments, solve_time_s                       (T3-49, T3-65)
    raise NotImplementedError