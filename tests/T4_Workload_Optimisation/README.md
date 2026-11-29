# Team 4 Tests: Workload Optimisation and Conflict Management

Owner: Chathya Attanayake (PDS15, FIT3163)
Requirements covered: **R11, R12, R13, R23, R24, R26**
Test IDs: **T4-01 to T4-66**, listed in the `T4 - Workload Optimisation` tab of the RTM workbook.

These tests check the roster engine directly (no browser). The engine is called through one adapter file, so the tests
do not depend on how `src/` is organised.

## What is tested

| Req | What it must do | Tests | File |
| --- | --- | --- | --- |
| R11 | Flag overloaded and underworked staff using KPI thresholds | T4-01 to 12 | `test_t4_r11_workload_flags.py` |
| R12 | Distribute duties more evenly than a manual roster | T4-13 to 20 | `test_t4_r12_fairness.py` |
| R13 | Reassign underworked staff to a short-staffed ward | T4-21 to 30 | `test_t4_r13_reassignment.py` |
| R23 | Keep rules and thresholds in config, not code | T4-31 to 40 | `test_t4_r23_config.py` |
| R24 | Run the same engine on a second hospital config | T4-41 to 48 | `test_t4_r24_second_hospital.py` |
| R26 | Repair a published roster after emergency leave with minimal changes | T4-49 to 66 | `test_t4_r26_repair.py` |

Test names carry the sheet ID, e.g. `test_T4_26_proposal_needs_admin_decision`, so `pytest -k T4_26` finds one case.
Four cases need the web UI or a person (T4-12, 37, 48, 62). They are kept as skipped `manual` tests so no ID is lost.

## Files

```
tests/
  conftest.py         Hospital 1 and Hospital 2 configs, make_staff()
  team4_adapter.py    the only file that calls src/ (wire it here)
  team4_helpers.py    shared helpers: roster builder, hours, SD, manual baseline
  test_t4_r*.py       the tests, one file per requirement
```

## Setup and run

```bash
pip install pytest
pytest tests/test_t4_*.py -v              # everything
pytest tests/test_t4_r26_repair.py -v     # one requirement
pytest -k "T4_26 or T4_27"                # specific cases
```

### Wiring the engine (first-time setup)

Open `tests/team4_adapter.py` and fill in the functions in the `PROJECT` block. Each is a thin wrapper:

| Function | Used for |
| --- | --- |
| `generate_roster(staff, cfg, days, leave, seed, time_limit)` | R12, R23, R24 |
| `repair_roster(published, staff, cfg, days, leave_events, ...)` | R26 |
| `check_roster(roster, staff, cfg, leave, days, skip)` | independent rule checker, all areas |
| `find_shortages(roster, staff, cfg, days)` | R13, R26 |
| `flag_workload(roster, staff, cfg, leave, days)` | R11 |
| `propose_reassignment(...)`, `apply_proposals(...)` | R13 |
| `load_config(cfg)`, `ConfigError` | R23, R24 |
| `get_audit_log()` | R26 |
| `load_qmc1()` | R24, R26 timing |

Data shapes (the docstrings in the adapter have the detail):

- `staff = [{"id", "role", "ward", "skills"}]`
- `roster = {(staff_id, day_index): (shift, ward)}`, with day 0 = Mon 1 Mar 2027
- `leave = {staff_id: {day_index, ...}}`

A function that is not wired yet makes its tests **skip**, not fail, so you can wire the engine one function at a time.

## Test data and assumptions (confirm with the team)

- Shifts: Pagi 7 h, Petang 7 h, Malam 11 h. Coverage 2 staff per shift unless a test says otherwise.
- Weekly limit: nurses 42 h (report Table 4.2). Test values used for other roles: doctors 45 h; Hospital 2 nurses 48 h.
- R11 thresholds (**assumed**): overloaded above 42 h a week, underworked below 28 h a week. They are config values, so the boundary tests change with them.
- R12 baseline: a hand-style roster built by `manual_roster()` in `team4_helpers.py`. Replace it with a real manual roster once one is agreed.
- QMC-1 (19 nurses, 28 days): `load_qmc1()` must load the real benchmark for the timing tests (T4-45, T4-58). Targets are generation at most 90 s and repair at most 60 s (report Table 4.4).
- T4-31 scans `src/roster_engine` (override with `T4_SRC_DIR`) for hard-coded values such as 42, shift times and shift names. Review each hit, because some may be legitimate defaults.
- T4-60 skips when the solver finishes inside its time limit. Use a harder instance to force a timeout.

## Open questions

1. Final KPI thresholds for overloaded and underworked staff (R11).
2. Who supplies the manual baseline roster for R12.
3. Whether cross-ward reassignment (R13, medium priority) is in this sprint. If not, mark T4-21 to 30 as out of scope.
4. What the Hospital 2 config contains (R24).

## Status

| | |
| --- | --- |
| Written | 66 test IDs (62 automated, 4 manual) |
| Run against the real engine | not yet |
| Checked against a stand-in engine | yes (all automated tests passed) |

Update the Status column in the RTM workbook after each run.

## Related tests

Some of Team 3's tests overlap with these: T3-43 and T4-32 (weekly limit 42 to 40), T3-60 and T4-33 (per-role limits),
T3-62 and T4-38 (invalid limit values). Team 3's tests drive the web UI with Playwright; these test the engine directly.