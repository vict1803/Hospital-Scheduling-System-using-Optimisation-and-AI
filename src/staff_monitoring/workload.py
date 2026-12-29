"""R04/R18: compute once, reuse for KPI cards and graph data."""
from datetime import date, timedelta
from .models import Staff, Assignment


def week_bounds(day: date) -> tuple[date, date]:
    start = day - timedelta(days=day.weekday())  # proposed Monday start
    return start, start + timedelta(days=7)


def month_bounds(day: date) -> tuple[date, date]:
    start = day.replace(day=1)
    end = date(day.year + (day.month == 12), day.month % 12 + 1, 1)
    return start, end


def assignments_in_period(assignments, start: date, end: date):
    if start >= end:
        raise ValueError('Invalid reporting period')
    # Attribute entire shift to start date, including overnight shifts.
    return [a for a in assignments if start <= a.shift.start.date() < end]


def staff_kpis(staff: Staff, assignments: list[Assignment],
               start: date, end: date) -> dict:
    rows = [a for a in assignments_in_period(assignments, start, end)
            if a.staff_id == staff.staff_id]
    regular = sum(a.shift.hours for a in rows if not a.shift.on_call)
    on_call = sum(a.shift.hours for a in rows if a.shift.on_call)
    total = regular + on_call  # provisional: count rostered on-call duration fully
    weekly = (end - start).days == 7 and start.weekday() == 0
    limit = staff.weekly_limit_hours if weekly else None
    return {'staff_id': staff.staff_id, 'name': staff.name,
            'regular_hours': regular, 'on_call_hours': on_call,
            'on_call_duties': sum(a.shift.on_call for a in rows),
            'scheduled_hours': total, 'weekly_limit': limit,
            'utilisation_pct': round(total / limit * 100, 2) if limit and limit > 0 else None,
            'over_limit': total > limit if limit is not None else None}


def workload_chart_data(staff, assignments, week_of: date):
    start, end = week_bounds(week_of)
    return [staff_kpis(s, assignments, start, end) for s in staff]
