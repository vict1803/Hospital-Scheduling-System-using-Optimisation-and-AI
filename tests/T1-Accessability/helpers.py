"""
Reusable utility functions for Team 1 accessibility tests.

Unlike fixtures, these functions are called explicitly by test cases.
"""

from collections.abc import Mapping
from datetime import date, datetime, timedelta


def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _value(row, *names):
    """Read a field from a mapping or Django model instance."""
    for name in names:
        if isinstance(row, Mapping) and name in row:
            value = row[name]
        elif hasattr(row, name):
            value = getattr(row, name)
        else:
            continue
        return getattr(value, "pk", value)

    raise KeyError(names[0])


def _normalized_rows(rows):
    """Normalise schedule records for deterministic comparisons."""
    normalized = []
    for row in rows:
        staff_id = _value(row, "staff_id", "staff", "staff_pk")
        ward_id = _value(row, "ward_id", "ward", "department_id", "department")
        shift_date = _value(row, "shift_date", "date")
        shift_name = _value(row, "shift_name", "shift", "shift_type")
        normalized.append(
            (
                str(staff_id),
                str(ward_id),
                _as_date(shift_date).isoformat(),
                str(shift_name),
            )
        )
    return sorted(normalized)



def _get_schedule_rows(response):
    """Extract schedule records from a Django response."""
    assert response.context is not None

    rows = response.context["schedule_rows"]

    assert rows is not None
    assert not isinstance(rows, (str, bytes, Mapping))

    rows = list(rows)

    for row in rows:
        assert isinstance(row, Mapping)

    return rows


def _get_chart_data(response):
    """Extract and validate chart rows from a Django response."""
    assert response.context is not None, "Response must expose template context."
    assert "chart_data" in response.context, (
        "Response context must contain 'chart_data'."
    )

    chart_data = response.context["chart_data"]
    assert isinstance(chart_data, list), "chart_data must be a list."
    for row in chart_data:
        assert isinstance(row, Mapping), "Each chart row must be a mapping."
    return chart_data


def _assert_forbidden(response):
    """Assert that an authenticated user is denied access."""
    assert response.status_code in (403, 404)


def _assert_login_required(response):
    """Assert that authentication is required."""
    assert response.status_code in (302, 401)


def _staff_rows_for_week(rows, week_start):
    """Filter staff schedule rows belonging to a Monday-based week."""
    week_start = _as_date(week_start)
    week_end = week_start + timedelta(days=7)
    return [
        row
        for row in rows
        if week_start <= _as_date(_value(row, "shift_date", "date")) < week_end
    ]


def _create_test_schedule(model=None, **defaults):
    """
    Create a schedule record using the application's Django model.

    The model may be passed explicitly or inferred by model name. Common field
    names are adapted when the application model becomes available.
    """
    from django.apps import apps

    schedule_model = model
    if schedule_model is None:
        for app_config in apps.get_app_configs():
            for model_name in (
                "Schedule",
                "StaffSchedule",
                "Roster",
                "RosterEntry",
                "ShiftAssignment",
                "ScheduleEntry",
            ):
                try:
                    schedule_model = app_config.get_model(model_name)
                    break
                except LookupError:
                    continue
            if schedule_model is not None:
                break

    if schedule_model is None:
        raise LookupError(
            "No schedule model found. Pass the schedule model explicitly to "
            "_create_test_schedule(model=...)."
        )

    field_names = {
        name
        for field in schedule_model._meta.get_fields()
        if hasattr(field, "name")
        for name in (field.name, getattr(field, "attname", None))
        if name
    }
    create_kwargs = {}

    aliases = {
        "staff": ("staff", "staff_id", "staff_member", "staff_member_id"),
        "ward": ("ward", "ward_id", "department", "department_id"),
        "shift_date": ("shift_date", "date", "schedule_date"),
        "shift_name": ("shift_name", "shift", "shift_type", "name"),
        "start_time": ("start_time", "shift_start", "start"),
        "end_time": ("end_time", "shift_end", "end"),
    }

    for target, possible_names in aliases.items():
        if target in defaults:
            value = defaults[target]
        else:
            value = next(
                (defaults[name] for name in possible_names if name in defaults),
                None,
            )
        if value is not None:
            for name in possible_names:
                if name in field_names:
                    create_kwargs[name] = value
                    break

    for name, value in defaults.items():
        if name in field_names:
            create_kwargs[name] = value

    return schedule_model.objects.create(**create_kwargs)

