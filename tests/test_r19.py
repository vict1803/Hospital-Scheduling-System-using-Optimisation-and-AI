"""Black-box tests for R19. Inputs and expected results are independent of implementation.
Application-specific setup and observation must be supplied by the configured adapter.
"""
from common import assert_observation


def test_t2_67_r19(app_runner):
    """Open ward resource visualisation for a shift with six scheduled nurses and two scheduled doctors."""
    case = {'test_id': 'TC67',
     'req_id': 'R19',
     'test_type': 'Functional',
     'scenario': 'Open ward resource visualisation for a shift with six scheduled nurses and two '
                 'scheduled doctors.',
     'expected_outcome': 'Ward view shows six nurses and two doctors for the selected ward and shift.',
     'given': {'ward': 'ED', 'shift': '2026-12-11/Pagi', 'nurses': 6, 'doctors': 2},
     'expected_observation': {'chart_visible': True,
                              'role_counts': {'nurse': 6, 'doctor': 2},
                              'assigned_count': 8}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_68_r19(app_runner):
    """Compare a ward view against a known roster with eight assigned staff and a required minimum of ten."""
    case = {'test_id': 'TC68',
     'req_id': 'R19',
     'test_type': 'Validation',
     'scenario': 'Compare a ward view against a known roster with eight assigned staff and a required '
                 'minimum of ten.',
     'expected_outcome': 'Ward staffing display shows eight assigned against ten required and an '
                         'identifiable shortage of two if shortage indicators are implemented.',
     'given': {'ward': 'ED', 'assigned': 8, 'required': 10},
     'expected_observation': {'chart_visible': True,
                              'assigned_count': 8,
                              'required_count': 10,
                              'shortage': 2}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_69_r19(app_runner):
    """Open a ward view with ten assigned qualified staff against a requirement of ten for the selected shift."""
    case = {'test_id': 'TC69',
     'req_id': 'R19',
     'test_type': 'Validation',
     'scenario': 'Open a ward view with ten assigned qualified staff against a requirement of ten for '
                 'the selected shift.',
     'expected_outcome': 'Displayed counts reflect ten assigned and ten required; no staffing '
                         'shortfall is shown.',
     'given': {'ward': 'ED', 'assigned': 10, 'required': 10},
     'expected_observation': {'chart_visible': True,
                              'assigned_count': 10,
                              'required_count': 10,
                              'shortage': 0,
                              'surplus': 0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_70_r19(app_runner):
    """Open a ward view with twelve assigned staff against a requirement of ten for the selected shift."""
    case = {'test_id': 'TC70',
     'req_id': 'R19',
     'test_type': 'Validation',
     'scenario': 'Open a ward view with twelve assigned staff against a requirement of ten for the '
                 'selected shift.',
     'expected_outcome': 'Displayed counts accurately show twelve assigned and ten required; surplus '
                         'is two if displayed.',
     'given': {'ward': 'ED', 'assigned': 12, 'required': 10},
     'expected_observation': {'chart_visible': True,
                              'assigned_count': 12,
                              'required_count': 10,
                              'shortage': 0,
                              'surplus': 2}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_71_r19(app_runner):
    """Switch the visualisation filter from ED to ICU for a period with different staffing values."""
    case = {'test_id': 'TC71',
     'req_id': 'R19',
     'test_type': 'Functional',
     'scenario': 'Switch the visualisation filter from ED to ICU for a period with different staffing '
                 'values.',
     'expected_outcome': 'Ward visualisation updates to ICU data instead of retaining ED counts.',
     'given': {'ward_assignments': {'ED': 8, 'ICU': 6}, 'select_wards': ['ED', 'ICU']},
     'expected_observation': {'assigned_by_ward': {'ED': 8, 'ICU': 6}}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_72_r19(app_runner):
    """Open a ward resource view for a shift with no assigned staff."""
    case = {'test_id': 'TC72',
     'req_id': 'R19',
     'test_type': 'Edge',
     'scenario': 'Open a ward resource view for a shift with no assigned staff.',
     'expected_outcome': 'View shows zero assigned or a clear empty state without crashing.',
     'given': {'ward': 'ED', 'assigned': 0, 'required': 3},
     'expected_observation': {'chart_visible': True,
                              'assigned_count': 0,
                              'required_count': 3,
                              'shortage': 3}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_73_r19(app_runner):
    """Change two staff assignments from Ward A to Ward B in a draft roster for a specific shift and refresh both ward views."""
    case = {'test_id': 'TC73',
     'req_id': 'R19',
     'test_type': 'Validation',
     'scenario': 'Change two staff assignments from Ward A to Ward B in a draft roster for a specific '
                 'shift and refresh both ward views.',
     'expected_outcome': 'For that shift, Ward A count decreases by two and Ward B increases by two, '
                         'matching the edited roster.',
     'given': {'source_ward': 'Ward A',
               'target_ward': 'Ward B',
               'initial_counts': {'Ward A': 6, 'Ward B': 4},
               'staff_count_to_transfer': 2,
               'draft': True},
     'expected_observation': {'counts_before': {'Ward A': 6, 'Ward B': 4},
                              'counts_after': {'Ward A': 4, 'Ward B': 6}}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_74_r19(app_runner):
    """Compare ward visualisations with a known test roster containing assigned and unavailable staff."""
    case = {'test_id': 'TC74',
     'req_id': 'R19',
     'test_type': 'Validation',
     'scenario': 'Compare ward visualisations with a known test roster containing assigned and '
                 'unavailable staff.',
     'expected_outcome': 'Assigned staff totals match the selected roster and unavailable staff are '
                         'not counted as assigned to the shift.',
     'given': {'ward': 'ED',
               'staff_records': [{'staff_id': 'S001', 'assigned': True, 'unavailable': False},
                                 {'staff_id': 'S002', 'assigned': True, 'unavailable': False},
                                 {'staff_id': 'S003', 'assigned': False, 'unavailable': True}]},
     'expected_observation': {'assigned_count': 2,
                              'unavailable_count': 1,
                              'assigned_staff_ids': ['S001', 'S002']}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_75_r19(app_runner):
    """View a ward with exactly one required qualified staff member and exactly one assigned."""
    case = {'test_id': 'TC75',
     'req_id': 'R19',
     'test_type': 'Edge',
     'scenario': 'View a ward with exactly one required qualified staff member and exactly one '
                 'assigned.',
     'expected_outcome': 'The resource view reports coverage as sufficient, not a shortage or surplus.',
     'given': {'ward': 'ICU', 'assigned': 1, 'required': 1},
     'expected_observation': {'chart_visible': True,
                              'assigned_count': 1,
                              'required_count': 1,
                              'shortage': 0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_76_r19(app_runner):
    """Request a resource visualisation for a nonexistent ward."""
    case = {'test_id': 'TC76',
     'req_id': 'R19',
     'test_type': 'Negative',
     'scenario': 'Request a resource visualisation for a nonexistent ward.',
     'expected_outcome': 'An invalid ward is rejected or clearly reported as unavailable; unrelated '
                         'ward data is not displayed.',
     'given': {'ward': 'NONEXISTENT_WARD'},
     'expected_observation': {'found': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_77_r19(app_runner):
    """View the same ward immediately before and after a shift boundary when staffing levels change."""
    case = {'test_id': 'TC77',
     'req_id': 'R19',
     'test_type': 'Edge',
     'scenario': 'View the same ward immediately before and after a shift boundary when staffing '
                 'levels change.',
     'expected_outcome': 'The ward view shows the correct staffing count and requirement for each '
                         'selected shift, without mixing them.',
     'given': {'ward': 'ED',
               'before_shift': '2026-12-11/Pagi',
               'after_shift': '2026-12-11/Petang',
               'counts': {'2026-12-11/Pagi': 8, '2026-12-11/Petang': 5}},
     'expected_observation': {'assigned_by_shift': {'2026-12-11/Pagi': 8, '2026-12-11/Petang': 5}}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_78_r19(app_runner):
    """Try filtering a resource view to a date range where no roster exists."""
    case = {'test_id': 'TC78',
     'req_id': 'R19',
     'test_type': 'Negative',
     'scenario': 'Try filtering a resource view to a date range where no roster exists.',
     'expected_outcome': 'The view indicates missing/no roster data rather than inventing staffing, '
                         'shortages or availability.',
     'given': {'ward': 'ED', 'roster_exists': False, 'start': '2027-06-01', 'end': '2027-06-07'},
     'expected_observation': {'roster_found': False, 'chart_data_points': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_79_r19(app_runner):
    """Ward dashboard visualises ED staffing requirement versus rostered staff for a specific shift."""
    case = {'test_id': 'TC79',
     'req_id': 'R19',
     'test_type': 'Functional',
     'scenario': 'Ward dashboard visualises ED staffing requirement versus rostered staff for a '
                 'specific shift.',
     'expected_outcome': 'Resource view is visible and correctly presents 8 assigned, 10 required, '
                         'shortage 2.',
     'given': {'ward': 'ED',
               'shift': '2026-12-11/Pagi',
               'required': 10,
               'assigned_staff_ids': ['S001', 'S002', 'S003', 'S004', 'S005', 'S006', 'S007', 'S008']},
     'expected_observation': {'resource_view_visible': True,
                              'assigned_count': 8,
                              'required_count': 10,
                              'shortage': 2},
     'verification_method': 'Demo + Test'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_80_r19(app_runner):
    """Change ward and shift filters; resource view should refresh rather than retain prior ward totals."""
    case = {'test_id': 'TC80',
     'req_id': 'R19',
     'test_type': 'Edge',
     'scenario': 'Change ward and shift filters; resource view should refresh rather than retain prior '
                 'ward totals.',
     'expected_outcome': 'Graph updates to 8, then 5, then 6 for the respective filter selections.',
     'given': {'ward_shift_counts': {'ED/Pagi': 8, 'ED/Petang': 5, 'ICU/Pagi': 6},
               'selections': ['ED/Pagi', 'ED/Petang', 'ICU/Pagi']},
     'expected_observation': {'resource_view_visible': True,
                              'assigned_by_selection': {'ED/Pagi': 8, 'ED/Petang': 5, 'ICU/Pagi': 6}},
     'verification_method': 'Demo + Test'}
    observed = app_runner(case)
    assert_observation(case, observed)



# -------- Optional browser/demo verification for R19 --------
import pytest
from common import resource_summary

@pytest.mark.parametrize("ward,expected", [
    ("ED", {"assigned": 8, "required": 10, "shortage": 2}),
    ("ICU", {"assigned": 6, "required": 6, "shortage": 0}),
])
def test_r19_ui_ward_resource_chart(ui_page, ward, expected):
    # TC79: confirm actual chart is visible and has accurate ward data.
    observed = resource_summary(ui_page, ward, "2026-12-11/Pagi")
    for field, value in expected.items():
        assert observed[field] == value, f"{ward}.{field}: expected {value}, got {observed.get(field)!r}"


# TC80 demonstration: change ward AND shift filters and inspect updated chart data.
# Requires ED morning=8, ED afternoon=5 and ICU morning=6 in seeded test roster.
def test_r19_ui_shift_and_ward_filter_updates(ui_page):
    from common import resource_summary
    selections = [("ED", "2026-12-11/Pagi", 8),
                  ("ED", "2026-12-11/Petang", 5),
                  ("ICU", "2026-12-11/Pagi", 6)]
    for ward, shift, expected_assigned in selections:
        actual = resource_summary(ui_page, ward, shift)
        assert actual["assigned"] == expected_assigned, (ward, shift, actual)
