from datetime import date, time, timedelta

import pytest
from helpers import (
    LOGIN_URL,
    STAFF_ROW_FIELDS,
    STAFF_SCHEDULE_URL,
    _as_date,
    _create_test_schedule,
    _current_week_start,
    _get_schedule_rows,
    _normalized_staff_rows,
    _rows_for_staff,
    _staff_rows_for_week,
)

# ==========================================================
# R03 - Individual Staff Schedule
# ==========================================================
# Tests that need shifts request the `seeded` fixture below. The factory gives
# BOTH `staff_user` (the logged-in account) and `another_staff_user` shifts in
# the previous, current and next week, so isolation tests can detect a leak.
# Tests that do not request `seeded` run against an empty roster.


@pytest.fixture
def seeded(dashboard_test_data_factory):
    return dashboard_test_data_factory()


def _staff_schedule(client, login, params=None, method="get"):
    login_response = login("staff")
    assert login_response.status_code == 302
    request = getattr(client, method)
    return request(STAFF_SCHEDULE_URL, params or {})


def _staff_schedule_rows(response):
    return _get_schedule_rows(response, required_fields=STAFF_ROW_FIELDS)


def _week_params(week_start):
    return {"period_start": week_start.isoformat(), "period_type": "week"}


def _assert_only_logged_in_staff(rows, staff_user):
    assert all(str(row["staff_id"]) == str(staff_user.pk) for row in rows)


def test_t1_r03_44_staff_opens_own_schedule(client, login, seeded, staff_user):
    """A staff member can open a schedule containing only their own shifts."""
    response = _staff_schedule(client, login)

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert rows
    _assert_only_logged_in_staff(rows, staff_user)


def test_t1_r03_45_staff_views_current_week(client, login, seeded):
    """The schedule for the current week contains only current-week shifts."""
    week_start = _current_week_start()
    response = _staff_schedule(client, login, _week_params(week_start))

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert rows
    assert rows == _staff_rows_for_week(rows, week_start)


def test_t1_r03_46_staff_selects_another_period(client, login, seeded):
    """Selecting another scheduling period displays shifts from that period."""
    week_start = _current_week_start() + timedelta(days=7)
    response = _staff_schedule(client, login, _week_params(week_start))

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert rows
    assert rows == _staff_rows_for_week(rows, week_start)


def test_t1_r03_47_staff_with_no_assigned_shifts_sees_empty_state(client, login):
    """A staff member without assigned shifts sees an empty schedule."""
    # `seeded` is deliberately NOT requested: the roster is empty.
    response = _staff_schedule(client, login)

    assert response.status_code == 200
    assert _staff_schedule_rows(response) == []


def test_t1_r03_48_open_schedule_from_navigation(client, login):
    """The staff navigation menu links to the individual schedule."""
    response = _staff_schedule(client, login)

    assert response.status_code == 200
    assert f'href="{STAFF_SCHEDULE_URL}"'.encode() in response.content


def test_t1_r03_49_staff_selects_a_different_week(client, login, seeded):
    """Selecting a different week updates the displayed schedule."""
    week_start = _current_week_start() - timedelta(days=7)
    response = _staff_schedule(client, login, _week_params(week_start))

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert rows
    assert rows == _staff_rows_for_week(rows, week_start)


def test_t1_r03_50_shift_dates_times_and_types_are_displayed(client, login, seeded):
    """Each displayed shift includes its date, start/end times, and shift type."""
    response = _staff_schedule(client, login)

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert rows
    for row in rows:
        _as_date(row["shift_date"])
        assert row["start_time"] is not None
        assert row["end_time"] is not None
        assert row["shift_name"]


def test_t1_r03_51_refresh_preserves_schedule(client, login, seeded):
    """Refreshing the staff schedule returns the same shift data."""
    first_response = _staff_schedule(client, login)
    refreshed_response = client.get(STAFF_SCHEDULE_URL)

    assert first_response.status_code == 200
    assert refreshed_response.status_code == 200
    first_rows = _staff_schedule_rows(first_response)
    assert first_rows
    assert _staff_schedule_rows(refreshed_response) == first_rows


def test_t1_r03_52_navigate_back_and_forward_between_periods(client, login, seeded):
    """Back/forward period requests return shifts for their requested weeks."""
    current_week = _current_week_start()
    previous_week = current_week - timedelta(days=7)
    next_week = current_week + timedelta(days=7)
    previous_response = _staff_schedule(client, login, _week_params(previous_week))
    next_response = client.get(STAFF_SCHEDULE_URL, _week_params(next_week))

    assert previous_response.status_code == 200
    assert next_response.status_code == 200
    previous_rows = _staff_schedule_rows(previous_response)
    next_rows = _staff_schedule_rows(next_response)
    assert previous_rows
    assert next_rows
    assert previous_rows == _staff_rows_for_week(previous_rows, previous_week)
    assert next_rows == _staff_rows_for_week(next_rows, next_week)


def test_t1_r03_53_selected_week_without_shifts_shows_empty_state(client, login, seeded):
    """A week with no shifts is represented as an empty schedule."""
    empty_week = _current_week_start() + timedelta(days=7 * 52)
    response = _staff_schedule(client, login, _week_params(empty_week))

    assert response.status_code == 200
    assert _staff_schedule_rows(response) == []


def test_t1_r03_54_period_outside_roster_range_is_handled(client, login, seeded):
    """A period well beyond the roster range does not return unrelated shifts."""
    outside_period = date.today() + timedelta(days=365 * 10)
    week_start = outside_period - timedelta(days=outside_period.weekday())
    response = _staff_schedule(client, login, _week_params(week_start))

    assert response.status_code == 200
    assert _staff_schedule_rows(response) == []


def test_t1_r03_55_url_cannot_expose_another_staff_schedule(
    client, login, seeded, staff_user, another_staff_user
):
    """Changing the staff_id URL parameter cannot expose another staff member's shifts."""
    # The other staff member HAS seeded shifts, so a leak would be detectable.
    assert _rows_for_staff(seeded["schedule_rows"], another_staff_user.pk)
    response = _staff_schedule(client, login, {"staff_id": another_staff_user.pk})

    assert response.status_code in (200, 403, 404)
    if response.status_code == 200:
        _assert_only_logged_in_staff(_staff_schedule_rows(response), staff_user)


def test_t1_r03_56_manipulated_request_cannot_expose_another_staff_schedule(
    client, login, seeded, staff_user, another_staff_user
):
    """A forged POST parameter cannot expose another staff member's shifts."""
    assert _rows_for_staff(seeded["schedule_rows"], another_staff_user.pk)
    response = _staff_schedule(
        client, login, {"staff_id": another_staff_user.pk}, method="post"
    )

    # 405 is acceptable: a read-only schedule view may refuse POST outright.
    assert response.status_code in (200, 403, 404, 405)
    if response.status_code == 200:
        _assert_only_logged_in_staff(_staff_schedule_rows(response), staff_user)


def test_t1_r03_57_expired_session_requires_reauthentication(client, login):
    """An expired session cannot continue displaying the staff schedule."""
    assert login("staff").status_code == 302
    session = client.session
    session.set_expiry(-1)
    session.save()

    response = client.get(STAFF_SCHEDULE_URL)

    assert response.status_code == 302
    assert response["Location"].split("?")[0] == LOGIN_URL


def test_t1_r03_58_repeated_period_changes_do_not_show_stale_shifts(client, login, seeded):
    """Repeatedly changing periods returns rows belonging to each requested week."""
    assert login("staff").status_code == 302
    current_week = _current_week_start()
    periods = [
        current_week,
        current_week + timedelta(days=7),
        current_week - timedelta(days=7),
    ]

    for week_start in periods:
        response = client.get(STAFF_SCHEDULE_URL, _week_params(week_start))

        assert response.status_code == 200
        rows = _staff_schedule_rows(response)
        assert rows
        assert rows == _staff_rows_for_week(rows, week_start)


def test_t1_r03_59_individual_schedule_matches_master_roster(
    client, login, seeded, staff_user
):
    """The staff schedule contains exactly their shifts from the master roster."""
    expected_rows = _rows_for_staff(seeded["schedule_rows"], staff_user.pk)
    assert expected_rows

    response = _staff_schedule(client, login)

    assert response.status_code == 200
    assert _normalized_staff_rows(_staff_schedule_rows(response)) == (
        _normalized_staff_rows(expected_rows)
    )


def test_t1_r03_60_only_logged_in_staff_id_is_displayed(client, login, seeded, staff_user):
    """Every schedule row belongs to the authenticated staff account."""
    response = _staff_schedule(client, login)

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert rows
    _assert_only_logged_in_staff(rows, staff_user)


def test_t1_r03_61_displayed_shift_dates_and_times_are_valid(client, login, seeded):
    """Shift dates and times are present and parse as valid values."""
    response = _staff_schedule(client, login)

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert rows
    for row in rows:
        _as_date(row["shift_date"])
        time.fromisoformat(str(row["start_time"]))
        time.fromisoformat(str(row["end_time"]))


def test_t1_r03_62_schedule_reflects_administrator_roster_changes(
    client, login, seeded, staff_user
):
    """A shift added to the master roster appears on the staff schedule."""
    # The roster change is made directly on the application's schedule model
    # (not via an admin endpoint whose payload is not yet specified), then the
    # staff view is checked for the new shift.
    new_date = _current_week_start() + timedelta(days=3)
    new_shift_name = "Admin Added Shift"
    try:
        _create_test_schedule(
            staff=staff_user,
            ward_id=seeded["ward_ids"][0],
            shift_date=new_date,
            shift_name=new_shift_name,
            start_time=time(9, 0),
            end_time=time(17, 0),
        )
    except LookupError as error:
        pytest.fail(f"Not implemented: {error}", pytrace=False)

    response = _staff_schedule(client, login)

    assert response.status_code == 200
    rows = _staff_schedule_rows(response)
    assert (
        str(staff_user.pk),
        new_date.isoformat(),
        new_shift_name,
    ) in _normalized_staff_rows(rows)