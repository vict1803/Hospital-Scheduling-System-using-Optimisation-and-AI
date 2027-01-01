"""
Team 3 - Roster Generation & Scheduling  (R05, R06, R07, R20, R21, R22)
Black-box tests for T3-01 to T3-65 in the "T3 - Roster Generation and Scheduling" sheet.
Owner: Tharini. Black-box tests: Playwright uses the web app like a real user (no application code is imported).

PLACEHOLDERS (TBC): the URLs, data-testid selectors and rule codes below must match the Django
pages once they are built. Each test assumes a fresh, empty test database.

Setup:  pip install pytest-playwright  and then  playwright install
Run:    APP_URL=http://localhost:8000 APP_ADMIN_USER=.. APP_ADMIN_PASS=.. \
        APP_STAFF_USER=.. APP_STAFF_PASS=.. pytest tests/T3-Roster_Generation/test_roster_tharini.py -v
"""
import os
import re
import time
from collections import Counter
from datetime import date, timedelta

import pytest


# ================================================================== SETTINGS
BASE_URL = os.getenv("APP_URL", "http://localhost:8000")
ADMIN = (os.getenv("APP_ADMIN_USER", "admin"), os.getenv("APP_ADMIN_PASS", "admin"))
STAFF = (os.getenv("APP_STAFF_USER", "staff"), os.getenv("APP_STAFF_PASS", "staff"))
STAFF_NAME = os.getenv("APP_STAFF_NAME", "Staff 01")    # TBC: the staff record linked to the STAFF login

URL = {
    "login": "/login/",
    "logout": "/logout/",
    "dashboard": "/dashboard/",
    "my_schedule": "/my-schedule/",
    "staff": "/staff/add/",
    "leave": "/leave/add/",
    "rules": "/settings/rules/",
    "rotation": "/settings/rotation/",
    "roles": "/settings/roles/add/",
    "benchmarks": "/settings/benchmarks/",               # TBC: how QMC-1 / test instances are loaded
    "generate": "/roster/generate/",
}
APPROVE_PATH = "approve/"                                 # added to a roster's own URL
PUBLISH_PATH = "publish/"
CHANGE_LOG_PATH = "changes/"

SHIFT_TIMES = {"Pagi": ("07:00", "14:00"), "Petang": ("14:00", "21:00"), "Malam": ("21:00", "08:00")}
SHIFTS = set(SHIFT_TIMES)
SHIFT_HOURS = {"Pagi": 7, "Petang": 7, "Malam": 11}       # report Table 4.2 / Section 4.1.2
TIME_LIMIT_S = 90                                         # solver time limit for full generation (report Table 4.3)

S = {  # data-testid placeholders (TBC)
    # login
    "user": "[data-testid=login-username]",
    "pass": "[data-testid=login-password]",
    "login": "[data-testid=login-submit]",
    # add staff
    "staff_name": "[data-testid=staff-name]",
    "staff_role": "[data-testid=staff-role]",
    "staff_save": "[data-testid=staff-save]",
    # add approved leave
    "leave_staff": "[data-testid=leave-staff]",
    "leave_from": "[data-testid=leave-from]",
    "leave_to": "[data-testid=leave-to]",
    "leave_save": "[data-testid=leave-save]",
    # rules (settings page)
    "coverage": "[data-testid=coverage-per-shift]",
    "limit_role": "[data-testid=hours-limit-role]",
    "limit_hours": "[data-testid=hours-limit]",
    "seed": "[data-testid=solver-seed]",
    "rules_save": "[data-testid=rules-save]",
    "rules_err": "[data-testid=rules-error]",
    # add a staff role
    "new_role": "[data-testid=role-name]",
    "role_save": "[data-testid=role-save]",
    # rotation length per role (R07)
    "rot_role": "[data-testid=rotation-role]",
    "rot_len": "[data-testid=rotation-length]",           # options: "" / Weekly / Monthly
    "rot_save": "[data-testid=rotation-save]",
    "rot_err": "[data-testid=rotation-error]",
    # benchmark instances (R22)
    "bench": "[data-testid=benchmark-select]",
    "bench_load": "[data-testid=benchmark-load]",
    # generate roster
    "role": "[data-testid=roster-role]",
    "period": "[data-testid=roster-period]",              # Weekly / Monthly
    "start": "[data-testid=roster-start]",
    "generate": "[data-testid=generate-roster]",
    "gen_err": "[data-testid=generate-error]",
    "solve_time": "[data-testid=solve-time]",             # e.g. "12.3 s"
    # roster view (Wireframe 2)
    "status": "[data-testid=roster-status]",              # Draft / Published
    "cell": "[data-testid=roster-cell]",                  # one per assignment: data-staff, data-date, data-shift, data-broken
    "shift_label": "[data-testid=shift-label]",           # data-shift, data-start, data-end
    "week_hours": "[data-testid=staff-week-hours]",       # data-staff, data-week-start, data-hours
    "hard": "[data-testid=hard-violation-count]",         # Constraint Check panel
    "soft": "[data-testid=soft-warning-count]",
    "violation": "[data-testid=violation]",               # data-rule, data-staff, data-date
    "revalidate": "[data-testid=revalidate]",
    "approve": "[data-testid=approve-publish]",
    # edit a draft roster
    "edit_action": "[data-testid=edit-action]",           # Add / Remove
    "edit_staff": "[data-testid=edit-staff]",
    "edit_date": "[data-testid=edit-date]",
    "edit_shift": "[data-testid=edit-shift]",
    "edit_save": "[data-testid=edit-save]",
    # change log
    "log_row": "[data-testid=change-log-row]",            # data-staff, data-date, data-time
    # dashboard
    "draft_alert": "[data-testid=draft-ready-alert]",
    "review_link": "[data-testid=draft-review-link]",
    # staff: My Schedule (Wireframe 4)
    "my_shift": "[data-testid=my-shift]",                 # data-date, data-shift
}

RULE = {  # data-rule codes on violations (TBC)
    "leave": "approved_leave",
    "double": "double_booking",
    "hours": "weekly_hours",
    "coverage": "coverage",
}

D = lambda day, month=3, year=2027: date(year, month, day)   # D(1) = 1 Mar 2027 (a Monday)


# ================================================================== BROWSER HELPERS
def visible(page, sel, ms=3000):
    try:
        page.locator(sel).first.wait_for(state="visible", timeout=ms)
        return True
    except Exception:
        return False


def text(page, sel):
    return page.locator(sel).first.inner_text().strip()


def number(page, sel):
    return float(re.search(r"\d+(\.\d+)?", text(page, sel)).group())


def login(page, creds):
    page.set_default_timeout(TIME_LIMIT_S * 1000 + 30_000)   # generation can take up to 90 s
    page.goto(BASE_URL + URL["login"])
    page.fill(S["user"], creds[0])
    page.fill(S["pass"], creds[1])
    page.click(S["login"])
    page.wait_for_load_state("networkidle")


def switch_user(page, creds):
    page.goto(BASE_URL + URL["logout"])
    login(page, creds)


def add_staff(page, how_many, role="Nurse", prefix="Staff"):
    """Adds staff called 'Staff 01', 'Staff 02', ... and returns their names."""
    names = [f"{prefix} {i:02d}" for i in range(1, how_many + 1)]
    for name in names:
        page.goto(BASE_URL + URL["staff"])
        page.fill(S["staff_name"], name)
        page.select_option(S["staff_role"], role)
        page.click(S["staff_save"])
    return names


def set_rule(page, field, value):
    page.goto(BASE_URL + URL["rules"])
    page.fill(S[field], str(value))
    page.click(S["rules_save"])


def set_hours_limit(page, role, hours):
    page.goto(BASE_URL + URL["rules"])
    page.select_option(S["limit_role"], role)
    page.fill(S["limit_hours"], str(hours))
    page.click(S["rules_save"])


def set_rotation(page, role, length):
    page.goto(BASE_URL + URL["rotation"])
    page.select_option(S["rot_role"], role)
    page.select_option(S["rot_len"], length)
    page.click(S["rot_save"])


def add_leave(page, name, first_day, last_day):
    page.goto(BASE_URL + URL["leave"])
    page.select_option(S["leave_staff"], name)
    page.fill(S["leave_from"], first_day.isoformat())
    page.fill(S["leave_to"], last_day.isoformat())
    page.click(S["leave_save"])


def prepare(page, staff=20, coverage=2, role="Nurse", prefix="Staff"):
    """The test 'precondition': staff exist and coverage is set. Returns staff names."""
    names = add_staff(page, staff, role, prefix)
    set_rule(page, "coverage", coverage)
    return names


def load_benchmark(page, name):
    page.goto(BASE_URL + URL["benchmarks"])
    page.select_option(S["bench"], name)
    page.click(S["bench_load"])


def generate(page, period=None, start=None, role=None):
    """Clicks Generate Roster and returns the roster page's URL.
    period=None: use the role's rotation setting (R07). start=None: leave the date empty."""
    page.goto(BASE_URL + URL["generate"])
    if role is not None:
        page.select_option(S["role"], role)
    if period is not None:
        page.select_option(S["period"], period)
    if start is not None:
        page.fill(S["start"], start.isoformat())
    page.click(S["generate"])
    page.wait_for_load_state("networkidle")
    return page.url


def roster(page):
    """Reads the roster on screen as a list of (staff, date, shift)."""
    cells = page.locator(S["cell"])
    return [
        (cells.nth(i).get_attribute("data-staff"),
         date.fromisoformat(cells.nth(i).get_attribute("data-date")),
         cells.nth(i).get_attribute("data-shift"))
        for i in range(cells.count())
    ]


def broken_cells(page):
    cells = page.locator(S["cell"])
    return {
        (cells.nth(i).get_attribute("data-staff"),
         date.fromisoformat(cells.nth(i).get_attribute("data-date")),
         cells.nth(i).get_attribute("data-shift"))
        for i in range(cells.count())
        if cells.nth(i).get_attribute("data-broken") == "true"
    }


def violations(page):
    """Rule codes listed in the Constraint Check panel, e.g. ['approved_leave']."""
    v = page.locator(S["violation"])
    return [v.nth(i).get_attribute("data-rule") for i in range(v.count())]


def edit(page, action, name, day, shift):
    """Admin edits the open Draft roster. action = 'Add' or 'Remove'."""
    page.select_option(S["edit_action"], action)
    page.select_option(S["edit_staff"], name)
    page.fill(S["edit_date"], day.isoformat())
    page.select_option(S["edit_shift"], shift)
    page.click(S["edit_save"])
    page.wait_for_load_state("networkidle")


def approve(page):
    page.click(S["approve"])
    page.wait_for_load_state("networkidle")


def approve_blocked(page):
    """True if Approve & Publish is disabled, or clicking it leaves the roster as Draft."""
    if page.locator(S["approve"]).first.is_disabled():
        return True
    approve(page)
    return text(page, S["status"]) == "Draft"


def status_of(page, roster_url):
    page.goto(roster_url)
    return text(page, S["status"])


def my_shifts(page, week):
    """Staff view: the (date, shift) pairs shown in My Schedule for the given days."""
    page.goto(BASE_URL + URL["my_schedule"] + f"?week={week[0].isoformat()}")
    s = page.locator(S["my_shift"])
    found = {(date.fromisoformat(s.nth(i).get_attribute("data-date")), s.nth(i).get_attribute("data-shift"))
             for i in range(s.count())}
    return {(d, sh) for d, sh in found if d in week}


def shown_week_hours(page):
    """{(staff, week start date): hours} as shown on the roster page."""
    h = page.locator(S["week_hours"])
    return {(h.nth(i).get_attribute("data-staff"), date.fromisoformat(h.nth(i).get_attribute("data-week-start"))):
            float(h.nth(i).get_attribute("data-hours")) for i in range(h.count())}


# ================================================================== RULE HELPERS (plain Python, no browser)
def days(start, count):
    return [start + timedelta(days=i) for i in range(count)]


def weeks(start, count):
    return [days(start + timedelta(weeks=k), 7) for k in range(count)]


def dates_in(rows):
    return {d for _, d, _ in rows}


def staff_per_shift(rows):
    """{(date, shift): number of staff}"""
    return Counter((d, s) for _, d, s in rows)


def coverage_met(rows, all_days, per_shift):
    counts = staff_per_shift(rows)
    return all(counts[(d, s)] >= per_shift for d in all_days for s in SHIFTS)


def double_bookings(rows):
    """(staff, date) pairs with more than one shift on the same day."""
    return [key for key, n in Counter((p, d) for p, d, _ in rows).items() if n > 1]


def no_rest_day(rows, names, all_days):
    """(staff, window start) for every 7-day window in which a staff member works all 7 days (no HK)."""
    worked = {(p, d) for p, d, _ in rows}
    return [(p, all_days[i]) for p in names for i in range(len(all_days) - 6)
            if all((p, d) in worked for d in all_days[i:i + 7])]


def km_breaks(rows):
    """Staff who work Malam on two days in a row AND still work the day after (no KM rest day)."""
    malam = {(p, d) for p, d, s in rows if s == "Malam"}
    worked = {(p, d) for p, d, _ in rows}
    return [(p, d) for p, d in malam
            if (p, d + timedelta(days=1)) in malam and (p, d + timedelta(days=2)) in worked]


def hours_in(rows, week):
    """{staff: hours} for shifts that START on a day in the week."""
    total = Counter()
    for p, d, s in rows:
        if d in week:
            total[p] += SHIFT_HOURS[s]
    return total


# ================================================================== FIXTURES
@pytest.fixture
def admin(page):
    login(page, ADMIN)
    return page


@pytest.fixture
def staff(page):
    login(page, STAFF)
    return page


# ================================================================== R05  WEEKLY ROSTER  (T3-01 to T3-11)
WEEK = days(D(1), 7)                        # 1-7 Mar 2027


def test_t3_01_weekly_roster_covers_7_days_with_2_staff_per_shift(admin):
    prepare(admin, staff=20, coverage=2)
    generate(admin, "Weekly", D(1))
    rows = roster(admin)
    assert text(admin, S["status"]) == "Draft"
    assert dates_in(rows) == set(WEEK)                            # exactly 1-7 Mar
    assert coverage_met(rows, WEEK, 2)                            # every shift has (at least) 2 staff


def test_t3_02_every_day_shows_pagi_petang_and_malam_with_times(admin):
    prepare(admin)
    generate(admin, "Weekly", D(1))
    labels = admin.locator(S["shift_label"])
    shown = {labels.nth(i).get_attribute("data-shift"):
             (labels.nth(i).get_attribute("data-start"), labels.nth(i).get_attribute("data-end"))
             for i in range(labels.count())}
    assert shown == SHIFT_TIMES                                   # 7am-2pm, 2pm-9pm, 9pm-8am
    rows = roster(admin)
    for d in WEEK:
        assert {s for _, day, s in rows if day == d} == SHIFTS    # all 3 shifts staffed every day


def test_t3_03_no_staff_is_double_booked(admin):
    prepare(admin)
    generate(admin, "Weekly", D(1))
    assert double_bookings(roster(admin)) == []


def test_t3_04_staff_on_leave_get_no_shifts_and_coverage_is_still_met(admin):
    names = prepare(admin, staff=20, coverage=2)
    on_leave = names[:3]
    for name in on_leave:
        add_leave(admin, name, D(3), D(5))
    generate(admin, "Weekly", D(1))
    rows = roster(admin)
    assert [(p, d) for p, d, _ in rows if p in on_leave and d in days(D(3), 3)] == []
    assert coverage_met(rows, WEEK, 2)


def test_t3_05_every_staff_member_has_a_rest_day(admin):
    names = prepare(admin)
    generate(admin, "Weekly", D(1))
    assert no_rest_day(roster(admin), names, WEEK) == []


def test_t3_06_km_rest_day_after_two_night_shifts(admin):
    # The engine chooses who works nights, so EVERY pair of Malam shifts is checked
    # (this includes anyone working Malam on 2 and 3 Mar).
    prepare(admin)
    generate(admin, "Weekly", D(1))
    assert km_breaks(roster(admin)) == []


def test_t3_07_rule_checker_reports_zero_hard_violations(admin):
    prepare(admin)
    generate(admin, "Weekly", D(1))
    assert number(admin, S["hard"]) == 0


def test_t3_08_week_crossing_march_into_april_has_correct_dates(admin):
    prepare(admin)
    generate(admin, "Weekly", D(29))
    assert dates_in(roster(admin)) == set(days(D(29), 7))         # 29 Mar - 4 Apr


def test_t3_09_leave_on_first_and_last_day_of_the_week(admin):
    names = prepare(admin)
    staff_a = names[0]
    add_leave(admin, staff_a, D(1), D(1))
    add_leave(admin, staff_a, D(7), D(7))
    generate(admin, "Weekly", D(1))
    assert [d for p, d, _ in roster(admin) if p == staff_a and d in (D(1), D(7))] == []
    # (2-6 Mar: Staff A MAY be assigned, so nothing to check there)


def test_t3_10_too_few_staff_gives_message_and_no_roster(admin):
    prepare(admin, staff=3, coverage=2)                           # 6 staff needed per day, only 3 exist
    generate(admin, "Weekly", D(1))
    assert visible(admin, S["gen_err"])
    assert "coverage" in text(admin, S["gen_err"]).lower()        # names the blocking rule
    assert re.search(r"\d", text(admin, S["gen_err"]))            # states the shortfall (a number)
    assert roster(admin) == []


def test_t3_11_missing_start_date_gives_message_and_no_roster(admin):      # TBC with team
    prepare(admin)
    generate(admin, "Weekly", start=None)
    assert visible(admin, S["gen_err"])
    assert "start date" in text(admin, S["gen_err"]).lower()      # asks for a start date
    assert roster(admin) == []


# ================================================================== R06  MONTHLY ROSTER  (T3-12 to T3-21)
MONTH = days(D(1), 28)                       # 1-28 Mar 2027


def test_t3_12_monthly_roster_covers_exactly_28_days(admin):
    prepare(admin, staff=50, coverage=2)
    generate(admin, "Monthly", D(1))
    assert text(admin, S["status"]) == "Draft"
    assert dates_in(roster(admin)) == set(MONTH)


def test_t3_13_no_double_booking_in_28_days(admin):
    prepare(admin, staff=50)
    generate(admin, "Monthly", D(1))
    assert double_bookings(roster(admin)) == []


def test_t3_14_rest_day_in_every_7_day_window(admin):
    # Checks EVERY 7-day window (1-7, 2-8, 3-9 ... 22-28 Mar), so week boundaries are included.
    names = prepare(admin, staff=50)
    generate(admin, "Monthly", D(1))
    assert no_rest_day(roster(admin), names, MONTH) == []


def test_t3_15_km_rest_day_across_week_boundary(admin):
    # Every Malam pair is checked, including 7-8 Mar (end of week 1 into week 2).
    prepare(admin, staff=50)
    generate(admin, "Monthly", D(1))
    assert km_breaks(roster(admin)) == []


def test_t3_16_leave_crossing_week_boundary_is_respected(admin):
    names = prepare(admin, staff=50, coverage=2)
    staff_a = names[0]
    add_leave(admin, staff_a, D(6), D(9))
    generate(admin, "Monthly", D(1))
    rows = roster(admin)
    assert [d for p, d, _ in rows if p == staff_a and d in days(D(6), 4)] == []
    assert coverage_met(rows, MONTH, 2)


def test_t3_17_rule_checker_reports_zero_hard_violations(admin):
    prepare(admin, staff=50)
    generate(admin, "Monthly", D(1))
    assert number(admin, S["hard"]) == 0


def test_t3_18_monthly_roster_crossing_end_of_february(admin):
    prepare(admin, staff=50)
    generate(admin, "Monthly", D(15, 2))
    assert dates_in(roster(admin)) == set(days(D(15, 2), 28))     # 15 Feb - 14 Mar 2027


def test_t3_19_monthly_roster_crossing_year_boundary(admin):
    prepare(admin, staff=50)
    generate(admin, "Monthly", D(20, 12))
    shown = dates_in(roster(admin))
    expected = days(D(20, 12), 28)                                # 20 Dec 2027 - 16 Jan 2028
    assert shown == set(expected) and len(shown) == 28 and expected[-1] == D(16, 1, 2028)


def test_t3_20_too_few_staff_gives_message_and_no_roster(admin):
    prepare(admin, staff=3, coverage=2)
    generate(admin, "Monthly", D(1))
    assert visible(admin, S["gen_err"])
    assert "coverage" in text(admin, S["gen_err"]).lower()
    assert re.search(r"\d", text(admin, S["gen_err"]))            # states the shortfall (a number)
    assert roster(admin) == []


def test_t3_21_missing_start_date_gives_message_and_no_roster(admin):      # TBC with team
    prepare(admin, staff=50)
    generate(admin, "Monthly", start=None)
    assert visible(admin, S["gen_err"])
    assert "start date" in text(admin, S["gen_err"]).lower()      # asks for a start date
    assert roster(admin) == []


# ================================================================== R07  ROTATION LENGTH PER ROLE  (T3-22 to T3-27)
def prepare_nurses_and_doctors(page):
    add_staff(page, 20, role="Nurse", prefix="Nurse")
    add_staff(page, 20, role="Doctor", prefix="Doctor")
    set_rule(page, "coverage", 2)


def test_t3_22_each_role_uses_its_own_rotation_length(admin):
    prepare_nurses_and_doctors(admin)
    set_rotation(admin, "Nurse", "Weekly")
    set_rotation(admin, "Doctor", "Monthly")
    generate(admin, role="Nurse", start=D(1))
    assert dates_in(roster(admin)) == set(days(D(1), 7))          # 1-7 Mar
    generate(admin, role="Doctor", start=D(1))
    assert dates_in(roster(admin)) == set(days(D(1), 28))         # 1-28 Mar


def test_t3_23_changing_weekly_to_monthly_changes_next_roster(admin):
    prepare_nurses_and_doctors(admin)
    set_rotation(admin, "Nurse", "Weekly")
    set_rotation(admin, "Nurse", "Monthly")
    generate(admin, role="Nurse", start=D(8))
    assert dates_in(roster(admin)) == set(days(D(8), 28))         # 8 Mar - 4 Apr


def test_t3_24_earlier_published_roster_is_unchanged(admin):
    prepare_nurses_and_doctors(admin)
    set_rotation(admin, "Nurse", "Weekly")
    url = generate(admin, role="Nurse", start=D(1))
    approve(admin)
    before = sorted(roster(admin))
    set_rotation(admin, "Nurse", "Monthly")
    admin.goto(url)
    assert text(admin, S["status"]) == "Published"
    assert sorted(roster(admin)) == before


def test_t3_25_one_role_change_does_not_affect_another(admin):
    prepare_nurses_and_doctors(admin)
    set_rotation(admin, "Nurse", "Monthly")
    set_rotation(admin, "Doctor", "Monthly")
    set_rotation(admin, "Nurse", "Weekly")                         # change nurses only
    generate(admin, role="Doctor", start=D(1))
    assert dates_in(roster(admin)) == set(days(D(1), 28))         # doctors still 28 days


def test_t3_26_staff_user_cannot_open_rotation_setting(admin):
    set_rotation(admin, "Nurse", "Weekly")
    switch_user(admin, STAFF)
    admin.goto(BASE_URL + URL["rotation"])                         # staff types the URL directly
    assert not visible(admin, S["rot_save"], 1500)                 # access denied: no form to change
    switch_user(admin, ADMIN)
    admin.goto(BASE_URL + URL["rotation"])
    admin.select_option(S["rot_role"], "Nurse")
    assert admin.input_value(S["rot_len"]) == "Weekly"             # setting unchanged


def test_t3_27_empty_rotation_length_is_rejected(admin):          # TBC with team
    set_rotation(admin, "Nurse", "Weekly")
    set_rotation(admin, "Nurse", "")                               # no option selected
    assert visible(admin, S["rot_err"])
    admin.goto(BASE_URL + URL["rotation"])
    admin.select_option(S["rot_role"], "Nurse")
    assert admin.input_value(S["rot_len"]) == "Weekly"             # previous setting kept


# ================================================================== R20  ADMIN APPROVAL  (T3-28 to T3-39)
def draft_week(page, staff=20):
    """Precondition for most R20 tests: a Draft weekly roster for 1-7 Mar. Returns (names, roster URL)."""
    names = prepare(page, staff=staff)
    url = generate(page, "Weekly", D(1))
    return names, url


def test_t3_28_new_roster_is_draft_and_dashboard_shows_alert(admin):
    draft_week(admin)
    assert text(admin, S["status"]) == "Draft"
    admin.goto(BASE_URL + URL["dashboard"])
    assert visible(admin, S["draft_alert"])
    assert visible(admin, S["review_link"])


def test_t3_29_approve_publishes_and_staff_see_their_shifts(admin):
    draft_week(admin)
    assert number(admin, S["hard"]) == 0                           # Draft passes all checks
    approve(admin)
    assert text(admin, S["status"]) == "Published"
    published = {(d, s) for p, d, s in roster(admin) if p == STAFF_NAME}
    switch_user(admin, STAFF)
    assert my_shifts(admin, WEEK) == published                     # staff see exactly their own shifts


def test_t3_30_staff_cannot_see_draft_shifts(admin):
    draft_week(admin)
    switch_user(admin, STAFF)
    assert my_shifts(admin, WEEK) == set()


def test_t3_31_valid_edit_is_rechecked_and_kept(admin):
    draft_week(admin)
    rows = roster(admin)
    # Staff A: works Petang on 2 Mar and did NOT work Malam on 1 Mar (Malam ends 8am, Pagi starts 7am)
    staff_a = next(p for p, d, s in rows if d == D(2) and s == "Petang" and (p, D(1), "Malam") not in rows)
    edit(admin, "Remove", staff_a, D(2), "Petang")
    edit(admin, "Add", staff_a, D(2), "Pagi")
    after = roster(admin)
    assert (staff_a, D(2), "Pagi") in after and (staff_a, D(2), "Petang") not in after   # edit kept
    assert number(admin, S["hard"]) == 0


def test_t3_32_revalidate_updates_constraint_check(admin):
    draft_week(admin)
    assert number(admin, S["hard"]) == 0
    p, d, s = roster(admin)[0]
    other = next(x for x in sorted(SHIFTS) if x != s)
    edit(admin, "Add", p, d, other)                                # creates a double-booking
    admin.click(S["revalidate"])
    admin.wait_for_load_state("networkidle")
    assert number(admin, S["hard"]) >= 1                           # panel updated
    assert visible(admin, S["soft"])                               # soft warnings also shown


def test_t3_33_edit_on_approved_leave_is_flagged_and_blocked(admin):
    names = prepare(admin)
    staff_a = names[0]
    add_leave(admin, staff_a, D(3), D(3))
    url = generate(admin, "Weekly", D(1))
    edit(admin, "Add", staff_a, D(3), "Pagi")
    assert (staff_a, D(3), "Pagi") in broken_cells(admin)          # cell marked as rule broken
    assert RULE["leave"] in violations(admin)
    assert approve_blocked(admin)
    assert status_of(admin, url) == "Draft"


def test_t3_34_double_booking_edit_is_flagged_and_blocked(admin):
    names, url = draft_week(admin)
    staff_a = names[0]
    for p, d, s in roster(admin):                                  # clear Staff A's 2 Mar shift first
        if p == staff_a and d == D(2):
            edit(admin, "Remove", p, d, s)
    edit(admin, "Add", staff_a, D(2), "Pagi")
    edit(admin, "Add", staff_a, D(2), "Petang")
    assert RULE["double"] in violations(admin)
    assert approve_blocked(admin)
    assert status_of(admin, url) == "Draft"


def test_t3_35_three_edits_are_logged_with_time(admin):
    _, url = draft_week(admin)
    changed = roster(admin)[:3]
    for p, d, s in changed:
        edit(admin, "Remove", p, d, s)
    admin.goto(url + CHANGE_LOG_PATH)
    log = admin.locator(S["log_row"])
    entries = {(log.nth(i).get_attribute("data-staff"), log.nth(i).get_attribute("data-date")):
               log.nth(i).get_attribute("data-time") for i in range(log.count())}
    for p, d, _ in changed:
        assert entries.get((p, d.isoformat()))                     # logged, with a time


def test_t3_36_approve_without_edits_publishes_same_roster(admin):
    draft_week(admin)
    draft = sorted(roster(admin))
    approve(admin)
    assert text(admin, S["status"]) == "Published"
    assert sorted(roster(admin)) == draft


def test_t3_37_edit_then_undo_passes_and_publishes(admin):
    draft_week(admin)
    p, d, s = roster(admin)[0]
    edit(admin, "Remove", p, d, s)
    edit(admin, "Add", p, d, s)                                    # undo: back to the original
    assert number(admin, S["hard"]) == 0
    approve(admin)
    assert text(admin, S["status"]) == "Published"


def test_t3_38_staff_cannot_approve(admin):
    _, url = draft_week(admin)
    switch_user(admin, STAFF)
    admin.goto(url + APPROVE_PATH)                                 # approval URL typed directly
    assert not visible(admin, S["approve"], 1500)
    switch_user(admin, ADMIN)
    assert status_of(admin, url) == "Draft"


def test_t3_39_publish_request_without_approval_is_rejected(admin):  # TBC with team
    _, url = draft_week(admin)
    admin.goto(url + PUBLISH_PATH)                                 # skip the Approve step
    assert status_of(admin, url) == "Draft"
    switch_user(admin, STAFF)
    assert my_shifts(admin, WEEK) == set()


# ================================================================== R21  WORKING-HOUR LIMITS  (T3-40 to T3-48)
def test_t3_40_no_nurse_over_42_hours_in_a_week(admin):
    prepare(admin, staff=20, role="Nurse")
    set_hours_limit(admin, "Nurse", 42)
    generate(admin, "Weekly", D(1))
    assert max(hours_in(roster(admin), WEEK).values()) <= 42


def test_t3_41_no_nurse_over_42_hours_in_any_week_of_a_month(admin):
    prepare(admin, staff=50, role="Nurse")
    set_hours_limit(admin, "Nurse", 42)
    generate(admin, "Monthly", D(1))
    rows = roster(admin)
    for week in weeks(D(1), 4):                                    # 1-7, 8-14, 15-21, 22-28 Mar
        assert max(hours_in(rows, week).values()) <= 42


def test_t3_42_no_ed_medical_officer_over_42_hours(admin):
    prepare(admin, staff=20, role="ED Medical Officer", prefix="MO")
    set_hours_limit(admin, "ED Medical Officer", 42)
    generate(admin, "Weekly", D(1))
    assert max(hours_in(roster(admin), WEEK).values()) <= 42


def test_t3_43_changed_limit_of_40_hours_is_enforced(admin):
    prepare(admin, staff=20, role="Nurse")
    set_hours_limit(admin, "Nurse", 42)
    set_hours_limit(admin, "Nurse", 40)                            # changed from 42 to 40
    generate(admin, "Weekly", D(1))
    assert max(hours_in(roster(admin), WEEK).values()) <= 40


@pytest.mark.parametrize("role,count,period,limit", [
    ("Nurse", 20, "Weekly", 42),                 # roster from T3-40
    ("Nurse", 50, "Monthly", 42),                # roster from T3-41
    ("ED Medical Officer", 20, "Weekly", 42),    # roster from T3-42
    ("Nurse", 20, "Weekly", 40),                 # roster from T3-43
], ids=["T3-40", "T3-41", "T3-42", "T3-43"])
def test_t3_44_rule_checker_finds_no_hour_violations(admin, role, count, period, limit):
    prepare(admin, staff=count, role=role)
    set_hours_limit(admin, role, limit)
    generate(admin, period, D(1))
    assert RULE["hours"] not in violations(admin)


def test_t3_45_exactly_42_hours_is_not_flagged(admin):
    names, _ = draft_week(admin)
    nurse = names[0]
    for p, d, s in roster(admin):                                  # clear the nurse's week first
        if p == nurse:
            edit(admin, "Remove", p, d, s)
    for d in days(D(1), 6):                                        # six 7-hour Pagi shifts = 42 h
        edit(admin, "Add", nurse, d, "Pagi")
    assert RULE["hours"] not in violations(admin)


def test_t3_46_night_shift_crossing_midnight_is_counted_once(admin):
    names = prepare(admin, staff=50)
    generate(admin, "Monthly", D(1))
    nurse = names[0]
    for p, d, s in roster(admin):                                  # clear 7-8 Mar for the nurse
        if p == nurse and d in (D(7), D(8)):
            edit(admin, "Remove", p, d, s)
    edit(admin, "Add", nurse, D(7), "Malam")                       # 9pm 7 Mar -> 8am 8 Mar
    shown = shown_week_hours(admin)
    week1, week2 = shown[(nurse, D(1))], shown[(nurse, D(8))]
    total = hours_in(roster(admin), days(D(1), 14))[nurse]        # the nurse's real hours over 1-14 Mar
    assert week1 + week2 == total                                  # the 11 h are counted once, not twice
    assert week1 <= 42 and week2 <= 42


def test_t3_47_manual_edit_to_49_hours_is_flagged_and_blocked(admin):
    names, url = draft_week(admin)
    nurse = names[0]
    for p, d, s in roster(admin):
        if p == nurse:
            edit(admin, "Remove", p, d, s)
    for d in WEEK:                                                 # seven 7-hour Pagi shifts = 49 h
        edit(admin, "Add", nurse, d, "Pagi")
    assert RULE["hours"] in violations(admin)
    assert approve_blocked(admin)
    assert status_of(admin, url) == "Draft"


def test_t3_48_hours_limit_makes_roster_impossible(admin):
    # 7 nurses is enough people per day (6 needed), but the week needs 350 h and only 7 x 42 = 294 h exist.
    prepare(admin, staff=7, coverage=2, role="Nurse")
    set_hours_limit(admin, "Nurse", 42)
    generate(admin, "Weekly", D(1))
    assert visible(admin, S["gen_err"])
    assert "hour" in text(admin, S["gen_err"]).lower()             # names the blocking rule
    assert re.search(r"\d", text(admin, S["gen_err"]))            # states the shortfall (a number)
    assert roster(admin) == []                                     # limit was NOT broken to force a roster


# ================================================================== R22  GENERATION TIME  (T3-49 to T3-55)
@pytest.mark.parametrize("period", ["Weekly", "Monthly"], ids=["T3-49 weekly", "T3-50 monthly"])
def test_t3_49_50_fifty_staff_generated_within_90_seconds(admin, record_property, period):
    prepare(admin, staff=50)
    generate(admin, period, D(1))
    assert roster(admin)                                           # a roster was produced
    solve_time = number(admin, S["solve_time"])
    record_property(f"solve_time_{period}_s", solve_time)          # recorded in the test report
    assert solve_time <= TIME_LIMIT_S


@pytest.mark.parametrize("period", ["Weekly", "Monthly"], ids=["T3-49 roster", "T3-50 roster"])
def test_t3_51_fast_rosters_still_have_zero_violations(admin, period):
    prepare(admin, staff=50)
    generate(admin, period, D(1))
    assert number(admin, S["hard"]) == 0


def test_t3_52_same_seed_gives_same_roster(admin, record_property):
    prepare(admin, staff=50)
    set_rule(admin, "seed", 42)
    results = []
    for run in range(3):
        generate(admin, "Weekly", D(1))
        results.append(sorted(roster(admin)))
        record_property(f"solve_time_run{run + 1}_s", number(admin, S["solve_time"]))
    assert results[0] == results[1] == results[2]


def test_t3_53_qmc1_benchmark_within_90_seconds(admin):          # TBC: how QMC-1 is loaded
    load_benchmark(admin, "QMC-1")
    generate(admin, "Monthly", D(1))
    assert roster(admin)
    assert number(admin, S["solve_time"]) <= TIME_LIMIT_S
    assert number(admin, S["hard"]) == 0


def test_t3_54_eighty_staff_time_is_recorded(admin, record_property):
    prepare(admin, staff=80)
    generate(admin, "Monthly", D(1))
    record_property("solve_time_80_staff_s", number(admin, S["solve_time"]))   # reported, no pass/fail
    assert number(admin, S["hard"]) == 0


def test_t3_55_solver_stops_at_time_limit_without_saving_roster(admin):   # TBC: hard instance
    load_benchmark(admin, "hard-instance")
    started = time.monotonic()
    generate(admin, "Monthly", D(1))
    assert time.monotonic() - started <= TIME_LIMIT_S + 30         # stopped near 90 s (+30 s page overhead)
    assert visible(admin, S["gen_err"])                            # message names the blocking rules
    assert roster(admin) == []                                     # nothing partial or invalid saved


# ================================================================== EXTRA CASES  (T3-56 to T3-65)
# -------- R06
def test_t3_56_monthly_roster_starting_midweek(admin):
    names = prepare(admin, staff=50)
    generate(admin, "Monthly", D(3))                               # Wednesday 3 Mar 2027
    rows = roster(admin)
    month = days(D(3), 28)                                         # 3-30 Mar
    assert dates_in(rows) == set(month)
    assert no_rest_day(rows, names, month) == []                   # HK in every 7-day window


# -------- R07
def test_t3_57_changing_rotation_does_not_change_existing_draft(admin):
    add_staff(admin, 20, role="Nurse", prefix="Nurse")
    set_rule(admin, "coverage", 2)
    set_rotation(admin, "Nurse", "Weekly")
    url = generate(admin, role="Nurse", start=D(1))                # Draft for 1-7 Mar
    set_rotation(admin, "Nurse", "Monthly")
    admin.goto(url)
    assert dates_in(roster(admin)) == set(WEEK)                    # existing Draft unchanged
    generate(admin, role="Nurse", start=D(8))
    assert dates_in(roster(admin)) == set(days(D(8), 28))          # new rosters use 28 days


def test_t3_58_rotation_setting_is_saved_after_logout(admin):
    set_rotation(admin, "Doctor", "Monthly")
    switch_user(admin, ADMIN)                                      # log out and back in
    admin.goto(BASE_URL + URL["rotation"])
    admin.select_option(S["rot_role"], "Doctor")
    assert admin.input_value(S["rot_len"]) == "Monthly"


def test_t3_59_role_without_rotation_cannot_generate(admin):      # TBC with team
    admin.goto(BASE_URL + URL["roles"])
    admin.fill(S["new_role"], "Allied Health")
    admin.click(S["role_save"])
    add_staff(admin, 20, role="Allied Health", prefix="AHP")
    set_rule(admin, "coverage", 2)
    generate(admin, role="Allied Health", start=D(1))              # no rotation length set
    assert visible(admin, S["gen_err"])
    assert "rotation" in text(admin, S["gen_err"]).lower()        # asks admin to set rotation length first
    assert roster(admin) == []


# -------- R21
def test_t3_60_each_role_uses_its_own_hours_limit(admin):
    add_staff(admin, 20, role="Nurse", prefix="Nurse")
    add_staff(admin, 20, role="ICU Doctor", prefix="ICU")
    set_rule(admin, "coverage", 2)
    set_hours_limit(admin, "Nurse", 42)
    set_hours_limit(admin, "ICU Doctor", 48)                       # test value
    generate(admin, "Weekly", D(1), role="Nurse")
    assert max(hours_in(roster(admin), WEEK).values()) <= 42
    generate(admin, "Weekly", D(1), role="ICU Doctor")
    assert max(hours_in(roster(admin), WEEK).values()) <= 48


def test_t3_61_no_nurse_has_four_night_shifts(admin):
    prepare(admin, staff=20, role="Nurse")
    set_hours_limit(admin, "Nurse", 42)
    generate(admin, "Weekly", D(1))
    malam = Counter(p for p, _, s in roster(admin) if s == "Malam")
    assert all(n <= 3 for n in malam.values())                     # 4 x 11 h = 44 h > 42 h


@pytest.mark.parametrize("bad", ["0", "-5", ""], ids=["zero", "negative", "blank"])
def test_t3_62_invalid_hours_limit_is_rejected(admin, bad):
    set_hours_limit(admin, "Nurse", 42)
    set_hours_limit(admin, "Nurse", bad)
    assert visible(admin, S["rules_err"])                          # rejected with a message
    admin.goto(BASE_URL + URL["rules"])
    admin.select_option(S["limit_role"], "Nurse")
    assert admin.input_value(S["limit_hours"]) == "42"             # previous limit kept


# -------- R22
def test_t3_63_eighty_staff_weekly_time_is_recorded(admin, record_property):
    prepare(admin, staff=80)
    generate(admin, "Weekly", D(1))
    record_property("solve_time_80_staff_weekly_s", number(admin, S["solve_time"]))   # no pass/fail
    assert number(admin, S["hard"]) == 0


def test_t3_64_leave_does_not_push_generation_past_90_seconds(admin):
    names = prepare(admin, staff=50)
    for name in names[:10]:
        add_leave(admin, name, D(3), D(5))
    generate(admin, "Weekly", D(1))
    assert roster(admin)
    assert number(admin, S["solve_time"]) <= TIME_LIMIT_S
    assert number(admin, S["hard"]) == 0


def test_t3_65_shown_solve_time_is_not_more_than_measured_time(admin):
    prepare(admin, staff=50)
    started = time.monotonic()
    generate(admin, "Weekly", D(1))
    measured = time.monotonic() - started                          # click -> roster on screen
    assert roster(admin)
    assert number(admin, S["solve_time"]) <= measured
