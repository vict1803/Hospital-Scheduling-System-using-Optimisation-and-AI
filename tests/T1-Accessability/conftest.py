"""
Shared pytest fixtures for the Team 1 tests.

The application may not be implemented yet, so fixtures support Django's
built-in user model and also work when a project-specific user model is added
later. Missing routes / test-data modules are reported as "Not implemented"
rather than as obscure errors.
"""

import importlib
import os
import sys
from datetime import timedelta
from pathlib import Path

import django
import pytest
from django.conf import settings
from django.urls import Resolver404, resolve

from helpers import _as_date, _current_week_start, _rows_for_period, _rows_for_staff


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


def _configure_django():
    if settings.configured:
        django.setup()
        return

    settings_module = os.environ.get("DJANGO_SETTINGS_MODULE")
    if settings_module:
        django.setup()
        return

    try:
        importlib.import_module("webapp.settings")
    except ModuleNotFoundError as error:
        if error.name not in {"webapp", "webapp.settings"}:
            raise
        settings.configure(
            SECRET_KEY="test-only-key",
            ALLOWED_HOSTS=["testserver"],
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.auth",
                "django.contrib.contenttypes",
                "django.contrib.sessions",
            ],
            MIDDLEWARE=[
                "django.contrib.sessions.middleware.SessionMiddleware",
                "django.contrib.auth.middleware.AuthenticationMiddleware",
            ],
            ROOT_URLCONF="webapp.urls",
            DEFAULT_AUTO_FIELD="django.db.models.AutoField",
        )
    else:
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "webapp.settings")

    django.setup()


_configure_django()


def _create_user(django_user_model, *, username, password, role, **extra):
    field_names = {field.name for field in django_user_model._meta.get_fields()}
    kwargs = dict(extra)

    if "role" in field_names:
        kwargs["role"] = role
    if "user_role" in field_names:
        kwargs["user_role"] = role
    if "is_staff" in field_names:
        kwargs.setdefault("is_staff", role == "admin")
    if "is_superuser" in field_names:
        kwargs.setdefault("is_superuser", role == "admin")

    return django_user_model.objects.create_user(
        username=username,
        password=password,
        **kwargs,
    )


@pytest.fixture
def client(db):
    """Provide a test client that reports missing routes as unimplemented."""
    from django.test import Client as DjangoClient

    class GuardedClient(DjangoClient):
        def request(self, **request):
            path = request.get("PATH_INFO", "/")
            try:
                resolve(path)
            except (Resolver404, ModuleNotFoundError):
                pytest.fail(f"Not implemented: no route for [{path}]", pytrace=False)
            return super().request(**request)

    return GuardedClient()


@pytest.fixture
def admin_user(db, django_user_model):
    """Create a test administrator."""
    return _create_user(
        django_user_model,
        username="test_admin",
        password="TestPassword123!",
        role="admin",
    )


@pytest.fixture
def staff_user(db, django_user_model):
    """Create a test staff account."""
    return _create_user(
        django_user_model,
        username="test_staff",
        password="TestPassword123!",
        role="staff",
    )


@pytest.fixture
def another_staff_user(db, django_user_model):
    """Create a second staff account for access-isolation tests."""
    return _create_user(
        django_user_model,
        username="test_staff_other",
        password="TestPassword123!",
        role="staff",
    )


@pytest.fixture
def users(admin_user, staff_user):
    """Provide the account credentials expected by the role-based tests."""
    return {
        "admin": (admin_user.username, "TestPassword123!"),
        "staff": (staff_user.username, "TestPassword123!"),
    }


@pytest.fixture
def login(client, users):
    """Return a function that submits credentials for the requested role."""
    def _login(role):
        username, password = users[role]
        return client.post(
            "/login/",
            {"username": username, "password": password},
        )

    return _login


@pytest.fixture
def authenticated_admin(client, admin_user):
    client.force_login(admin_user)
    return client


@pytest.fixture
def authenticated_staff(client, staff_user):
    client.force_login(staff_user)
    return client


REQUIRED_TEST_DATA_KEYS = {
    "schedule_rows",
    "ward_ids",
    "empty_ward_id",
    "week_start",
    "month_start",
    "period_without_roster",
}


@pytest.fixture
def dashboard_test_data_factory(db, staff_user, another_staff_user):
    """
    Return a function that seeds the roster and returns the expected data.

    Calls webapp.testing.create_dashboard_test_data(row_count, staff_users),
    which the application team provides (contract in README section 5).
    The result is validated here so a faulty factory fails loudly, with a
    clear message, instead of producing confusing assertion errors later.
    """
    def _factory(row_count=6):
        try:
            from webapp.testing import create_dashboard_test_data
        except ModuleNotFoundError as error:
            if error.name not in {"webapp", "webapp.testing"}:
                raise
            pytest.fail(
                "Not implemented: webapp.testing.create_dashboard_test_data",
                pytrace=False,
            )

        data = create_dashboard_test_data(
            row_count=row_count,
            staff_users=[staff_user, another_staff_user],
        )

        assert isinstance(data, dict), "Factory must return a dict."
        missing = REQUIRED_TEST_DATA_KEYS - set(data)
        assert not missing, f"Factory result is missing keys: {sorted(missing)}"
        assert len(data["schedule_rows"]) >= row_count, (
            "Factory must seed at least row_count schedule rows."
        )
        assert len(data["ward_ids"]) >= 2, "Factory must provide at least 2 wards."
        assert data["empty_ward_id"] not in data["ward_ids"], (
            "empty_ward_id must have no schedule rows."
        )
        # Coverage the staff-schedule and filter tests rely on.
        current_week = _current_week_start()
        for staff in (staff_user, another_staff_user):
            staff_rows = _rows_for_staff(data["schedule_rows"], staff.pk)
            for offset in (-7, 0, 7):
                week = current_week + timedelta(days=offset)
                assert _rows_for_period(staff_rows, week, "week"), (
                    f"Factory must seed >=1 shift for {staff.username} in the week "
                    f"starting {week} (previous, current and next week required)."
                )
        assert _as_date(data["week_start"]) == current_week, (
            "week_start must be the Monday of the current week."
        )
        return data

    return _factory


@pytest.fixture(autouse=True)
def _fast_password_hasher(settings):
    """Use a fast hasher so creating test users does not slow every test down."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]