from datetime import timedelta
from helpers import (
    ADMIN_DASHBOARD_URL,
    _as_date,
    _get_chart_data,
    _login_admin,
)

# ==========================================================
# R16 - Graphs and Interactive Dashboards
# ==========================================================
# These tests check the server-side chart data and rendered markup. Real
# interactivity (hover, click, switching views in a browser) needs Playwright or
# Selenium; see README section 8.


def _admin_visualization_dashboard(client, login, params=None):
    _login_admin(login)
    return client.get(ADMIN_DASHBOARD_URL, params or {})


def _chart_count_by_ward(chart_data):
    counts = {}
    for row in chart_data:
        ward_id = str(row["ward_id"])
        counts[ward_id] = counts.get(ward_id, 0) + int(row["shift_count"])
    return counts


def _in_week(row, week_start):
    return week_start <= _as_date(row["period_start"]) < week_start + timedelta(days=7)


def test_t1_r16_63_admin_opens_dashboard_with_visualisations(client, login):
    """The admin dashboard opens and exposes at least one visualisation."""
    response = _admin_visualization_dashboard(client, login)

    assert response.status_code == 200
    assert b"<canvas" in response.content or b"<svg" in response.content
    assert _get_chart_data(response) is not None


def test_t1_r16_64_admin_views_workforce_information(
    client, login, dashboard_test_data_factory
):
    """The visualisation dashboard presents relevant workforce information."""
    dashboard_test_data_factory()
    response = _admin_visualization_dashboard(client, login)

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert all("ward_id" in row and "shift_count" in row for row in chart_data)


def test_t1_r16_65_admin_filters_visualisation_by_ward(
    client, login, dashboard_test_data_factory
):
    """Filtering visualisations by ward updates the displayed chart data."""
    test_data = dashboard_test_data_factory()
    selected_ward = test_data["ward_ids"][0]
    response = _admin_visualization_dashboard(
        client, login, {"ward_id": selected_ward}
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert all(str(row["ward_id"]) == str(selected_ward) for row in chart_data)


def test_t1_r16_66_admin_filters_visualisation_by_period(
    client, login, dashboard_test_data_factory
):
    """Filtering visualisations by period returns only the selected period."""
    test_data = dashboard_test_data_factory()
    period_start = _as_date(test_data["week_start"])
    response = _admin_visualization_dashboard(
        client,
        login,
        {"period_start": period_start.isoformat(), "period_type": "week"},
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert all(_in_week(row, period_start) for row in chart_data)


def test_t1_r16_67_select_specific_ward_updates_all_graphs(
    client, login, dashboard_test_data_factory
):
    """Selecting a ward updates every chart to that ward."""
    test_data = dashboard_test_data_factory()
    selected_ward = test_data["ward_ids"][1]
    response = _admin_visualization_dashboard(
        client, login, {"ward_id": selected_ward}
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert set(str(row["ward_id"]) for row in chart_data) == {str(selected_ward)}


def test_t1_r16_68_select_different_period_updates_graphs(
    client, login, dashboard_test_data_factory
):
    """Selecting a month updates chart data to the corresponding month."""
    test_data = dashboard_test_data_factory()
    period_start = _as_date(test_data["month_start"])
    response = _admin_visualization_dashboard(
        client,
        login,
        {"period_start": period_start.isoformat(), "period_type": "month"},
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert all(
        (_as_date(row["period_start"]).year, _as_date(row["period_start"]).month)
        == (period_start.year, period_start.month)
        for row in chart_data
    )


def test_t1_r16_69_apply_ward_and_period_filters_together(
    client, login, dashboard_test_data_factory
):
    """Applying ward and period filters together returns matching chart data."""
    test_data = dashboard_test_data_factory()
    selected_ward = test_data["ward_ids"][0]
    period_start = _as_date(test_data["week_start"])
    response = _admin_visualization_dashboard(
        client,
        login,
        {
            "ward_id": selected_ward,
            "period_start": period_start.isoformat(),
            "period_type": "week",
        },
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert all(str(row["ward_id"]) == str(selected_ward) for row in chart_data)
    assert all(_in_week(row, period_start) for row in chart_data)


def test_t1_r16_70_clear_visualisation_filters(
    client, login, dashboard_test_data_factory
):
    """Clearing visualisation filters returns the default dashboard view."""
    test_data = dashboard_test_data_factory()
    default_response = _admin_visualization_dashboard(client, login)
    default_data = _get_chart_data(default_response)
    assert default_data

    filtered_response = client.get(
        ADMIN_DASHBOARD_URL, {"ward_id": test_data["ward_ids"][0]}
    )
    assert filtered_response.status_code == 200
    assert _get_chart_data(filtered_response) != default_data

    cleared_response = client.get(ADMIN_DASHBOARD_URL)

    assert cleared_response.status_code == 200
    assert _get_chart_data(cleared_response) == default_data


def test_t1_r16_71_chart_elements_support_interaction(
    client, login, dashboard_test_data_factory
):
    """Chart elements expose values for click or hover interactions."""
    # Backend check only: the page must contain a drawing surface and expose
    # the underlying values. Actual hover/click needs a browser test.
    dashboard_test_data_factory()
    response = _admin_visualization_dashboard(client, login)

    assert response.status_code == 200
    content = response.content.lower()
    assert b"<canvas" in content or b"<svg" in content
    assert _get_chart_data(response)


def test_t1_r16_72_switch_available_chart_views(
    client, login, dashboard_test_data_factory
):
    """Switching chart views updates the selected visualisation."""
    # The 'workload' view may use a different row shape from the default view,
    # so only a non-empty list of mappings is required here. Tighten
    # `required_fields` once the view's data contract is decided.
    dashboard_test_data_factory()
    response = _admin_visualization_dashboard(
        client, login, {"chart_view": "workload"}
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response, required_fields=())
    assert chart_data


def test_t1_r16_73_refresh_visualisation_dashboard(
    client, login, dashboard_test_data_factory
):
    """Refreshing the dashboard reloads valid chart data."""
    dashboard_test_data_factory()
    first_response = _admin_visualization_dashboard(client, login)
    refreshed_response = client.get(ADMIN_DASHBOARD_URL)

    assert first_response.status_code == 200
    assert refreshed_response.status_code == 200
    first_data = _get_chart_data(first_response)
    assert first_data
    assert _get_chart_data(refreshed_response) == first_data


def test_t1_r16_74_filter_ward_with_no_data_shows_empty_state(
    client, login, dashboard_test_data_factory
):
    """A ward with no chart data displays an appropriate empty state."""
    test_data = dashboard_test_data_factory()
    response = _admin_visualization_dashboard(
        client, login, {"ward_id": test_data["empty_ward_id"]}
    )

    assert response.status_code == 200
    assert _get_chart_data(response) == []


def test_t1_r16_75_filter_period_without_schedule_records(
    client, login, dashboard_test_data_factory
):
    """A period with no schedule records produces an empty chart."""
    test_data = dashboard_test_data_factory()
    response = _admin_visualization_dashboard(
        client,
        login,
        {
            "period_start": test_data["period_without_roster"],
            "period_type": "week",
        },
    )

    assert response.status_code == 200
    assert _get_chart_data(response) == []


def test_t1_r16_76_filters_with_zero_records_show_empty_state(
    client, login, dashboard_test_data_factory
):
    """Simultaneous filters resulting in zero records show an empty state."""
    test_data = dashboard_test_data_factory()
    response = _admin_visualization_dashboard(
        client,
        login,
        {
            "ward_id": test_data["empty_ward_id"],
            "period_start": test_data["period_without_roster"],
            "period_type": "week",
        },
    )

    assert response.status_code == 200
    assert _get_chart_data(response) == []


def test_t1_r16_77_rapid_filter_changes_do_not_mix_chart_data(
    client, login, dashboard_test_data_factory
):
    """Rapid ward filter changes leave only matching chart data in the final view."""
    test_data = dashboard_test_data_factory()
    ward_ids = test_data["ward_ids"]
    _login_admin(login)

    first_response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": ward_ids[0]})
    second_response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": ward_ids[1]})
    final_response = client.get(ADMIN_DASHBOARD_URL, {"ward_id": ward_ids[0]})

    for response, selected_ward in (
        (first_response, ward_ids[0]),
        (second_response, ward_ids[1]),
        (final_response, ward_ids[0]),
    ):
        assert response.status_code == 200
        chart_data = _get_chart_data(response)
        assert chart_data
        assert all(str(row["ward_id"]) == str(selected_ward) for row in chart_data)
    assert _get_chart_data(final_response) == _get_chart_data(first_response)


def test_t1_r16_78_large_data_volume_remains_usable(
    client, login, dashboard_test_data_factory
):
    """A large schedule volume is returned to visualisations without an HTTP error."""
    test_data = dashboard_test_data_factory(row_count=100)
    response = _admin_visualization_dashboard(client, login)

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert sum(int(row["shift_count"]) for row in chart_data) >= len(
        test_data["schedule_rows"]
    )


def test_t1_r16_79_incomplete_chart_data_is_handled(
    client, login, dashboard_test_data_factory
):
    """Incomplete visualisation data is handled without crashing the dashboard."""
    # Malformed filter values stand in for incomplete input; a roster row with
    # missing fields would need a model-level fixture once the schema exists.
    dashboard_test_data_factory()
    response = _admin_visualization_dashboard(
        client, login, {"ward_id": "not-a-ward", "period_type": "decade"}
    )

    assert response.status_code in (200, 400)
    if response.status_code == 200:
        chart_data = _get_chart_data(response)
        assert all(row["ward_id"] is not None for row in chart_data)


def test_t1_r16_80_refresh_with_filters_preserves_visualisation(
    client, login, dashboard_test_data_factory
):
    """Refreshing with ward and period filters keeps chart data consistent."""
    test_data = dashboard_test_data_factory()
    filters = {
        "ward_id": test_data["ward_ids"][0],
        "period_start": _as_date(test_data["week_start"]).isoformat(),
        "period_type": "week",
    }
    _login_admin(login)
    first_response = client.get(ADMIN_DASHBOARD_URL, filters)
    refreshed_response = client.get(ADMIN_DASHBOARD_URL, filters)

    assert first_response.status_code == 200
    assert refreshed_response.status_code == 200
    first_data = _get_chart_data(first_response)
    assert first_data
    assert _get_chart_data(refreshed_response) == first_data


def test_t1_r16_81_chart_values_match_source_roster(
    client, login, dashboard_test_data_factory
):
    """Aggregated chart values match the source roster records."""
    test_data = dashboard_test_data_factory()
    response = _admin_visualization_dashboard(client, login)

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    source_counts = {}
    for row in test_data["schedule_rows"]:
        ward_id = str(row["ward_id"])
        source_counts[ward_id] = source_counts.get(ward_id, 0) + 1

    assert _chart_count_by_ward(chart_data) == source_counts


def test_t1_r16_82_filtered_chart_excludes_other_wards(
    client, login, dashboard_test_data_factory
):
    """Ward-filtered chart data contains no unrelated ward records."""
    test_data = dashboard_test_data_factory()
    selected_ward = test_data["ward_ids"][0]
    response = _admin_visualization_dashboard(
        client, login, {"ward_id": selected_ward}
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert set(str(row["ward_id"]) for row in chart_data) == {str(selected_ward)}


def test_t1_r16_83_filtered_chart_excludes_other_periods(
    client, login, dashboard_test_data_factory
):
    """Period-filtered chart data contains no rows outside the selected period."""
    test_data = dashboard_test_data_factory()
    period_start = _as_date(test_data["week_start"])
    response = _admin_visualization_dashboard(
        client,
        login,
        {"period_start": period_start.isoformat(), "period_type": "week"},
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    assert chart_data
    assert all(_in_week(row, period_start) for row in chart_data)


def test_t1_r16_84_chart_totals_match_manual_calculation(
    client, login, dashboard_test_data_factory
):
    """Chart totals equal manually calculated totals from the roster."""
    test_data = dashboard_test_data_factory()
    manual_total = sum(1 for row in test_data["schedule_rows"] if row["shift_name"])
    response = _admin_visualization_dashboard(client, login)

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    chart_total = sum(int(row["shift_count"]) for row in chart_data)
    assert chart_total == manual_total


def test_t1_r16_85_chart_filters_match_independent_calculation(
    client, login, dashboard_test_data_factory
):
    """Chart output matches independently calculated ward-and-period totals."""
    test_data = dashboard_test_data_factory()
    selected_ward = test_data["ward_ids"][0]
    period_start = _as_date(test_data["week_start"])
    independent_rows = [
        row for row in test_data["schedule_rows"]
        if str(row["ward_id"]) == str(selected_ward)
        and period_start <= _as_date(row["shift_date"]) < period_start + timedelta(days=7)
    ]

    response = _admin_visualization_dashboard(
        client,
        login,
        {
            "ward_id": selected_ward,
            "period_start": period_start.isoformat(),
            "period_type": "week",
        },
    )

    assert response.status_code == 200
    chart_data = _get_chart_data(response)
    chart_total = sum(int(row["shift_count"]) for row in chart_data)
    assert independent_rows
    assert chart_total == len(independent_rows)