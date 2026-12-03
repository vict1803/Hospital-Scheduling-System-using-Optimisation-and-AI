"""Black-box tests for R10. Inputs and expected results are independent of implementation.
Application-specific setup and observation must be supplied by the configured adapter.
"""
from common import assert_observation


def test_t2_39_r10(app_runner):
    """Open the cross-ward availability view while Ward B has three available staff in the selected shift."""
    case = {   'test_id': 'TC39',
        'req_id': 'R10',
        'test_type': 'Functional',
        'scenario': 'Open the cross-ward availability view while Ward B has three available staff in '
                    'the selected shift.',
        'expected_outcome': 'View shows the three eligible, available Ward B staff for that shift.',
        'given': {   'target_ward': 'ED',
                     'source_ward': 'Ward B',
                     'requested_shift': '2026-12-11/Pagi',
                     'candidates': [   {   'staff_id': 'S021',
                                           'ward': 'Ward B',
                                           'available': True,
                                           'qualified_for': ['ED'],
                                           'remaining_hours': 7,
                                           'source_ward_spare': True},
                                       {   'staff_id': 'S022',
                                           'ward': 'Ward B',
                                           'available': True,
                                           'qualified_for': ['ED'],
                                           'remaining_hours': 7,
                                           'source_ward_spare': True},
                                       {   'staff_id': 'S023',
                                           'ward': 'Ward B',
                                           'available': True,
                                           'qualified_for': ['ED'],
                                           'remaining_hours': 7,
                                           'source_ward_spare': True}]},
        'expected_observation': {'eligible_staff_ids': ['S021', 'S022', 'S023']},
        'note': 'Adapter verifies eligibility IDs. The separate Playwright test in this file verifies '
                'that the cross-ward view is visible.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_40_r10(app_runner):
    """Select a shift during which a Ward B nurse is on approved leave."""
    case = {'test_id': 'TC40',
     'req_id': 'R10',
     'test_type': 'Validation',
     'scenario': 'Select a shift during which a Ward B nurse is on approved leave.',
     'expected_outcome': 'Nurse is not shown as available for cross-ward duty on the affected shift.',
     'given': {'target_ward': 'ED',
               'requested_shift': '2026-12-11/Pagi',
               'candidates': [{'staff_id': 'S021',
                               'ward': 'Ward B',
                               'qualified_for': ['ED'],
                               'on_approved_leave': True}]},
     'expected_observation': {'eligible_staff_ids': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_41_r10(app_runner):
    """Filter a cross-ward view for ICU-qualified nurses while other available nurses lack the required qualification."""
    case = {'test_id': 'TC41',
     'req_id': 'R10',
     'test_type': 'Validation',
     'scenario': 'Filter a cross-ward view for ICU-qualified nurses while other available nurses lack '
                 'the required qualification.',
     'expected_outcome': 'Only staff satisfying the selected ICU qualification requirement appear as '
                         'suitable.',
     'given': {'target_ward': 'ICU',
               'required_qualification': 'ICU',
               'requested_shift': '2026-12-11/Pagi',
               'candidates': [{'staff_id': 'S021',
                               'ward': 'Ward B',
                               'available': True,
                               'qualified_for': ['General']},
                              {'staff_id': 'S022',
                               'ward': 'Ward B',
                               'available': True,
                               'qualified_for': ['ICU']}]},
     'expected_observation': {'eligible_staff_ids': ['S022']}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_42_r10(app_runner):
    """View cross-ward availability for a nurse whose additional assignment would breach their configured weekly-hours limit."""
    case = {'test_id': 'TC42',
     'req_id': 'R10',
     'test_type': 'Validation',
     'scenario': 'View cross-ward availability for a nurse whose additional assignment would breach '
                 'their configured weekly-hours limit.',
     'expected_outcome': 'Nurse is not presented as eligible for an additional shift that breaches the '
                         'configured rule.',
     'given': {'staff_id': 'S021',
               'role': 'nurse',
               'current_weekly_hours': 42,
               'additional_hours': 7,
               'weekly_limit': 42,
               'source_ward': 'Ward B',
               'target_ward': 'ED',
               'qualified': True,
               'available': True},
     'expected_observation': {'eligible_staff_ids': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_43_r10(app_runner):
    """Request available staff for a shift with no eligible staff in other wards."""
    case = {'test_id': 'TC43',
     'req_id': 'R10',
     'test_type': 'Edge',
     'scenario': 'Request available staff for a shift with no eligible staff in other wards.',
     'expected_outcome': 'View clearly indicates that no suitable staff are available.',
     'given': {'eligible_candidates': [], 'requested_shift': '2026-12-11/Pagi'},
     'expected_observation': {'eligible_staff_ids': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_44_r10(app_runner):
    """Select Ward B in the cross-ward availability view with staff in Wards A, B and C."""
    case = {'test_id': 'TC44',
     'req_id': 'R10',
     'test_type': 'Functional',
     'scenario': 'Select Ward B in the cross-ward availability view with staff in Wards A, B and C.',
     'expected_outcome': 'Ward-filtered results show the relevant Ward B entries, without unrelated '
                         'wards.',
     'given': {'source_ward_filter': 'Ward B',
               'candidates': [{'staff_id': 'S011', 'ward': 'Ward A'},
                              {'staff_id': 'S021', 'ward': 'Ward B'},
                              {'staff_id': 'S031', 'ward': 'Ward C'}]},
     'expected_observation': {'displayed_staff_ids': ['S021']}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_45_r10(app_runner):
    """Check whether transferring the last required qualified nurse from Ward B would take Ward B below its minimum shift coverage."""
    case = {'test_id': 'TC45',
     'req_id': 'R10',
     'test_type': 'Validation',
     'scenario': 'Check whether transferring the last required qualified nurse from Ward B would take '
                 'Ward B below its minimum shift coverage.',
     'expected_outcome': 'Staff is not shown as available for reassignment if removal would violate '
                         'Ward B minimum coverage.',
     'given': {'source_ward': 'Ward B',
               'target_ward': 'ED',
               'staff_id': 'S021',
               'qualified_assigned': 4,
               'minimum_required': 4,
               'requested_transfer_count': 1},
     'expected_observation': {'eligible_staff_ids': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_46_r10(app_runner):
    """Assign a previously available nurse to a conflicting shift, then refresh the cross-ward view."""
    case = {'test_id': 'TC46',
     'req_id': 'R10',
     'test_type': 'Validation',
     'scenario': 'Assign a previously available nurse to a conflicting shift, then refresh the '
                 'cross-ward view.',
     'expected_outcome': 'Nurse no longer appears available for the same overlapping shift.',
     'given': {'candidate_id': 'S021',
               'source_ward': 'Ward B',
               'target_ward': 'ED',
               'requested_shift': '2026-12-11/Pagi',
               'existing_assignments': [{'staff_id': 'S021', 'shift': '2026-12-11/Pagi'}]},
     'expected_observation': {'eligible_staff_ids': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_47_r10(app_runner):
    """Check cross-ward availability for a staff member whose previous shift ends exactly at the configurable minimum rest boundary."""
    case = {   'test_id': 'TC47',
        'req_id': 'R10',
        'test_type': 'Edge',
        'scenario': 'Check cross-ward availability for a staff member whose previous shift ends '
                    'exactly at the configurable minimum rest boundary.',
        'expected_outcome': 'Eligibility matches the configured minimum rest requirement, including '
                            'the exact boundary.',
        'given': {   'staff_id': 'S001',
                     'previous_shift_end': '2026-12-11T08:00',
                     'requested_start': '2026-12-11T19:00',
                     'minimum_rest_hours': 11,
                     'qualified': True,
                     'available': True,
                     'within_hours_limit': True,
                     'source_ward_spare': True},
        'expected_observation': {'eligible_staff_ids': ['S001']},
        'note': 'Exactly the configured minimum-rest boundary. The 11-hour value is a test '
                'configuration, not an established universal hospital policy.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_48_r10(app_runner):
    """Select an invalid/nonexistent target ward in the cross-ward availability interface, if direct ward selection is supported."""
    case = {'test_id': 'TC48',
     'req_id': 'R10',
     'test_type': 'Negative',
     'scenario': 'Select an invalid/nonexistent target ward in the cross-ward availability interface, '
                 'if direct ward selection is supported.',
     'expected_outcome': 'The system rejects the unknown ward and does not display unrelated staff.',
     'given': {'target_ward': 'NONEXISTENT_WARD'},
     'expected_observation': {'accepted': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_49_r10(app_runner):
    """Check a nurse assigned to a shift that ends at the requested shift's start time."""
    case = {'test_id': 'TC49',
     'req_id': 'R10',
     'test_type': 'Edge',
     'scenario': "Check a nurse assigned to a shift that ends at the requested shift's start time.",
     'expected_outcome': 'The nurse is only shown as eligible when the configured rest and other '
                         'scheduling constraints are satisfied.',
     'given': {'staff_id': 'S001',
               'previous_shift_end': '2026-12-11T14:00',
               'requested_start': '2026-12-11T14:00',
               'minimum_rest_hours': 11,
               'qualified': True,
               'available': True},
     'expected_observation': {'eligible_staff_ids': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_50_r10(app_runner):
    """Check staff already reserved for the requested shift in another ward."""
    case = {'test_id': 'TC50',
     'req_id': 'R10',
     'test_type': 'Negative',
     'scenario': 'Check staff already reserved for the requested shift in another ward.',
     'expected_outcome': 'Reserved staff are not misleadingly shown as freely available for a '
                         'conflicting assignment.',
     'given': {'staff_id': 'S001',
               'requested_shift': '2026-12-11/Pagi',
               'reserved_for_requested_shift': True,
               'qualified': True,
               'weekly_hours': 21,
               'weekly_limit': 42},
     'expected_observation': {'eligible_staff_ids': []}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_51_r10(app_runner):
    """Administrator opens cross-ward availability view for ED morning shift; one of three source-ward candidates is eligible."""
    case = {'test_id': 'TC51',
     'req_id': 'R10',
     'test_type': 'Functional',
     'scenario': 'Administrator opens cross-ward availability view for ED morning shift; one of three '
                 'source-ward candidates is eligible.',
     'expected_outcome': 'The actual cross-ward view appears and displays only qualified, available '
                         'S021; excludes S022 and S023.',
     'given': {'role': 'admin',
               'target_ward': 'ED',
               'shift': '2026-12-11/Pagi',
               'required_qualification': 'ED',
               'candidates': [{'staff_id': 'S021',
                               'source_ward': 'Ward B',
                               'qualified_for': ['ED'],
                               'available': True,
                               'remaining_hours': 7,
                               'source_ward_can_release': True},
                              {'staff_id': 'S022',
                               'source_ward': 'Ward B',
                               'qualified_for': ['General'],
                               'available': True,
                               'remaining_hours': 7,
                               'source_ward_can_release': True},
                              {'staff_id': 'S023',
                               'source_ward': 'Ward C',
                               'qualified_for': ['ED'],
                               'available': False,
                               'remaining_hours': 7,
                               'source_ward_can_release': True}]},
     'expected_observation': {'availability_view_visible': True,
                              'eligible_staff_ids': ['S021'],
                              'ineligible_staff_ids': ['S022', 'S023']},
     'verification_method': 'Demo + Test'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_52_r10(app_runner):
    """Administrator selects a shift with no eligible staff in another ward."""
    case = {'test_id': 'TC52',
     'req_id': 'R10',
     'test_type': 'Edge',
     'scenario': 'Administrator selects a shift with no eligible staff in another ward.',
     'expected_outcome': 'The view shows an empty-state message without suggesting unqualified staff.',
     'given': {'target_ward': 'ICU',
               'shift': '2026-12-11/Malam',
               'candidates': [{'staff_id': 'S021', 'qualified_for': ['General'], 'available': True}]},
     'expected_observation': {'availability_view_visible': True,
                              'eligible_staff_ids': [],
                              'empty_state_visible': True},
     'verification_method': 'Demo + Test'}
    observed = app_runner(case)
    assert_observation(case, observed)



# -------- Optional browser/demo verification for R10 --------
import pytest
from common import available_staff_ids, require_visible

@pytest.mark.parametrize("target,expected_ids", [
    ("ED", ["S021"]),
    ("ICU", []),
])
def test_r10_demo_cross_ward_view(ui_page, target, expected_ids):
    # TC51/TC52: eligible IDs must be derived from seeded staff records.
    actual_ids = available_staff_ids(ui_page, target, "2026-12-11/Pagi")
    assert actual_ids == expected_ids
    if not expected_ids:
        require_visible(ui_page, "availability_empty")


# TC39 browser check: the cross-ward view itself must be visible.
def test_r10_ui_availability_view_visible(ui_page):
    from common import available_staff_ids, require_visible
    actual = available_staff_ids(ui_page, "ED", "2026-12-11/Pagi")
    assert require_visible(ui_page, "availability_view").is_visible()
    assert isinstance(actual, list)
