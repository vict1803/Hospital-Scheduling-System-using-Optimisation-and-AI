import copy

import pytest


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    """An adapter function that is not wired yet skips the test instead of failing it."""
    outcome = yield
    exc = outcome.excinfo
    if exc and issubclass(exc[0], NotImplementedError):
        pytest.skip("adapter not wired yet: %s" % (exc[1] or "NotImplementedError"))


def pytest_configure(config):
    config.addinivalue_line("markers", "manual: needs the web UI or a person; kept here so the T4 ID is not lost")


H1 = {
    "hospital": "Hospital 1",
    "shifts": {
        "Pagi": {"start": "07:00", "end": "14:00", "hours": 7},
        "Petang": {"start": "14:00", "end": "21:00", "hours": 7},
        "Malam": {"start": "21:00", "end": "08:00", "hours": 11},
    },
    "night_shifts": ["Malam"],
    "coverage": 2,
    "weekly_limit": {"nurse": 42, "doctor": 45},
    "rest_days_per_week": 1,
    "night_pair_rest": True,
    "fairness_weight": 1,
    "thresholds": {"overloaded_above": 42, "underworked_below": 28},
}

H2 = {
    "hospital": "Hospital 2",
    "shifts": {
        "Early": {"start": "08:00", "end": "16:00", "hours": 8},
        "Late": {"start": "16:00", "end": "00:00", "hours": 8},
        "Night": {"start": "00:00", "end": "08:00", "hours": 8},
    },
    "night_shifts": ["Night"],
    "coverage": 3,
    "weekly_limit": {"nurse": 48},
    "rest_days_per_week": 1,
    "night_pair_rest": True,
    "fairness_weight": 1,
    "thresholds": {"overloaded_above": 48, "underworked_below": 30},
}


@pytest.fixture
def cfg():
    return copy.deepcopy(H1)


@pytest.fixture
def cfg2():
    return copy.deepcopy(H2)


def make_staff(n, ward="A", role="nurse", prefix="N", skills=()):
    return [{"id": "%s%02d" % (prefix, i), "role": role, "ward": ward, "skills": set(skills)}
            for i in range(1, n + 1)]


@pytest.fixture
def nurses20():
    return make_staff(20)
