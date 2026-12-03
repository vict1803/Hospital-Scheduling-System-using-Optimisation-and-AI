"""Shared black-box assertions. No application calculations belong here."""

import math


def _compare(expected, observed, label, tolerance=0.01):
    """Compare nested result fields, lists and numeric values with diagnostic paths.

    Additional observed dictionary fields are allowed. This is intentional: one
    test checks only the specified contract, not every response field.
    """
    if isinstance(expected, dict):
        assert isinstance(observed, dict), f'{label}: expected dictionary, got {type(observed).__name__}'
        for key, value in expected.items():
            assert key in observed, f'{label}: missing {key!r}; observed keys={list(observed)}'
            _compare(value, observed[key], f'{label}.{key}', tolerance)
    elif isinstance(expected, list):
        assert isinstance(observed, list), f'{label}: expected list, got {type(observed).__name__}'
        assert len(observed) == len(expected), f'{label}: expected {len(expected)} entries, got {len(observed)}'
        for i, (e, a) in enumerate(zip(expected, observed)):
            _compare(e, a, f'{label}[{i}]', tolerance)
    elif isinstance(expected, bool):
        assert observed is expected, f'{label}: expected {expected}, got {observed!r}'
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
        assert isinstance(observed, (int, float)) and not isinstance(observed, bool), f'{label}: expected number, got {observed!r}'
        assert math.isclose(observed, expected, rel_tol=0, abs_tol=tolerance), f'{label}: expected {expected}, got {observed}'
    else:
        assert observed == expected, f'{label}: expected {expected!r}, got {observed!r}'


def assert_observation(case, observed):
    """Check observations returned by the *real* system against the case specification."""
    assert isinstance(observed, dict), f"{case['test_id']}: observation must be a dictionary"
    _compare(case['expected_observation'], observed, case['test_id'])


# -------- Playwright UI helpers (optional demo verification) --------
"""Browser UI helpers; URLs, selectors and test data are placeholders."""
import json
import os

APP_URL = os.getenv("APP_URL", "").rstrip("/")
PATHS = {
    "reports": os.getenv("REPORT_PATH", "/reports/scheduling/"),
    "availability": os.getenv("AVAILABILITY_PATH", "/staff/cross-ward/"),
    "workload": os.getenv("WORKLOAD_PATH", "/analytics/workload/"),
    "resources": os.getenv("RESOURCE_PATH", "/analytics/resources/"),
}

# data-testid values must be replaced with those used by the actual frontend.
S = {
    "report_kind": "report-period-type", "report_start": "report-start",
    "report_end": "report-end", "report_generate": "generate-report",
    "report_view": "scheduling-report", "report_row": "report-assignment-row",
    "target_ward": "target-ward-filter", "availability_shift": "shift-filter",
    "availability_apply": "availability-apply", "availability_view": "cross-ward-availability",
    "availability_empty": "no-eligible-staff",
    "workload_staff": "staff-filter", "workload_start": "period-start",
    "workload_end": "period-end", "workload_apply": "apply-filters",
    "workload_chart": "workload-chart", "workload_hours": "workload-hours",
    "resource_ward": "ward-filter", "resource_shift": "shift-filter",
    "resource_apply": "apply-filters", "resource_chart": "ward-resource-chart",
}


def open_screen(page, name):
    assert APP_URL, "Set APP_URL to the running test application"
    page.goto(APP_URL + PATHS[name])


def select(page, name, value):
    page.get_by_test_id(S[name]).select_option(value)


def fill(page, name, value):
    page.get_by_test_id(S[name]).fill(value)


def click(page, name):
    page.get_by_test_id(S[name]).click()


def require_visible(page, name):
    element = page.get_by_test_id(S[name])
    element.wait_for(state="visible")
    assert element.is_visible()
    return element


def chart_data(page, chart_name, attribute):
    chart = require_visible(page, chart_name)
    raw = chart.get_attribute(attribute)
    assert raw is not None, f"{chart_name} missing {attribute}; agree on chart data hooks with developers"
    return json.loads(raw)


def generate_report(page, kind, start, end):
    open_screen(page, "reports")
    select(page, "report_kind", kind)
    fill(page, "report_start", start)
    fill(page, "report_end", end)
    click(page, "report_generate")
    return require_visible(page, "report_view")


def available_staff_ids(page, target_ward, shift):
    open_screen(page, "availability")
    select(page, "target_ward", target_ward)
    select(page, "availability_shift", shift)
    click(page, "availability_apply")
    return chart_data(page, "availability_view", "data-eligible-staff-ids")


def workload_points(page, staff_id, start, end):
    open_screen(page, "workload")
    select(page, "workload_staff", staff_id)
    fill(page, "workload_start", start)
    fill(page, "workload_end", end)
    click(page, "workload_apply")
    return chart_data(page, "workload_chart", "data-points")


def resource_summary(page, ward, shift):
    open_screen(page, "resources")
    select(page, "resource_ward", ward)
    select(page, "resource_shift", shift)
    click(page, "resource_apply")
    return chart_data(page, "resource_chart", "data-resource-summary")
