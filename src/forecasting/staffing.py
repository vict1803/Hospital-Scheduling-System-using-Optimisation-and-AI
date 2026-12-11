"""R15: demand -> recommended doctors. Exact integer maths, no floats."""
from fractions import Fraction
from math import ceil

# ---- Rules (report) ----
ED_SPLIT = {"red": (Fraction(1, 10), 5), "yellow": (Fraction(4, 10), 10), "green": (Fraction(5, 10), 25)}  # (share, patients per doctor)
ICU_PATIENTS_PER_DOCTOR = 4
# ---- TBC: agree with the team ----
MIN_DOCTORS_AT_ZERO_DEMAND = 1

def ed_doctors(arrivals_per_hour) -> int:
    a = Fraction(arrivals_per_hour)
    if a < 0:
        raise ValueError("arrivals cannot be negative")
    if a == 0:
        return MIN_DOCTORS_AT_ZERO_DEMAND
    return sum(ceil(a * share / per_doc) for share, per_doc in ED_SPLIT.values())

def icu_doctors(census) -> int:
    c = Fraction(census)
    if c < 0:
        raise ValueError("census cannot be negative")
    if c == 0:
        return MIN_DOCTORS_AT_ZERO_DEMAND
    return ceil(c / ICU_PATIENTS_PER_DOCTOR)

def recommend(forecast, unit: str):
    """Apply ed_doctors/icu_doctors to each forecast point; return a Series."""
    raise NotImplementedError
