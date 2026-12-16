# T1 – Accessibility Testing

## 1. Overview

This folder contains the automated test cases for Team 1 (T1), covering four requirements from the Requirements Traceability Matrix (RTM).

Each requirement is organised into an individual Python test file to improve maintainability, readability and traceability.

| Requirement | Description | Test File | Test Cases |
|------------|-------------|-----------|------------|
| R01 | Secure Role-Based Login | `test_t1_r01_role_based_login.py` | 23 |
| R02 | Admin Dashboard – Overall Staff Schedules | `test_t1_r02_admin_dashboard.py` | 20 |
| R03 | Individual Staff Schedule | `test_t1_r03_staff_schedule.py` | 19 |
| R16 | Graphs and Interactive Dashboards | `test_t1_r16_interactive_dashboard.py` | 23 |
| **Total** | **4 test files** |  | **85** |

---

## 2. Folder Structure

```text
T1/
├── README.md
├── conftest.py
├── helpers.py
├── test_t1_r01_role_based_login.py
├── test_t1_r02_admin_dashboard.py
├── test_t1_r03_staff_schedule.py
└── test_t1_r16_interactive_dashboard.py
```

### File Responsibilities

| File | Responsibility |
|--------|----------------|
| `README.md` | Documents the testing structure, conventions and execution instructions. |
| `conftest.py` | Defines shared pytest fixtures and test environment setup. |
| `helpers.py` | Contains reusable helper functions for test data preparation and validation. |
| `test_t1_r01_role_based_login.py` | Tests authentication, login, logout and role-based access control. |
| `test_t1_r02_admin_dashboard.py` | Tests the admin dashboard and overall staff schedule display. |
| `test_t1_r03_staff_schedule.py` | Tests individual staff schedule visibility and access restrictions. |
| `test_t1_r16_interactive_dashboard.py` | Tests dashboard graphs, chart data and interactive functionality. |

---

## 3. Shared Test Utilities

### 3.1 `conftest.py` – Pytest Fixtures

`conftest.py` contains shared pytest fixtures that provide reusable test objects and setup procedures.

Fixtures are automatically discovered by pytest and can be requested by test functions through their parameters.


| Fixture | Purpose |
|----------|----------|
| `client` | Provides a Django test client for sending HTTP requests. Use Django's built-in fixture where available. |
| `admin_user` | Creates a test user with administrator privileges. |
| `staff_user` | Creates a test user with staff privileges. |
| `another_staff_user` | Creates another staff account for access isolation tests. |
| `authenticated_admin` | Provides a test client authenticated as an administrator. |
| `authenticated_staff` | Provides a test client authenticated as a staff member. |
| `test_schedules` | Creates a predictable set of schedule records for testing. |


#### Guidelines

1. Use fixtures for objects or setup procedures shared across multiple test cases.
2. Use function-scoped fixtures by default to isolate test cases.
3. Use the test database rather than actual production data.
4. Avoid creating unnecessary dependencies between fixtures.
5. Keep test data predictable and independent.

---

### 3.2 `helpers.py` – Reusable Helper Functions

`helpers.py` contains reusable utility functions that support test execution and assertions.

Unlike fixtures, helper functions are explicitly called by test cases.

| Helper | Purpose |
|---------|---------|
| `_normalized_rows()` | Normalises schedule records to allow consistent comparisons. |
| `_create_test_schedule()` | Creates schedule records using the application's models. |
| `_get_schedule_rows()` | Extracts schedule records from a response. |
| `_get_chart_data()` | Extracts chart data from a dashboard response. |
| `_assert_forbidden()` | Checks whether a response indicates access is denied. |
| `_staff_rows_for_week()` | Filters schedule records belonging to a specified week. |


#### Guidelines

1. Use helpers for repetitive operations across test cases.
2. Keep each helper focused on one responsibility.
3. Avoid duplicating application business logic.
4. Do not implement application features inside test helpers.
5. Keep requirement-specific assertions inside their respective test files unless they are genuinely reusable.

---

## 4. Test Case Naming Convention

All test files and test functions should follow a consistent naming convention.

### Test File

```text
test_<team>_<requirement>_<feature>.py
```

### Test Function

```text
test_<rtm_id>_<description>
```

Each test case should retain its original RTM test ID (`T1-01` to `T1-85`) to maintain traceability.

---

## 5. Writing and Maintaining Test Cases

Follow these principles when implementing or modifying test cases:

1. **RTM traceability**  
   Every test case must correspond to an existing RTM scenario.

2. **Independent execution**  
   Tests should not depend on the execution order of other tests.

3. **Deterministic test data**  
   Create explicit test data rather than relying on existing database records.

4. **Clear assertions**  
   Each test should verify the expected behaviour specified in the RTM.

5. **Reusable setup**  
   Use fixtures and helpers instead of duplicating common setup procedures.

6. **No application implementation**  
   Tests should verify application behaviour, not implement the features being tested.

7. **Meaningful test names**  
   Test names should describe the behaviour being verified.

---

## 6. Running the Tests

Run commands from the project root directory.

### Run All T1 Tests

```bash
pytest tests/T1/ -v
```

### Run Tests for an Individual Requirement

```bash
pytest tests/T1/test_t1_r01_role_based_login.py -v

pytest tests/T1/test_t1_r02_admin_dashboard.py -v

pytest tests/T1/test_t1_r03_staff_schedule.py -v

pytest tests/T1/test_t1_r16_interactive_dashboard.py -v
```

### Run a Specific RTM Test Case

```bash
pytest tests/T1/test_t1_r01_role_based_login.py -k "t1_01" -v
```

### Generate a Test Summary

```bash
pytest tests/T1/ -v --tb=short
```

---

## 7. Understanding Test Results

| Result | Meaning |
|----------|----------|
| PASSED | The test executed and all assertions passed. |
| FAILED | The test executed, but one or more assertions failed. |
| ERROR | An error occurred during test setup or execution. |
| SKIPPED | The test was intentionally skipped. |
| XFAILED | The test failed as expected under a declared expected-failure condition. |
| XPASSED | A test marked as expected to fail unexpectedly passed. |

### Important

Since test cases may be developed before the corresponding application features, some failures are expected.

Before classifying a test as an application defect, determine whether the failure is caused by:

1. Missing application functionality.
2. Incorrect test configuration or fixtures.
3. Missing dependencies or database setup.
4. Incorrect assumptions about the application's expected behaviour.
5. An actual application defect.

A test should only be marked as passed after it has been executed successfully against the implemented application.

---

## 8. Scope and Limitations

These tests primarily cover backend functionality and server responses through Django's test client.

Browser-level interactions, such as:

- Clicking buttons
- Pressing Enter
- Hovering over charts
- Switching chart views
- Checking visual layouts

may require additional frontend automation using Playwright or Selenium.

Passing backend tests alone does not establish that all frontend interactions and visual requirements have been satisfied.