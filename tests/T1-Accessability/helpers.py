"""
Shared constants and utility functions for the Team 1 tests.

Unlike fixtures (conftest.py), these are plain functions that test cases import
and call explicitly. Everything that more than one test file needs lives here,
so no test file depends on another test file.
"""

from collections.abc import Mapping
from datetime import date, datetime, timedelta

# ==========================================================
# URL contract (decide here, once; record changes in the RTM)
# ==========================================================
LOGIN_URL = "/login/"
LOGOUT_URL = "/logout/"
ADMIN_DASHBOARD_URL = "/admin-dashboard/"
STAFF_SCHEDULE_URL = "/my-schedule/"
ADMIN_ACTION_URL = "/admin-dashboard/generate-roster/"

SESSION_KEY = "_auth_user_id"

# ==========================================================
# Response-row contracts
# ==========================================================
ADMIN_ROW_FIELDS = {"staff_id", "ward_id", "shift_date", "shift_name"}
STAFF_ROW_FIELDS = {"staff_id", "shift_date", "shift_name", "start_time", "end_time"}
CHART_ROW_FIELDS = {"ward_id", "period_start", "shift_count"}


# ==========================================================
# Value helpers
# ==========================================================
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


def _current_week_start():
    """Monday of the current week."""
    today = date.today()
    return today - timedelta(days=today.weekday())


def _normalized_rows(rows):
    """Normalise admin schedule records (staff, ward, date, shift) for comparison."""
    normalized = []
    for row in rows:
        normalized.append(
            (
                str(_value(row, "staff_id", "staff", "staff_pk")),
                str(_value(row, "ward_id", "ward", "department_id", "department")),
                _as_date(_value(row, "shift_date", "date")).isoformat(),
                str(_value(row, "shift_name", "shift", "shift_type")),
            )
        )
    return sorted(normalized)


def _normalized_staff_rows(rows):
    """Normalise individual-schedule records (no ward field is required)."""
    return sorted(
        (
            str(_value(row, "staff_id", "staff", "staff_pk")),
            _as_date(_value(row, "shift_date", "date")).isoformat(),
            str(_value(row, "shift_name", "shift", "shift_type")),
        )
        for row in rows
    )


# ==========================================================
# Row filters (independent re-implementation of the expected result)
# ==========================================================
def _rows_for_period(rows, period_start, period_type):
    """Rows inside a 'week' (7 days from period_start) or 'month' (calendar month)."""
    period_start = _as_date(period_start)
    if period_type == "week":
        period_end = period_start + timedelta(days=7)
        return [
            row for row in rows
            if period_start <= _as_date(_value(row, "shift_date", "date")) < period_end
        ]
    return [
        row for row in rows
        if (
            _as_date(_value(row, "shift_date", "date")).year,
            _as_date(_value(row, "shift_date", "date")).month,
        ) == (period_start.year, period_start.month)
    ]


def _staff_rows_for_week(rows, week_start):
    """Filter staff schedule rows belonging to a Monday-based week."""
    return _rows_for_period(rows, week_start, "week")


def _rows_for_ward(rows, ward_id):
    return [
        row for row in rows
        if str(_value(row, "ward_id", "ward", "department_id", "department"))
        == str(ward_id)
    ]


def _rows_for_staff(rows, staff_id):
    return [
        row for row in rows
        if str(_value(row, "staff_id", "staff", "staff_pk")) == str(staff_id)
    ]


# ==========================================================
# Response extraction / assertions
# ==========================================================
def _login_admin(login):
    """Log in as the test administrator and assert the login succeeded."""
    response = login("admin")
    assert response.status_code == 302, "Admin login must redirect (302)."
    return response


def get_form(response):
    """Return a rendered response's login form, with a clear assertion on failure."""
    assert response.context is not None, "Login response must render a template."
    form = response.context.get("form")
    assert form is not None, "Login template must expose the form as 'form'."
    return form


def _get_schedule_rows(response, required_fields=ADMIN_ROW_FIELDS):
    """Extract and validate 'schedule_rows' from a rendered Django response."""
    assert response.context is not None, "Response must expose its template context."
    assert "schedule_rows" in response.context, (
        "Response context must contain 'schedule_rows'."
    )
    rows = response.context["schedule_rows"]
    assert isinstance(rows, list), "schedule_rows must be a list."
    for row in rows:
        assert isinstance(row, Mapping), "Each schedule row must be a mapping."
        missing = set(required_fields) - set(row.keys())
        assert not missing, f"Schedule row is missing fields: {sorted(missing)}"
    return rows


def _get_chart_data(response, required_fields=CHART_ROW_FIELDS):
    """Extract and validate chart rows from a rendered Django response."""
    assert response.context is not None, "Response must expose its template context."
    assert "chart_data" in response.context, (
        "Response context must contain 'chart_data'."
    )
    chart_data = response.context["chart_data"]
    assert isinstance(chart_data, list), "chart_data must be a list."
    for row in chart_data:
        assert isinstance(row, Mapping), "Each chart row must be a mapping."
        missing = set(required_fields) - set(row.keys())
        assert not missing, f"Chart row is missing fields: {sorted(missing)}"
    return chart_data


def _assert_forbidden(response):
    """Assert that an authenticated user is denied access."""
    assert response.status_code in (403, 404)


def _assert_login_required(response):
    """Assert that authentication is required."""
    assert response.status_code in (302, 401)


# ==========================================================
# Direct data-layer helper
# ==========================================================
def _create_test_schedule(model=None, **defaults):
    """
    Create one schedule record using the application's Django model.

    The model may be passed explicitly or inferred by model name. Common field
    names are adapted when the application model becomes available. Plain ids
    (e.g. ward_id=101) are written to the '<name>_id' column; model instances
    are written to the relation field.
    """
    from django.apps import apps
    from django.db.models import Model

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
        if value is None:
            continue
        candidates = [name for name in possible_names if name in field_names]
        if not isinstance(value, Model):
            id_names = [name for name in candidates if name.endswith("_id")]
            candidates = id_names or candidates
        if candidates:
            create_kwargs[candidates[0]] = value

    for name, value in defaults.items():
        if name in field_names and name not in create_kwargs:
            create_kwargs[name] = value

    return schedule_model.objects.create(**create_kwargs)