"""Black-box tests for R08. Inputs and expected results are independent of implementation.
Application-specific setup and observation must be supplied by the configured adapter.
"""
from common import assert_observation


def test_t2_13_r08(app_runner):
    """Generate a scheduling report for a selected published 7-day roster."""
    case = {'test_id': 'TC13',
     'req_id': 'R08',
     'test_type': 'Functional',
     'scenario': 'Generate a scheduling report for a selected published 7-day roster.',
     'expected_outcome': 'A weekly report for that roster period is produced and reflects the selected '
                         'roster.',
     'given': {'roster_status': 'published', 'start': '2026-12-07', 'end': '2026-12-13'},
     'expected_observation': {'report_generated': True, 'period_days': 7}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_14_r08(app_runner):
    """Generate a scheduling report for a selected published four-week roster."""
    case = {'test_id': 'TC14',
     'req_id': 'R08',
     'test_type': 'Functional',
     'scenario': 'Generate a scheduling report for a selected published four-week roster.',
     'expected_outcome': 'A monthly/four-week scheduling report is produced for the selected roster '
                         'horizon.',
     'given': {'roster_status': 'published', 'start': '2026-12-07', 'end': '2027-01-03'},
     'expected_observation': {'report_generated': True, 'period_days': 28}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_15_r08(app_runner):
    """Use two published roster periods with different staff assignments and generate the report for only one."""
    case = {'test_id': 'TC15',
     'req_id': 'R08',
     'test_type': 'Validation',
     'scenario': 'Use two published roster periods with different staff assignments and generate the '
                 'report for only one.',
     'expected_outcome': 'Report includes assignments for the selected period, not records from the '
                         'other period.',
     'given': {'selected_period': '2026-12-07/2026-12-13', 'other_period': '2026-12-14/2026-12-20'},
     'expected_observation': {'selected_period_only': True}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_16_r08(app_runner):
    """Generate a report for a selected period with no roster assignments."""
    case = {'test_id': 'TC16',
     'req_id': 'R08',
     'test_type': 'Edge',
     'scenario': 'Generate a report for a selected period with no roster assignments.',
     'expected_outcome': 'Report displays no scheduling records or a clear empty-state message, rather '
                         'than fabricated shifts.',
     'given': {'roster_assignments': [], 'start': '2026-12-07', 'end': '2026-12-13'},
     'expected_observation': {'assignment_count': 0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_17_r08(app_runner):
    """Generate a report for a 7-day period where shifts exist on the first and last day."""
    case = {'test_id': 'TC17',
     'req_id': 'R08',
     'test_type': 'Validation',
     'scenario': 'Generate a report for a 7-day period where shifts exist on the first and last day.',
     'expected_outcome': 'Both boundary-day shifts are included; no out-of-period shifts appear.',
     'given': {'start': '2026-12-07', 'end': '2026-12-13', 'shift_dates': ['2026-12-07', '2026-12-13']},
     'expected_observation': {'includes_both_boundary_days': True, 'outside_period_count': 0}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_18_r08(app_runner):
    """Compare the generated report with a known 7-day roster covering two wards and multiple staff."""
    case = {   'test_id': 'TC18',
        'req_id': 'R08',
        'test_type': 'Validation',
        'scenario': 'Compare the generated report with a known 7-day roster covering two wards and '
                    'multiple staff.',
        'expected_outcome': 'Generated report contains exactly the same staff IDs, dates, wards and '
                            'shifts as the published test roster.',
        'given': {   'report_period': '2026-12-07/2026-12-13',
                     'roster_status': 'published',
                     'published_roster': [   {   'staff_id': 'S001',
                                                 'ward': 'ED',
                                                 'date': '2026-12-07',
                                                 'shift': 'Pagi'},
                                             {   'staff_id': 'S002',
                                                 'ward': 'ICU',
                                                 'date': '2026-12-08',
                                                 'shift': 'Petang'}]},
        'expected_observation': {   'report_generated': True,
                                    'assignments': [   {   'staff_id': 'S001',
                                                           'ward': 'ED',
                                                           'date': '2026-12-07',
                                                           'shift': 'Pagi'},
                                                       {   'staff_id': 'S002',
                                                           'ward': 'ICU',
                                                           'date': '2026-12-08',
                                                           'shift': 'Petang'}]},
        'note': 'This is a report content test, not a graph test; compare actual report rows '
                'extracted from the application.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_19_r08(app_runner):
    """Request a report with an invalid date range (end before start), where the report interface accepts date ranges."""
    case = {'test_id': 'TC19',
     'req_id': 'R08',
     'test_type': 'Negative',
     'scenario': 'Request a report with an invalid date range (end before start), where the report '
                 'interface accepts date ranges.',
     'expected_outcome': 'System rejects the invalid period with a clear validation message; it does '
                         'not present a misleading report.',
     'given': {'start': '2026-12-13', 'end': '2026-12-07'},
     'expected_observation': {'accepted': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_20_r08(app_runner):
    """Generate a weekly report for a roster period spanning December and January."""
    case = {'test_id': 'TC20',
     'req_id': 'R08',
     'test_type': 'Edge',
     'scenario': 'Generate a weekly report for a roster period spanning December and January.',
     'expected_outcome': 'The report includes the correct seven-day period across the year boundary '
                         'without losing assignments.',
     'given': {'start': '2026-12-28', 'end': '2027-01-03'},
     'expected_observation': {'report_generated': True, 'includes_year_boundary': True}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_21_r08(app_runner):
    """Request a report for a roster period that does not exist."""
    case = {'test_id': 'TC21',
     'req_id': 'R08',
     'test_type': 'Negative',
     'scenario': 'Request a report for a roster period that does not exist.',
     'expected_outcome': 'The system reports that no matching roster/report is available and does not '
                         'invent data.',
     'given': {'period': '2027-06-01/2027-06-07', 'roster_exists': False},
     'expected_observation': {'report_found': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_22_r08(app_runner):
    """Generate a four-week scheduling report that includes February 29 in a leap year."""
    case = {'test_id': 'TC22',
     'req_id': 'R08',
     'test_type': 'Edge',
     'scenario': 'Generate a four-week scheduling report that includes February 29 in a leap year.',
     'expected_outcome': 'The report includes shifts on February 29 and covers the full selected '
                         'four-week roster period.',
     'given': {'start': '2028-02-12', 'end': '2028-03-10'},
     'expected_observation': {'includes_feb_29': True, 'period_days': 28}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_23_r08(app_runner):
    """Attempt to generate a scheduling report without selecting a required roster or reporting period."""
    case = {'test_id': 'TC23',
     'req_id': 'R08',
     'test_type': 'Negative',
     'scenario': 'Attempt to generate a scheduling report without selecting a required roster or '
                 'reporting period.',
     'expected_outcome': 'The application requests a valid selection or displays an appropriate error '
                         'instead of producing an unrelated report.',
     'given': {'selected_period': None},
     'expected_observation': {'accepted': False}}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_24_r08(app_runner):
    """Administrator opens report screen, selects a published week (7–13 Dec), generates report and views it."""
    case = {   'test_id': 'TC24',
        'req_id': 'R08',
        'test_type': 'Functional',
        'scenario': 'Administrator opens report screen, selects a published week (7–13 Dec), '
                    'generates report and views it.',
        'expected_outcome': 'A visible weekly report is produced for the chosen dates and shows '
                            'exactly the two seeded assignments.',
        'given': {   'role': 'admin',
                     'period_type': 'weekly',
                     'start': '2026-12-07',
                     'end': '2026-12-13',
                     'published_roster': [   {   'staff_id': 'S001',
                                                 'ward': 'ED',
                                                 'date': '2026-12-07',
                                                 'shift': 'Pagi'},
                                             {   'staff_id': 'S002',
                                                 'ward': 'ICU',
                                                 'date': '2026-12-09',
                                                 'shift': 'Malam'}]},
        'expected_observation': {   'report_visible': True,
                                    'displayed_period': '2026-12-07/2026-12-13',
                                    'assignment_count': 2},
        'verification_method': 'Demo + Test',
        'note': 'Demo focuses on visible report generation for the chosen weekly period; content '
                'accuracy is covered in TC18.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_25_r08(app_runner):
    """Administrator changes report period from week to 28-day month/four-week roster and generates the new report."""
    case = {   'test_id': 'TC25',
        'req_id': 'R08',
        'test_type': 'Functional',
        'scenario': 'Administrator changes report period from week to 28-day month/four-week roster '
                    'and generates the new report.',
        'expected_outcome': 'A visible 28-day report contains both assignments and reflects the newly '
                            'selected period.',
        'given': {   'role': 'admin',
                     'period_type': 'four_week',
                     'start': '2026-12-07',
                     'end': '2027-01-03',
                     'published_roster': [   {   'staff_id': 'S003',
                                                 'date': '2026-12-08',
                                                 'ward': 'ED',
                                                 'shift': 'Petang'},
                                             {   'staff_id': 'S004',
                                                 'date': '2026-12-28',
                                                 'ward': 'ICU',
                                                 'shift': 'Pagi'}]},
        'expected_observation': {   'report_visible': True,
                                    'displayed_period': '2026-12-07/2027-01-03',
                                    'period_days': 28,
                                    'assignment_count': 2},
        'verification_method': 'Demo + Test',
        'note': 'Demo focuses on regenerating the report for the selected four-week horizon; compare '
                'records separately under TC18.'}
    observed = app_runner(case)
    assert_observation(case, observed)


def test_t2_26_r08(app_runner):
    """Request a calendar-month report for January (31 days), separate from a four-week (28-day) reporting horizon."""
    case = {   'test_id': 'TC26',
        'req_id': 'R08',
        'test_type': 'Edge',
        'scenario': 'Request a calendar-month report for January (31 days), separate from a four-week '
                    '(28-day) reporting horizon.',
        'expected_outcome': 'Calendar-month report covers 1–31 January (31 inclusive days), including '
                            'assignments on the first and last dates.',
        'given': {   'role': 'admin',
                     'period_type': 'calendar_month',
                     'month': '2027-01',
                     'start': '2027-01-01',
                     'end': '2027-01-31',
                     'published_roster': [   {'date': '2027-01-01', 'staff_id': 'S001'},
                                             {'date': '2027-01-31', 'staff_id': 'S002'}]},
        'expected_observation': {   'report_visible': True,
                                    'period_days': 31,
                                    'assignment_count': 2,
                                    'includes_first_day': True,
                                    'includes_last_day': True},
        'verification_method': 'Demo + Test',
        'note': 'Requires the application to support calendar-month reporting separately from fixed '
                'four-week rosters.'}
    observed = app_runner(case)
    assert_observation(case, observed)



# -------- Optional browser/demo verification for R08 --------
import pytest
from common import S, generate_report

@pytest.mark.parametrize("kind,start,end,days", [
    ("weekly", "2026-12-07", "2026-12-13", 7),
    ("four_week", "2026-12-07", "2027-01-03", 28),
])
def test_r08_demo_report_per_period(ui_page, kind, start, end, days):
    # TC24/TC25: demo the real report, with seeded published assignments.
    result = generate_report(ui_page, kind, start, end)
    assert result.get_attribute("data-period-days") == str(days)
    assert ui_page.get_by_test_id(S["report_row"]).count() == 2  # Seed two published rows for each scenario
