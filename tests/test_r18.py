"""Black-box tests for R18. Inputs and expected results are independent of implementation.
Application-specific setup and observation must be supplied by the configured adapter.
"""
from common import assert_observation


def test_t2_53_r18(app_runner):
    """Open workload graph for a nurse with three configured 7-hour morning shifts in a selected week."""
    case = {'test_id': 'TC53',
     'req_id': 'R18',
     'test_type': 'Functional',
     'scenario': 'Open workload graph for a nurse with three configured 7-hour morning shifts in a '
                 'selected week.',
     'expected_outcome': 'Graph represents 21 rostered hours for the correct nurse and period.',
     'given': {'staff_id': 'S001',
               'period': '2026-12-07/2026-12-13',
               'assignments': [{'date': '2026-12-07', 'hours': 7},
                               {'date': '2026-12-09', 'hours': 7},
                               {'date': '2026-12-11', 'hours': 7}]},
     'expected_observation': {'chart_visible': True,
                              'graphed_hours': 21,
                              'chart_points': [{'date': '2026-12-07', 'hours': 7},
                                               {'date': '2026-12-09', 'hours': 7},
                                               {'date': '2026-12-11', 'hours': 7}]}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_54_r18(app_runner):
    """Display utilisation for 21 scheduled hours against a configured 42-hour weekly capacity."""
    case = {'test_id': 'TC54',
     'req_id': 'R18',
     'test_type': 'Validation',
     'scenario': 'Display utilisation for 21 scheduled hours against a configured 42-hour weekly '
                 'capacity.',
     'expected_outcome': 'Graph shows 50% utilisation if percentage utilisation is implemented; source '
                         'hours remain 21.',
     'given': {'staff_id': 'S001', 'scheduled_hours': 21, 'capacity_hours': 42},
     'expected_observation': {'chart_visible': True, 'graphed_hours': 21, 'utilisation_pct': 50.0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_55_r18(app_runner):
    """Open workload graph for a staff member with no shifts in the selected period."""
    case = {'test_id': 'TC55',
     'req_id': 'R18',
     'test_type': 'Edge',
     'scenario': 'Open workload graph for a staff member with no shifts in the selected period.',
     'expected_outcome': 'Graph indicates 0 scheduled hours or a clear no-data display without errors.',
     'given': {'staff_id': 'S001', 'shift_hours': []},
     'expected_observation': {'chart_visible': True, 'graphed_hours': 0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_56_r18(app_runner):
    """Display a 42-hour weekly workload against a configured nurse capacity of 42 hours."""
    case = {'test_id': 'TC56',
     'req_id': 'R18',
     'test_type': 'Validation',
     'scenario': 'Display a 42-hour weekly workload against a configured nurse capacity of 42 hours.',
     'expected_outcome': 'Graph reflects the full capacity (100% if a percentage scale is used).',
     'given': {'staff_id': 'S001', 'scheduled_hours': 42, 'capacity_hours': 42},
     'expected_observation': {'chart_visible': True, 'graphed_hours': 42, 'utilisation_pct': 100.0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_57_r18(app_runner):
    """Inspect a previously imported/recorded workload of 49 hours with a configured 42-hour capacity."""
    case = {'test_id': 'TC57',
     'req_id': 'R18',
     'test_type': 'Negative',
     'scenario': 'Inspect a previously imported/recorded workload of 49 hours with a configured '
                 '42-hour capacity.',
     'expected_outcome': 'Graph faithfully represents the out-of-limit workload rather than truncating '
                         'it at 42; rule breach is not concealed.',
     'given': {'staff_id': 'S001', 'imported_scheduled_hours': 49, 'capacity_hours': 42},
     'expected_observation': {'chart_visible': True,
                              'graphed_hours': 49,
                              'utilisation_pct': 116.6667,
                              'over_limit': True},
     'note': 'Exceptional imported invalid data fixture; should not be publishable. Float comparison '
             'uses tolerance 0.01.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_58_r18(app_runner):
    """Change workload graph filter from one staff member to another with different rostered hours."""
    case = {'test_id': 'TC58',
     'req_id': 'R18',
     'test_type': 'Functional',
     'scenario': 'Change workload graph filter from one staff member to another with different '
                 'rostered hours.',
     'expected_outcome': 'Chart changes to the selected staff member’s data.',
     'given': {'staff_hours': {'S001': 7, 'S002': 21}, 'filter_staff_ids': ['S001', 'S002']},
     'expected_observation': {'hours_by_selection': {'S001': 7, 'S002': 21}}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_59_r18(app_runner):
    """Change workload graph period from one week to another with different assigned shifts."""
    case = {'test_id': 'TC59',
     'req_id': 'R18',
     'test_type': 'Functional',
     'scenario': 'Change workload graph period from one week to another with different assigned '
                 'shifts.',
     'expected_outcome': 'Chart shows the selected period only and uses the correct totals.',
     'given': {'staff_id': 'S001', 'week_hours': {'2026-12-07': 7, '2026-12-14': 21}},
     'expected_observation': {'hours_by_period': {'2026-12-07': 7, '2026-12-14': 21}}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_60_r18(app_runner):
    """Remove one 7-hour shift from a 28-hour draft roster and refresh the workload graph."""
    case = {'test_id': 'TC60',
     'req_id': 'R18',
     'test_type': 'Validation',
     'scenario': 'Remove one 7-hour shift from a 28-hour draft roster and refresh the workload graph.',
     'expected_outcome': 'Graph updates from 28 to 21 scheduled hours to match the changed roster.',
     'given': {'staff_id': 'S001', 'original_hours': 28, 'removed_shift_hours': 7},
     'expected_observation': {'chart_visible': True, 'hours_before': 28, 'hours_after': 21}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_61_r18(app_runner):
    """Select a 7-day graph period that straddles two months."""
    case = {'test_id': 'TC61',
     'req_id': 'R18',
     'test_type': 'Edge',
     'scenario': 'Select a 7-day graph period that straddles two months.',
     'expected_outcome': 'The workload graph counts only the selected seven-day window, including its '
                         'start and end days.',
     'given': {'staff_id': 'S001',
               'period_start': '2026-11-28',
               'period_end': '2026-12-04',
               'assignments': [{'date': '2026-11-27', 'hours': 7},
                               {'date': '2026-11-28', 'hours': 7},
                               {'date': '2026-12-04', 'hours': 7},
                               {'date': '2026-12-05', 'hours': 7}]},
     'expected_observation': {'period_days': 7, 'graphed_hours': 14}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_62_r18(app_runner):
    """Apply an invalid reporting date range to the graph, if custom start and end dates are supported."""
    case = {'test_id': 'TC62',
     'req_id': 'R18',
     'test_type': 'Negative',
     'scenario': 'Apply an invalid reporting date range to the graph, if custom start and end dates '
                 'are supported.',
     'expected_outcome': 'The invalid range is rejected or a clear validation message appears; no '
                         'misleading graph is displayed.',
     'given': {'period_start': '2026-12-13', 'period_end': '2026-12-07'},
     'expected_observation': {'accepted': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_63_r18(app_runner):
    """View graph data where scheduled hours are exactly 0 with a configured positive capacity."""
    case = {'test_id': 'TC63',
     'req_id': 'R18',
     'test_type': 'Edge',
     'scenario': 'View graph data where scheduled hours are exactly 0 with a configured positive '
                 'capacity.',
     'expected_outcome': 'Graph shows zero workload and 0% utilisation without dividing by zero or '
                         'dropping the staff member.',
     'given': {'scheduled_hours': 0, 'capacity_hours': 42},
     'expected_observation': {'chart_visible': True, 'graphed_hours': 0, 'utilisation_pct': 0.0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_64_r18(app_runner):
    """Request a staff workload graph for a nonexistent or inaccessible staff record."""
    case = {'test_id': 'TC64',
     'req_id': 'R18',
     'test_type': 'Negative',
     'scenario': 'Request a staff workload graph for a nonexistent or inaccessible staff record.',
     'expected_outcome': "The system shows a suitable error/empty state, not another person's chart.",
     'given': {'staff_id': 'UNKNOWN'},
     'expected_observation': {'found': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_65_r18(app_runner):
    """Workload chart filters to a second staff member and refreshes plotted hours."""
    case = {'test_id': 'TC65',
     'req_id': 'R18',
     'test_type': 'Functional',
     'scenario': 'Workload chart filters to a second staff member and refreshes plotted hours.',
     'expected_outcome': 'Chart appears with S002 selected and 21 hours, not S001’s 7 hours.',
     'given': {'staff_ids': ['S001', 'S002'],
               'weekly_hours': {'S001': 7, 'S002': 21},
               'period': '2026-12-07/2026-12-13',
               'select_staff': 'S002'},
     'expected_observation': {'chart_visible': True, 'selected_staff_id': 'S002', 'graphed_hours': 21},
     'verification_method': 'Demo + Test'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_66_r18(app_runner):
    """Workload chart for an employee without assignments shows zero-valued data or clear empty-state."""
    case = {   'test_id': 'TC66',
        'req_id': 'R18',
        'test_type': 'Edge',
        'scenario': 'Workload chart for an employee without assignments shows zero-valued data or '
                    'clear empty-state.',
        'expected_outcome': 'Chart stays usable and displays 0 hours and 0% utilisation, with no '
                            'stale series.',
        'given': {   'staff_id': 'S011',
                     'period': '2026-12-07/2026-12-13',
                     'assignments': [],
                     'capacity_hours': 42},
        'expected_observation': {'chart_visible': True, 'graphed_hours': 0, 'utilisation_pct': 0},
        'verification_method': 'Demo + Test',
        'note': 'Uses consistent utilisation_pct naming with TC54/TC56/TC63; zero case must not show '
                'stale previous-staff data.'}
    observed = app_runner(case)
    assert_observation(case, observed)



# -------- Optional browser/demo verification for R18 --------
from common import workload_points, require_visible

def test_r18_ui_workload_chart_has_correct_points(ui_page):
    # TC53: a real, visible graph must expose correctly plotted data.
    actual = workload_points(ui_page, "S001", "2026-12-07", "2026-12-13")
    assert actual == [
        {"date": "2026-12-07", "hours": 7},
        {"date": "2026-12-09", "hours": 7},
        {"date": "2026-12-11", "hours": 7},
    ]
    assert require_visible(ui_page, "workload_hours").inner_text().strip() == "21"


# Additional demonstrations of staff selection and zero-workload empty states.
# The application must be seeded with S001=7h, S002=21h, S011=0h in the selected week.
def test_r18_ui_staff_filter_updates_chart(ui_page):
    from common import workload_points
    start, end = "2026-12-07", "2026-12-13"
    first = workload_points(ui_page, "S001", start, end)
    second = workload_points(ui_page, "S002", start, end)
    assert sum(point["hours"] for point in first) == 7
    assert sum(point["hours"] for point in second) == 21
    assert first != second


def test_r18_ui_zero_workload(ui_page):
    from common import workload_points, require_visible
    points = workload_points(ui_page, "S011", "2026-12-07", "2026-12-13")
    assert sum(point["hours"] for point in points) == 0
    assert require_visible(ui_page, "workload_hours").inner_text().strip() == "0"
