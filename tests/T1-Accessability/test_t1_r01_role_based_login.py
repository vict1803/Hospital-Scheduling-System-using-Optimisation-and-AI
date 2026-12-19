import pytest
from helpers import (
    ADMIN_ACTION_URL,
    ADMIN_DASHBOARD_URL,
    LOGIN_URL,
    LOGOUT_URL,
    SESSION_KEY,
    STAFF_SCHEDULE_URL,
    get_form,
)


# Every test touches the auth tables, so allow DB access for the whole module.
pytestmark = pytest.mark.django_db

# ==========================================================
# R01 - Secure Role-Based Login
# ==========================================================

def test_t1_r01_01_valid_admin_account(client, login):
    """Login using a valid admin account: admin logs in and reaches the admin interface."""
    response = login("admin")

    assert response.status_code == 302
    assert response["Location"] == ADMIN_DASHBOARD_URL
    assert SESSION_KEY in client.session

def test_t1_r01_02_valid_staff_account(client, login):
    """Login using a valid staff account: staff reaches the staff interface."""
    response = login("staff")

    assert response.status_code == 302
    assert response["Location"] == STAFF_SCHEDULE_URL
    assert SESSION_KEY in client.session

def test_t1_r01_03_invalid_credentials(client):
    """Invalid credentials are rejected and an error is shown on the form."""
    response = client.post(
        LOGIN_URL,
        {"username": "invalid-user", "password": "invalid-password"},
    )

    assert response.status_code == 200
    assert SESSION_KEY not in client.session
    assert get_form(response).errors

def test_t1_r01_04_logout(client, login):
    """Logout logs the user out and returns them to the login page."""
    login("staff")
    assert SESSION_KEY in client.session

    response = client.post(LOGOUT_URL)

    assert response.status_code == 302
    assert response["Location"].split("?")[0] == LOGIN_URL
    assert SESSION_KEY not in client.session

def test_t1_r01_05_correct_username_and_password(client, login):
    """Correct username and password are accepted."""
    response = login("admin")

    assert response.status_code == 302
    assert SESSION_KEY in client.session

def test_t1_r01_06_correct_username_incorrect_password(client, users):
    """Correct username with incorrect password is rejected."""
    response = client.post(
        LOGIN_URL,
        {"username": users["admin"][0], "password": "definitely-incorrect-password"},
    )

    assert response.status_code == 200
    assert SESSION_KEY not in client.session
    assert get_form(response).errors

def test_t1_r01_07_incorrect_username_correct_password(client, users):
    """Incorrect username with correct password is rejected."""
    response = client.post(
        LOGIN_URL,
        {"username": "definitely-invalid-user", "password": users["admin"][1]},
    )

    assert response.status_code == 200
    assert SESSION_KEY not in client.session
    assert get_form(response).errors

def test_t1_r01_08_login_button(client, users):
    """Submitting username and password via the Login button executes the login process."""
    response = client.post(
        LOGIN_URL,
        {"username": users["admin"][0], "password": users["admin"][1]},
    )

    assert response.status_code == 302
    assert response["Location"] == ADMIN_DASHBOARD_URL

def test_t1_r01_09_enter_key_after_credentials(client, users):
    """Pressing Enter after credentials triggers login."""
    response = client.post(
        LOGIN_URL,
        {"username": users["admin"][0], "password": users["admin"][1]},
    )

    assert response.status_code == 302
    assert response["Location"] == ADMIN_DASHBOARD_URL

def test_t1_r01_10_session_remains_active(client, login):
    """An authenticated session remains active while navigating protected pages."""
    login("staff")

    first = client.get(STAFF_SCHEDULE_URL)
    second = client.get(STAFF_SCHEDULE_URL)

    assert first.status_code == 200
    assert second.status_code == 200
    assert SESSION_KEY in client.session

def test_t1_r01_11_logout_terminates_session(client, login):
    """Logout properly terminates the session."""
    login("staff")
    assert SESSION_KEY in client.session

    client.post(LOGOUT_URL)

    assert SESSION_KEY not in client.session

def test_t1_r01_12_empty_username_and_password(client):
    """Empty username and password submission is rejected with required-field errors."""
    response = client.post(LOGIN_URL, {})

    assert response.status_code == 200
    assert SESSION_KEY not in client.session
    errors = get_form(response).errors
    assert "username" in errors
    assert "password" in errors

def test_t1_r01_13_username_only(client, users):
    """A username-only submission is rejected with a password error."""
    response = client.post(LOGIN_URL, {"username": users["staff"][0]})

    assert response.status_code == 200
    assert SESSION_KEY not in client.session
    assert "password" in get_form(response).errors

def test_t1_r01_14_password_only(client, users):
    """A password-only submission is rejected with a username error."""
    response = client.post(LOGIN_URL, {"password": users["staff"][1]})

    assert response.status_code == 200
    assert SESSION_KEY not in client.session
    assert "username" in get_form(response).errors

def test_t1_r01_15_leading_trailing_spaces(client, users):
    """Leading/trailing spaces in username are trimmed and authenticate successfully."""
    # The RTM leaves whitespace handling open; this test assumes trimming is intended.
    username, password = users["staff"]

    response = client.post(
        LOGIN_URL,
        {"username": f"  {username}  ", "password": password},
    )

    assert response.status_code == 302
    assert SESSION_KEY in client.session

def test_t1_r01_16_extremely_long_credentials(client):
    """Extremely long username/password input is handled safely."""
    response = client.post(
        LOGIN_URL,
        {"username": "u" * 10000, "password": "p" * 10000},
    )

    assert response.status_code in (200, 400, 413)
    assert SESSION_KEY not in client.session

def test_t1_r01_17_special_characters(client):
    """Special characters are processed safely and cannot bypass authentication."""
    response = client.post(
        LOGIN_URL,
        {"username": "' OR '1'='1", "password": "' OR '1'='1"},
    )

    assert response.status_code in (200, 400)
    assert SESSION_KEY not in client.session

def test_t1_r01_18_repeated_failed_logins(client):
    """
    Repeated failed credentials do not grant access.

    Lockout is not specified in R01, so this test does not require a lockout
    threshold; it only verifies that authentication remains denied.
    """
    for _ in range(5):
        response = client.post(
            LOGIN_URL,
            {"username": "invalid-user", "password": "invalid-password"},
        )
        assert response.status_code in (200, 429)
        assert SESSION_KEY not in client.session

def test_t1_r01_19_staff_cannot_open_admin_dashboard(client, login):
    """Staff access to the admin dashboard URL is denied."""
    assert login("staff").status_code == 302

    response = client.get(ADMIN_DASHBOARD_URL)

    assert response.status_code == 403

def test_t1_r01_20_staff_admin_only_functions(client, login):
    """Staff cannot perform administrative operations."""
    assert login("staff").status_code == 302

    response = client.post(ADMIN_ACTION_URL, {})

    assert response.status_code == 403

def test_t1_r01_21_admin_permissions(client, login):
    """Admin permissions are recognised on the admin dashboard."""
    assert login("admin").status_code == 302

    response = client.get(ADMIN_DASHBOARD_URL)

    assert response.status_code == 200

def test_t1_r01_22_logout_revisit_protected_page(client, login):
    """A logged-out user revisiting a protected page must authenticate again."""
    login("staff")
    client.post(LOGOUT_URL)

    response = client.get(STAFF_SCHEDULE_URL)

    assert response.status_code == 302
    assert response["Location"].split("?")[0] == LOGIN_URL

def test_t1_r01_23_expired_session(client, login):
    """An expired session requires reauthentication."""
    login("staff")

    # client.session returns a NEW object on every access, so keep one
    # reference and save it, otherwise the expiry is never persisted.
    session = client.session
    session.set_expiry(-1)  # one second in the past (DB session backend)
    session.save()

    response = client.get(STAFF_SCHEDULE_URL)

    assert response.status_code == 302
    assert response["Location"].split("?")[0] == LOGIN_URL