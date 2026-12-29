"""R08: weekly/monthly report data; export format is a later UI decision."""
from datetime import date
from .workload import week_bounds, month_bounds, staff_kpis, assignments_in_period


def generate_report(staff, assignments, period: str, reference_date: date):
    if period == 'weekly':
        start, end = week_bounds(reference_date)
    elif period == 'monthly':
        start, end = month_bounds(reference_date)
    else:
        raise ValueError('Period must be weekly or monthly')
    rows = assignments_in_period(assignments, start, end)
    summaries = [staff_kpis(s, rows, start, end) for s in staff]
    return {'period': period, 'start': start.isoformat(),
            'end_exclusive': end.isoformat(), 'staff': summaries,
            'assignments': [{'staff_id': a.staff_id, 'shift_id': a.shift.shift_id,
                             'ward': a.shift.ward, 'start': a.shift.start.isoformat(),
                             'end': a.shift.end.isoformat(), 'on_call': a.shift.on_call}
                            for a in rows]}
