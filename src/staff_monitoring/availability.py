"""R09/R10: availability logic; also reusable by the optimiser."""
from datetime import datetime
from .models import Staff, Shift, Assignment, Unavailability, validate_period


def overlaps(a_start, a_end, b_start, b_end):
    # Half-open intervals: back-to-back periods do not overlap.
    return a_start < b_end and b_start < a_end


def record_unavailability(staff, records, record):
    if record.staff_id not in {s.staff_id for s in staff}:
        raise ValueError('Unknown staff ID')
    records.append(record)  # TODO: persist via shared database repository
    return record


def is_available(staff_id: str, start: datetime, end: datetime,
                 records: list[Unavailability]) -> bool:
    validate_period(start, end)
    return not any(r.staff_id == staff_id and overlaps(start, end, r.start, r.end)
                   for r in records)


def blocked_staff_for_shift(shift: Shift, records: list[Unavailability]) -> set[str]:
    """R09 optimiser input: enforce assignment variable == 0 for these IDs."""
    return {r.staff_id for r in records
            if overlaps(shift.start, shift.end, r.start, r.end)}


def conflicting_assignments(assignments, records):
    """Flag already-assigned staff when new leave is entered; don't edit roster."""
    return [a for a in assignments if not is_available(
        a.staff_id, a.shift.start, a.shift.end, records)]


def cross_ward_candidates(staff: list[Staff], assignments: list[Assignment],
                          records: list[Unavailability], target_shift: Shift,
                          role: str) -> list[Staff]:
    """R10: preliminary candidates only; not an approval to reassign."""
    result = []
    for s in staff:
        if s.home_ward == target_shift.ward or s.role != role:
            continue
        if target_shift.ward not in s.eligible_wards:
            continue
        if not is_available(s.staff_id, target_shift.start, target_shift.end, records):
            continue
        if any(a.staff_id == s.staff_id and overlaps(
                a.shift.start, a.shift.end, target_shift.start, target_shift.end)
               for a in assignments):
            continue
        # TODO: engine validates rest, workload, credentials and source-ward coverage.
        result.append(s)
    return result
