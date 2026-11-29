"""Adapter between the Team 4 tests and the real engine.

Tests only import from this file. To run them against the project:
  1. Fill in the functions in the "PROJECT" block below (each one is a thin wrapper).
  2. Run:  pytest tests/test_team4.py -v
Any function still raising NotImplementedError makes its tests SKIP (not fail),
so you can wire the engine one function at a time.

To check the tests themselves (no project code needed):
  T4_ENGINE=reference pytest tests/test_team4.py -v

Data shapes (keep these, wrap your engine's types to match):
  staff   = [{"id": "N01", "role": "nurse", "ward": "A", "skills": {"icu"}}, ...]
  roster  = {(staff_id, day_index): (shift_name, ward)}     day 0 = Mon 1 Mar 2027
  leave   = {staff_id: {day_index, ...}}
  result  = object with: status ("OK" | "INFEASIBLE" | "TIMEOUT"), roster (dict), message (str),
            solve_seconds (float), changes [(staff, day, old_shift, new_shift)],
            publication ("NONE" | "DRAFT" | "LIVE"), needs_review (bool)
"""
import os
from pathlib import Path

MODE = os.environ.get("T4_ENGINE", "project")

# Folder scanned by the R23 hard-coded-values test (T4-31).
SRC_DIR = Path(os.environ.get("T4_SRC_DIR", Path(__file__).resolve().parents[1] / "src" / "roster_engine"))

if MODE == "reference":
    from .. import reference_engine as _ref
    ConfigError = _ref.ConfigError
    load_config = _ref.load_config
    generate_roster = _ref.generate_roster
    repair_roster = _ref.repair_roster
    check_roster = _ref.check_roster
    find_shortages = _ref.find_shortages
    flag_workload = _ref.flag_workload
    propose_reassignment = _ref.propose_reassignment
    apply_proposals = _ref.apply_proposals
    get_audit_log = _ref.get_audit_log
    load_qmc1 = _ref.load_qmc1
    SRC_FILES = [Path(_ref.__file__)]
else:
    # ===================== PROJECT: wire these to src/ =====================
    class ConfigError(ValueError):
        """Replace with (or alias to) the engine's config-validation exception."""

    def load_config(cfg_dict):
        """Validate a config dict. Must raise ConfigError naming the bad/missing field."""
        raise NotImplementedError

    def generate_roster(staff, cfg, days, leave=None, seed=0, time_limit=90):
        """Full generation (R05/R06). Return a result object (see module docstring)."""
        raise NotImplementedError

    def repair_roster(published, staff, cfg, days, leave_events, existing_leave=None, urgent=False,
                      entered_by="admin", time_limit=60, seed=0, allow_cross_ward=False):
        """Repair after emergency leave (R26).
        leave_events = [{"staff": "N03", "start": 2, "end": 4}]  (day indexes, inclusive)
        Must raise ValueError for no staff / end before start. Must not mutate `published`."""
        raise NotImplementedError

    def check_roster(roster, staff, cfg, leave=None, days=None, skip=()):
        """The independent rule checker. Return a list of violations (empty = clean).
        `skip` is a tuple of rule names to ignore, e.g. ("coverage",)."""
        raise NotImplementedError

    def find_shortages(roster, staff, cfg, days):
        """Return [{"ward","day","shift","needed"}] for shifts below the ward's minimum coverage."""
        raise NotImplementedError

    def flag_workload(roster, staff, cfg, leave=None, days=7):
        """R11. Return [{"staff","week","flag": "overloaded"|"underworked","hours"}] using
        cfg["thresholds"] (overloaded_above, underworked_below). Staff on approved leave in a
        week must not be flagged underworked for that week."""
        raise NotImplementedError

    def propose_reassignment(roster, staff, cfg, shortages, leave=None):
        """R13. Return an object with .proposals [{"staff","from_ward","to_ward","day","shift"}]
        and .unresolved [{"ward","day","shift","needed"}]. Must not change `roster`."""
        raise NotImplementedError

    def apply_proposals(roster, proposals):
        """Return a NEW roster with the accepted proposals applied."""
        raise NotImplementedError

    def get_audit_log():
        """Return the audit entries; each has entered_by, time, leave, changes."""
        raise NotImplementedError

    def load_qmc1():
        """Return (cfg, staff, days) for the QMC-1 benchmark (19 nurses, 28 days)."""
        raise NotImplementedError

    SRC_FILES = sorted(SRC_DIR.rglob("*.py")) if SRC_DIR.exists() else []
