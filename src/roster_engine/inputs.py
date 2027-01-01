"""
inputs.py: WHAT the generator needs and WHAT it gives back.

Skeleton only. Requirements: R05, R06, R07, R21, R22 (T3).
"""
from dataclasses import dataclass, field
from datetime import date

# Shift lengths (report Table 4.2). TODO (R23): read from the shared config file.
SHIFT_HOURS = {"Pagi": 7, "Petang": 7, "Malam": 11}     # Malam = 9pm to 8am


@dataclass
class RosterInput:
    """Everything needed to build one roster."""
    days: list[date]                      # 7 days (R05, Weekly) or 28 days (R06, Monthly)
    staff: list[str]                      # staff of ONE role, e.g. 20 nurses
    leave: set[tuple[str, date]]          # (staff, day) pairs on approved leave (T3-04, T3-09, T3-16)
    coverage: int = 2                     # staff needed on every shift (T3-01)
    weekly_hours_limit: int = 42          # R21 (T3-40 to T3-43, T3-60)
    seed: int = 42                        # same seed -> same roster (T3-52)
    time_limit_s: int = 90                # R22 (T3-49 to T3-55)
    shifts: dict = field(default_factory=lambda: dict(SHIFT_HOURS))


@dataclass
class RosterResult:
    """What the generator gives back."""
    ok: bool                              # True = a valid roster was found
    assignments: list[tuple[str, date, str]]   # (staff, day, shift)
    solve_time_s: float                   # shown on screen (T3-49, T3-65)
    message: str = ""                     # if not ok: which rule blocks it (T3-10, T3-48, T3-55)
