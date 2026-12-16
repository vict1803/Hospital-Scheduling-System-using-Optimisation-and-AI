"""
Shared pytest fixtures for the Team 1 accessibility tests.

The application is not implemented yet, so fixtures support Django's built-in
user model and also work when a project-specific user model is added later.
"""

import importlib
import os
import sys
from pathlib import Path

import django
import pytest
from django.conf import settings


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
    except (ImportError, ModuleNotFoundError):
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

    user = django_user_model.objects.create_user(
        username=username,
        password=password,
        **kwargs,
    )

    if hasattr(user, "get_user_permissions") and role == "admin":
        update_fields = []
        if "is_staff" in field_names:
            user.is_staff = True
            update_fields.append("is_staff")
        if "is_superuser" in field_names:
            user.is_superuser = True
            update_fields.append("is_superuser")
        if update_fields:
            user.save(update_fields=update_fields)

    return user


@pytest.fixture
def client(db):
    """Provide Django's test client for HTTP request tests."""
    from django.test import Client

    return Client()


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
def authenticated_admin(client, admin_user):
    client.force_login(admin_user)
    return client


@pytest.fixture
def authenticated_staff(client, staff_user):
    client.force_login(staff_user)
    return client


@pytest.fixture
def test_schedules(db):
    """Create a predictable set of schedule records for test cases."""
    try:
        from webapp.testing import create_dashboard_test_data
    except (ImportError, ModuleNotFoundError):
        pytest.fail(
            "test_schedules requires webapp.testing.create_dashboard_test_data.",
            pytrace=False,
        )

    schedules = create_dashboard_test_data(row_count=6)
    if schedules is None:
        pytest.fail("create_dashboard_test_data returned no schedule data.", pytrace=False)
    if isinstance(schedules, (list, tuple)) and not schedules:
        pytest.fail("create_dashboard_test_data returned an empty schedule list.", pytrace=False)
    return schedules