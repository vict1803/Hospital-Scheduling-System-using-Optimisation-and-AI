"""Black-box tests for R09. Inputs and expected results are independent of implementation.
Application-specific setup and observation must be supplied by the configured adapter.
"""
from common import assert_observation


def test_t2_27_r09(app_runner):
    """Admin records approved leave for a nurse covering a specific shift date."""
    case = {'test_id': 'TC27',
     'req_id': 'R09',
     'test_type': 'Functional',
     'scenario': 'Admin records approved leave for a nurse covering a specific shift date.',
     'expected_outcome': 'Staff appears as unavailable on the relevant date in the availability list.',
     'given': {'staff_id': 'S001',
               'leave_start': '2026-12-10',
               'leave_end': '2026-12-12',
               'check_date': '2026-12-11'},
     'expected_observation': {'unavailable_on_leave_date': True}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_28_r09(app_runner):
    """Admin marks a staff member reserved for a specified shift period."""
    case = {'test_id': 'TC28',
     'req_id': 'R09',
     'test_type': 'Functional',
     'scenario': 'Admin marks a staff member reserved for a specified shift period.',
     'expected_outcome': 'Staff is shown as reserved for that period, distinct from freely available '
                         'staff.',
     'given': {'staff_id': 'S002', 'reserved_date': '2026-12-11'},
     'expected_observation': {'reserved_for_shift': True}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_29_r09(app_runner):
    """Generate a roster covering a nurse’s approved leave date."""
    case = {'test_id': 'TC29',
     'req_id': 'R09',
     'test_type': 'Validation',
     'scenario': 'Generate a roster covering a nurse’s approved leave date.',
     'expected_outcome': 'Nurse is not assigned to any shift on the approved leave date.',
     'given': {'staff_id': 'S001',
               'approved_leave': '2026-12-10/2026-12-12',
               'roster_period': '2026-12-07/2026-12-13'},
     'expected_observation': {'assigned_during_leave': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_30_r09(app_runner):
    """View availability immediately before, during and after a dated leave period."""
    case = {'test_id': 'TC30',
     'req_id': 'R09',
     'test_type': 'Validation',
     'scenario': 'View availability immediately before, during and after a dated leave period.',
     'expected_outcome': 'Staff is unavailable for the leave period, but the leave alone does not mark '
                         'the staff unavailable outside it.',
     'given': {'staff_id': 'S001',
               'approved_leave': '2026-12-10/2026-12-12',
               'check_dates': ['2026-12-09', '2026-12-11', '2026-12-13']},
     'expected_observation': {'availability_pattern': [True, False, True]}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_31_r09(app_runner):
    """Attempt to record an unavailable period with an end date before its start date."""
    case = {   'test_id': 'TC31',
        'req_id': 'R09',
        'test_type': 'Negative',
        'scenario': 'Attempt to record an unavailable period with an end date before its start date.',
        'expected_outcome': 'Invalid period is rejected with an explanatory error.',
        'given': {'start': '2026-12-12', 'end': '2026-12-10'},
        'expected_observation': {'accepted': False, 'validation_error_present': True},
        'note': 'Invalid because 12 Dec end? Here start=12 Dec and end=10 Dec: end precedes start. A '
                'historical date alone is not inherently invalid.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_32_r09(app_runner):
    """Display availability when no staff are reserved or unavailable for the requested period."""
    case = {'test_id': 'TC32',
     'req_id': 'R09',
     'test_type': 'Edge',
     'scenario': 'Display availability when no staff are reserved or unavailable for the requested '
                 'period.',
     'expected_outcome': 'List displays an empty state or zero entries without errors.',
     'given': {'leave_records': [], 'reservations': []},
     'expected_observation': {'unavailable_count': 0, 'reserved_count': 0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_33_r09(app_runner):
    """Record overlapping approved leave periods, cancel one, then check the overlapping dates."""
    case = {'test_id': 'TC33',
     'req_id': 'R09',
     'test_type': 'Validation',
     'scenario': 'Record overlapping approved leave periods, cancel one, then check the overlapping '
                 'dates.',
     'expected_outcome': 'Staff remains unavailable on dates still covered by the remaining approved '
                         'leave record.',
     'given': {'staff_id': 'S001',
               'leave_periods': ['2026-12-10/2026-12-12', '2026-12-11/2026-12-14'],
               'cancel_first': True,
               'check_date': '2026-12-12'},
     'expected_observation': {'unavailable_on_overlap_after_cancellation': True}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_34_r09(app_runner):
    """Record a one-day approved leave period where start and end dates are identical."""
    case = {'test_id': 'TC34',
     'req_id': 'R09',
     'test_type': 'Edge',
     'scenario': 'Record a one-day approved leave period where start and end dates are identical.',
     'expected_outcome': 'Staff is unavailable for that one date only, and available on adjacent dates '
                         'if no other restriction applies.',
     'given': {'staff_id': 'S001', 'leave_start': '2026-12-10', 'leave_end': '2026-12-10'},
     'expected_observation': {'unavailable_on_leave_date': True, 'available_on_adjacent_dates': True}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_35_r09(app_runner):
    """Attempt to save an unavailability record for a staff ID that is not registered."""
    case = {   'test_id': 'TC35',
        'req_id': 'R09',
        'test_type': 'Negative',
        'scenario': 'Attempt to save an unavailability record for a staff ID that is not registered.',
        'expected_outcome': 'The entry is rejected or requires selection of a valid registered staff '
                            'member; no orphaned unavailable record is created.',
        'given': {'staff_id': 'UNKNOWN', 'leave_start': '2026-12-10', 'leave_end': '2026-12-12'},
        'expected_observation': {'accepted': False, 'record_created': False},
        'note': 'Adapter must check registered staff list and confirm no unavailability record was '
                'persisted.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_36_r09(app_runner):
    """Record leave ending on one date and another leave period starting the following date."""
    case = {'test_id': 'TC36',
     'req_id': 'R09',
     'test_type': 'Edge',
     'scenario': 'Record leave ending on one date and another leave period starting the following '
                 'date.',
     'expected_outcome': 'The unavailability view reflects both periods accurately, with no unintended '
                         'gap or extra unavailable date.',
     'given': {'staff_id': 'S001', 'leave_periods': ['2026-12-10/2026-12-12', '2026-12-13/2026-12-15']},
     'expected_observation': {'both_leave_periods_recorded': True, 'extra_unavailable_dates': 0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_37_r09(app_runner):
    """Attempt to publish a roster that assigns a staff member during an approved leave period."""
    case = {'test_id': 'TC37',
     'req_id': 'R09',
     'test_type': 'Negative',
     'scenario': 'Attempt to publish a roster that assigns a staff member during an approved leave '
                 'period.',
     'expected_outcome': 'Publication is blocked or the conflicting assignment is removed by '
                         're-optimisation; approved-leave staff are not published as assigned.',
     'given': {'staff_id': 'S001',
               'approved_leave': '2026-12-11',
               'attempted_published_shift': '2026-12-11/Pagi'},
     'expected_observation': {'published_with_leave_conflict': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_38_r09(app_runner):
    """Attempt a roster assignment that overlaps the partial-day reserved time window for the same staff member."""
    case = {   'test_id': 'TC38',
        'req_id': 'R09',
        'test_type': 'Negative',
        'scenario': 'Attempt to assign a nurse to a shift already reserved for another duty.',
        'expected_outcome': 'The reserved staff member cannot receive another conflicting shift '
                            'assignment.',
        'given': {   'staff_id': 'S041',
                     'reserved_shift': '2026-12-11/Petang',
                     'proposed_shift': '2026-12-11/Petang'},
        'expected_observation': {'assignment_accepted': False, 'conflicting_reservation_found': True},
        'verification_method': 'Test',
        'note': 'Uses shift-level reservation rather than assuming partial-day reservations are '
                'implemented. Confirm whether reservations block conflicting assignments.'}
    observed = app_runner(case)
    assert_observation(case, observed)

