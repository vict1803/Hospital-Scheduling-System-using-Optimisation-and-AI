# T1 - Accessibility Testing

## 1. Overview

This folder contains the automated test cases for Team 1 (T1), covering four requirements from the Requirements Traceability Matrix (RTM).

Each requirement is organised into an individual Python test file to improve maintainability, readability and traceability.

| Requirement | Description | Test File | Test Cases |
|------------|-------------|-----------|------------|
| R01 | Secure Role-Based Login | `test_t1_r01_role_based_login.py` | 23 (T1-01 to T1-23) |
| R02 | Admin Dashboard - Overall Staff Schedules | `test_t1_r02_admin_dashboard.py` | 20 (T1-24 to T1-43) |
| R03 | Individual Staff Schedule | `test_t1_r03_staff_schedule.py` | 19 (T1-44 to T1-62) |
| R16 | Graphs and Interactive Dashboards | `test_t1_r16_interactive_dashboard.py` | 23 (T1-63 to T1-85) |
| **Total** | **4 test files** |  | **85** |

---

## 2. Folder Structure

```text
tests/T1/
|--- README.md
|--- conftest.py
|--- helpers.py
|--- test_t1_r01_role_based_login.py
|--- test_t1_r02_admin_dashboard.py
|--- test_t1_r03_staff_schedule.py
|--- test_t1_r16_interactive_dashboard.py
```

Test files never import from each other. Everything shared lives in `conftest.py` (fixtures) or `helpers.py` (constants and functions).

### File Responsibilities

| File | Responsibility |
|--------|----------------|
| `README.md` | Documents the testing structure, conventions and execution instructions. |
| `conftest.py` | Defines shared pytest fixtures and test environment setup. |
| `helpers.py` | Holds the URL contract, row-field contracts and reusable helper functions. |
| `test_t1_r01_role_based_login.py` | Tests authentication, login, logout and role-based access control. |
| `test_t1_r02_admin_dashboard.py` | Tests the admin dashboard and overall staff schedule display. |
| `test_t1_r03_staff_schedule.py` | Tests individual staff schedule visibility and access restrictions. |
| `test_t1_r16_interactive_dashboard.py` | Tests dashboard graphs, chart data and interactive functionality. |

---

## 3. Setup

Install: `pytest`, `pytest-django` and `Django`.

Add a `pytest.ini` at the project root once the application exists:

```ini
[pytest]
DJANGO_SETTINGS_MODULE = webapp.settings
pythonpath = src
```

Before `webapp` exists, `conftest.py` falls back to a minimal in-memory Django configuration, so the suite still runs and reports **"Not implemented"** instead of crashing.

---

## 4. Shared Test Utilities

### 4.1 `conftest.py` - Pytest Fixtures

| Fixture | Purpose |
|----------|----------|
| `client` | Django test client, overridden so a missing route fails with "Not implemented: no route for [path]". |
| `admin_user` | Test user with administrator privileges. |
| `staff_user` | Test user with staff privileges (the account used by `login("staff")`). |
| `another_staff_user` | Second staff account for access-isolation tests. |
| `users` / `login` | Credentials per role, and a function that submits the login form for a role. |
| `authenticated_admin` / `authenticated_staff` | Clients already logged in via `force_login`. |
| `dashboard_test_data_factory` | Returns a function that seeds the roster (via `webapp.testing`) and returns the expected data. Validates the result (see section 5). |
| `_fast_password_hasher` (autouse) | Uses a fast hasher so test users are cheap to create. |

Guidelines: function-scoped fixtures, test database only, predictable independent data, no needless fixture dependencies.

### 4.2 `helpers.py` - Constants and Helper Functions

| Name | Purpose |
|---------|---------|
| `LOGIN_URL`, `LOGOUT_URL`, `ADMIN_DASHBOARD_URL`, `STAFF_SCHEDULE_URL`, `ADMIN_ACTION_URL`, `SESSION_KEY` | The URL contract. Change a URL here once and record it in the RTM. |
| `ADMIN_ROW_FIELDS`, `STAFF_ROW_FIELDS`, `CHART_ROW_FIELDS` | Required keys of each response row type. |
| `_login_admin()` | Logs in as admin and asserts the redirect. |
| `get_form()` | Returns the login form from a response, with clear assertion messages. |
| `_get_schedule_rows()` / `_get_chart_data()` | Extract and validate `schedule_rows` / `chart_data` from a response. |
| `_as_date()`, `_current_week_start()` | Date utilities (Monday-based weeks). |
| `_rows_for_period()`, `_rows_for_ward()`, `_rows_for_staff()`, `_staff_rows_for_week()` | Independently compute the *expected* rows from the seeded data. |
| `_normalized_rows()`, `_normalized_staff_rows()` | Order-independent comparison of admin / staff rows. |
| `_assert_forbidden()`, `_assert_login_required()` | Access-control assertions. |
| `_create_test_schedule()` | Creates one schedule record through the application's model (used by T1-62). |

Guidelines: keep each helper to one responsibility, do not duplicate application logic, keep requirement-specific assertions in their own test file.

---

## 5. Test-Data Contract (`webapp.testing`)

The application team must provide:

```python
def create_dashboard_test_data(row_count=6, staff_users=None) -> dict
```

It creates schedule records in the test database, assigning them to `staff_users` (a list of two user objects supplied by the fixture), and returns a dict with:

| Key | Meaning |
|-----|---------|
| `schedule_rows` | List of dicts with `staff_id`, `ward_id`, `shift_date`, `shift_name`, `start_time`, `end_time`. At least `row_count` rows. |
| `ward_ids` | At least two ward ids that have rows. |
| `empty_ward_id` | A ward id with no rows. |
| `week_start` | Monday of the **current** week. |
| `month_start` | First day of the current month. |
| `period_without_roster` | ISO date of a week with no rows (e.g. 52 weeks ahead). |

Required coverage: **each** staff user needs at least one shift in the previous, current and next week, and no rows may exist 52 weeks ahead. The fixture checks this and fails with a clear message if it is not met.

Other behaviour the tests assume:

- The default admin dashboard view returns **all** rows (no implicit period filter).
- `chart_data` rows contain `ward_id`, `period_start`, `shift_count`. `period_start` must lie inside the requested period, so use day-level buckets, or clip weekly buckets to the month, or the month filter test (T1-68) will fail.
- The staff schedule ignores any `staff_id` parameter and only returns the logged-in user's rows.
- Invalid period values return 400 or an empty list.
- Views that render forms must use `data=request.POST if request.method == "POST" else None`. An empty POST dict is falsy, which makes Django treat the form as unbound and produces no required-field errors (T1-12).

---

## 6. Test Case Naming Convention

Test file: `test_<team>_<requirement>_<feature>.py`

Test function: `test_<team>_<requirement>_<rtm number>_<description>`, e.g. `test_t1_r03_47_staff_with_no_assigned_shifts_sees_empty_state`.

The RTM number (01 to 85) is global across the four files, so it is also the T1-nn ID.

---

## 7. Writing and Maintaining Test Cases

1. **RTM traceability**: every test corresponds to an existing RTM scenario.
2. **Independent execution**: no test relies on another test or another test file.
3. **Deterministic data**: seed explicitly with `dashboard_test_data_factory`; do not rely on existing records.
4. **Seed what you assert**: a test that asserts non-empty rows must seed them; a test for an empty state must not. Isolation tests must give the *other* user data, otherwise a leak is undetectable.
5. **Log in before requesting protected pages** (including follow-up `client.get` calls).
6. **Clear assertions**: verify the behaviour specified in the RTM.
7. **No application implementation** inside tests or helpers.

---

## 8. Running the Tests

Run commands from the project root directory.

```bash
# All T1 tests
pytest tests/T1/ -v

# One requirement
pytest tests/T1/test_t1_r01_role_based_login.py -v

# One RTM test case (e.g. T1-01)
pytest tests/T1/ -k "t1_r01_01" -v

# One requirement's tests by number range, e.g. all R03 tests
pytest tests/T1/ -k "t1_r03" -v

# Short summary
pytest tests/T1/ -v --tb=short
```

---

## 9. Understanding Test Results

| Result | Meaning |
|----------|----------|
| PASSED | The test executed and all assertions passed. |
| FAILED | The test executed, but one or more assertions failed (or the feature is "Not implemented"). |
| ERROR | A fixture failed during setup. Tests that use `dashboard_test_data_factory` / `seeded` show ERROR with "Not implemented: webapp.testing..." until the test-data module exists. |
| SKIPPED / XFAILED / XPASSED | Intentionally skipped, or expected-failure outcomes. |

Since test cases are developed before the application, failures are expected early on. Before classifying a failure as an application defect, check whether it is caused by:

1. Missing application functionality ("Not implemented" messages).
2. Incorrect test configuration or fixtures.
3. Missing dependencies or database setup.
4. Incorrect assumptions about expected behaviour.
5. An actual application defect.

A test should only be marked as passed after it has run successfully against the implemented application.

---

## 10. Scope and Limitations

These tests cover backend behaviour and rendered server responses through Django's test client. Browser-level behaviour needs Playwright or Selenium:

- Clicking buttons, pressing Enter (T1-08/T1-09 only verify the POST that results)
- Hovering over charts and switching chart views (T1-71, T1-72 check data and markup only)
- Race conditions from rapid UI clicks (T1-38, T1-77 test sequential requests)
- Visual layout, including the large-volume scenarios (T1-37, T1-78)

T1-79 uses malformed filter values to stand in for "incomplete" chart data; a record-level version needs the real schema.

Passing backend tests alone does not establish that all frontend interactions and visual requirements have been satisfied.