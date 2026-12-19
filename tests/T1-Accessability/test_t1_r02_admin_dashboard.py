from helpers import (
    ADMIN_DASHBOARD_URL,
    _as_date,
    _get_schedule_rows,
    _login_admin,
    _normalized_rows,
    _rows_for_period,
    _rows_for_ward,
)

# ==========================================================
# R02 - Admin Dashboard - Overall Staff Schedules
# ==========================================================
# Test data comes from the shared `dashboard_test_data_factory` fixture
# (conftest.py); the helpers it needs live in helpers.py.


def _admin_dashboard(client, login):
    _login_admin(login)
    return client.get(ADMIN_DASHBOARD_URL)


def _admin_dashboard_with_data(client, login, dashboard_test_data_factory, row_count=6):
    _login_admin(login)
    test_data = dashboard_test_data_factory(row_count=row_count)
    response = client.get(ADMIN_DASHBOARD_URL)
    return test_data, response


def test_t1_r02_24_admin_dashboard_after_login(client, login):
    """Admin opens the dashboard after logging in."""
    response = _admin_dashboard(client, login)

    assert response.status_code == 200


def test_t1_r02_25_overall_staff_schedule(client, login, dashboard_test_data_factory):
    """Admin views the overall staff schedule across relevant wards."""
    test_data, response = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )

    assert response.status_code == 200
    assert _normalized_rows(_get_schedule_rows(response)) == _normalized_rows(
        test_data["schedule_rows"]
    )


def test_t1_r02_26_schedule_for_selected_period(client, login, dashboard_test_data_factory):
    """Admin views schedules for a selected period."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    period_start = _as_date(test_data["week_start"])

    response = client.get(
        ADMIN_DASHBOARD_URL,
        {"period_start": period_start.isoformat(), "period_type": "week"},
    )

    assert response.status_code == 200
    expected = _rows_for_period(test_data["schedule_rows"], period_start, "week")
    assert expected
    assert _normalized_rows(_get_schedule_rows(response)) == _normalized_rows(expected)


def test_t1_r02_27_schedule_for_another_ward(client, login, dashboard_test_data_factory):
    """Admin navigates to another ward."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    selected_ward = test_data["ward_ids"][1]

    response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": selected_ward})

    assert response.status_code == 200
    expected = _rows_for_ward(test_data["schedule_rows"], selected_ward)
    assert expected
    assert _normalized_rows(_get_schedule_rows(response)) == _normalized_rows(expected)


def test_t1_r02_28_open_dashboard_from_navigation(client, login):
    """Open the dashboard from the navigation menu."""
    response = _admin_dashboard(client, login)

    assert response.status_code == 200
    assert f'href="{ADMIN_DASHBOARD_URL}"'.encode() in response.content


def test_t1_r02_29_select_ward(client, login, dashboard_test_data_factory):
    """Selecting a ward displays that ward on the dashboard."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    selected_ward = test_data["ward_ids"][0]

    response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": selected_ward})

    assert response.status_code == 200
    expected = _rows_for_ward(test_data["schedule_rows"], selected_ward)
    assert expected
    assert _normalized_rows(_get_schedule_rows(response)) == _normalized_rows(expected)


def test_t1_r02_30_select_scheduling_period(client, login, dashboard_test_data_factory):
    """Selecting a different scheduling period updates the schedule."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    period_start = _as_date(test_data["month_start"])

    response = client.get(
        ADMIN_DASHBOARD_URL,
        {"period_start": period_start.isoformat(), "period_type": "month"},
    )

    assert response.status_code == 200
    expected = _rows_for_period(test_data["schedule_rows"], period_start, "month")
    assert expected
    assert _normalized_rows(_get_schedule_rows(response)) == _normalized_rows(expected)


def test_t1_r02_31_navigate_between_wards(client, login, dashboard_test_data_factory):
    """Navigating between wards updates the selected ward and schedule."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    ward_ids = test_data["ward_ids"]

    first_response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": ward_ids[0]})
    second_response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": ward_ids[1]})

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    first_expected = _rows_for_ward(test_data["schedule_rows"], ward_ids[0])
    second_expected = _rows_for_ward(test_data["schedule_rows"], ward_ids[1])
    assert _normalized_rows(_get_schedule_rows(first_response)) == _normalized_rows(
        first_expected
    )
    assert _normalized_rows(_get_schedule_rows(second_response)) == _normalized_rows(
        second_expected
    )
    assert _normalized_rows(first_expected) != _normalized_rows(second_expected)


def test_t1_r02_32_navigate_between_periods(client, login, dashboard_test_data_factory):
    """Navigating between weeks or months updates the schedule."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    week_start = _as_date(test_data["week_start"])
    month_start = _as_date(test_data["month_start"])

    week_response = client.get(
        ADMIN_DASHBOARD_URL,
        {"period_start": week_start.isoformat(), "period_type": "week"},
    )
    month_response = client.get(
        ADMIN_DASHBOARD_URL,
        {"period_start": month_start.isoformat(), "period_type": "month"},
    )

    assert week_response.status_code == 200
    assert month_response.status_code == 200
    assert _normalized_rows(_get_schedule_rows(week_response)) == _normalized_rows(
        _rows_for_period(test_data["schedule_rows"], week_start, "week")
    )
    assert _normalized_rows(_get_schedule_rows(month_response)) == _normalized_rows(
        _rows_for_period(test_data["schedule_rows"], month_start, "month")
    )


def test_t1_r02_33_refresh_dashboard(client, login, dashboard_test_data_factory):
    """Refreshing the dashboard preserves data integrity."""
    test_data, first_response = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    refreshed_response = client.get(ADMIN_DASHBOARD_URL)

    assert refreshed_response.status_code == 200
    expected_rows = _normalized_rows(test_data["schedule_rows"])
    assert _normalized_rows(_get_schedule_rows(first_response)) == expected_rows
    assert _normalized_rows(_get_schedule_rows(refreshed_response)) == expected_rows


def test_t1_r02_34_ward_with_no_assigned_staff(client, login, dashboard_test_data_factory):
    """Selecting a ward with no assigned staff displays an empty state."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )

    response = client.get(
        ADMIN_DASHBOARD_URL,
        {"ward_id": test_data["empty_ward_id"]},
    )

    assert response.status_code == 200
    assert _get_schedule_rows(response) == []


def test_t1_r02_35_period_without_roster(client, login, dashboard_test_data_factory):
    """Selecting a period without a roster displays an appropriate empty state."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )

    response = client.get(
        ADMIN_DASHBOARD_URL,
        {
            "period_start": test_data["period_without_roster"],
            "period_type": "week",
        },
    )

    assert response.status_code == 200
    assert _get_schedule_rows(response) == []


def test_t1_r02_36_invalid_or_unavailable_period(client, login, dashboard_test_data_factory):
    """Selecting an invalid or unavailable period does not show incorrect data."""
    _admin_dashboard_with_data(client, login, dashboard_test_data_factory)

    response = client.get(
        ADMIN_DASHBOARD_URL,
        {"period_start": "not-a-date", "period_type": "week"},
    )

    # Rows exist in the database, so an invalid period must be rejected or empty,
    # never silently fall back to showing unrelated data.
    assert response.status_code in (200, 400)
    if response.status_code == 200:
        assert _get_schedule_rows(response) == []


def test_t1_r02_37_large_number_of_staff_entries(client, login, dashboard_test_data_factory):
    """A 100-row schedule is fully returned without an HTTP error."""
    test_data, response = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory, row_count=100
    )

    # Django's test client checks the rendered data, not browser layout at a viewport.
    assert response.status_code == 200
    expected_rows = test_data["schedule_rows"]
    actual_rows = _get_schedule_rows(response)
    assert len(expected_rows) >= 100
    assert _normalized_rows(actual_rows) == _normalized_rows(expected_rows)


def test_t1_r02_38_rapidly_switch_between_wards(
    client, login, dashboard_test_data_factory
):
    """Successive HTTP requests return matching schedules; browser races are not tested."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    ward_ids = test_data["ward_ids"]

    responses = [
        (client.get(ADMIN_DASHBOARD_URL, {"ward_id": ward_id}), ward_id)
        for ward_id in (ward_ids[0], ward_ids[1], ward_ids[0])
    ]

    for response, selected_ward in responses:
        assert response.status_code == 200
        expected_rows = _rows_for_ward(test_data["schedule_rows"], selected_ward)
        assert _normalized_rows(_get_schedule_rows(response)) == _normalized_rows(
            expected_rows
        )


def test_t1_r02_39_refresh_dashboard_with_filter(
    client, login, dashboard_test_data_factory
):
    """Refreshing while a filter is active does not show unrelated data."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    selected_ward = test_data["ward_ids"][0]
    period_start = _as_date(test_data["week_start"])
    filters = {
        "ward_id": selected_ward,
        "period_start": period_start.isoformat(),
        "period_type": "week",
    }

    first_response = client.get(ADMIN_DASHBOARD_URL, filters)
    refreshed_response = client.get(ADMIN_DASHBOARD_URL, filters)

    assert first_response.status_code == 200
    assert refreshed_response.status_code == 200
    expected_rows = _rows_for_period(
        _rows_for_ward(test_data["schedule_rows"], selected_ward), period_start, "week"
    )
    assert expected_rows
    assert _normalized_rows(_get_schedule_rows(first_response)) == _normalized_rows(
        expected_rows
    )
    assert _normalized_rows(_get_schedule_rows(refreshed_response)) == _normalized_rows(
        expected_rows
    )


def test_t1_r02_40_dashboard_staff_match_roster(
    client, login, dashboard_test_data_factory
):
    """Staff identifiers shown on the dashboard match roster records."""
    test_data, response = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    expected_staff_ids = sorted(str(row["staff_id"]) for row in test_data["schedule_rows"])

    actual_staff_ids = sorted(str(row["staff_id"]) for row in _get_schedule_rows(response))
    assert actual_staff_ids == expected_staff_ids


def test_t1_r02_41_dashboard_dates_and_shifts_match_roster(
    client, login, dashboard_test_data_factory
):
    """Dashboard dates and shifts match the roster records."""
    test_data, response = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )

    def date_shifts(rows):
        return sorted(
            (_as_date(row["shift_date"]).isoformat(), str(row["shift_name"]))
            for row in rows
        )

    assert date_shifts(_get_schedule_rows(response)) == date_shifts(
        test_data["schedule_rows"]
    )


def test_t1_r02_42_selected_ward_excludes_unrelated_staff(
    client, login, dashboard_test_data_factory
):
    """Ward-specific filtering excludes staff from unrelated wards."""
    test_data, _ = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )
    selected_ward = test_data["ward_ids"][0]
    other_wards = {str(w) for w in test_data["ward_ids"]} - {str(selected_ward)}
    unrelated_staff = {
        str(row["staff_id"])
        for row in test_data["schedule_rows"]
        if str(row["ward_id"]) in other_wards
    } - {
        str(row["staff_id"])
        for row in _rows_for_ward(test_data["schedule_rows"], selected_ward)
    }

    response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": selected_ward})

    assert response.status_code == 200
    rows = _get_schedule_rows(response)
    assert {str(row["ward_id"]) for row in rows} == {str(selected_ward)}
    assert not unrelated_staff & {str(row["staff_id"]) for row in rows}


def test_t1_r02_43_dashboard_schedule_counts_match_roster(
    client, login, dashboard_test_data_factory
):
    """Dashboard shift counts per ward match the roster records."""
    test_data, response = _admin_dashboard_with_data(
        client, login, dashboard_test_data_factory
    )

    def counts_by_ward(rows):
        counts = {}
        for row in rows:
            ward_id = str(row["ward_id"])
            counts[ward_id] = counts.get(ward_id, 0) + 1
        return counts

    assert counts_by_ward(_get_schedule_rows(response)) == counts_by_ward(
        test_data["schedule_rows"]
    )

    