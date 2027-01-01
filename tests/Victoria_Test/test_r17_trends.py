"""R17 - ED/ICU demand trend graphs by period, weekday/month/season and holiday
Test names start with the TC ID in the test-case sheet. Shared helpers: common.py; fixtures: conftest.py."""
import pytest
from common import *

# R17  TREND GRAPHS
@pytest.mark.parametrize("ward", ["ED", "ICU"])
def test_tc_r17_01_02_ed_and_icu_trend_graphs_display(loaded, ward):
    set_filters(loaded, ward, url="trends")
    assert visible(loaded, S["d_chart"]) and len(points(loaded)) > 0


@pytest.mark.parametrize("ward", ["ED", "ICU"])
@pytest.mark.parametrize("days", [7, 28])
def test_tc_r17_03_04_trend_graph_respects_7_and_28_day_period(loaded, ward, days):
    end = (START + timedelta(days=days - 1)).strftime(DAILY)
    set_filters(loaded, ward, "2026-01-05", end, url="trends")
    assert len(points(loaded)) == days               # EXPECTED: one daily point per day


@pytest.mark.parametrize("ward", ["ED", "ICU"])
def test_tc_r17_05_single_day_trend_renders_without_error(loaded, ward):
    set_filters(loaded, ward, "2026-01-14", "2026-01-14", url="trends")
    assert not visible(loaded, S["t_err"], 800) and len(points(loaded)) >= 1


def test_tc_r17_06_weekday_grouping_shows_monday_as_peak(admin, tmp_path):
    values = [20 if (h // 24) % 7 == 0 else 2 for h in range(1008)]    # Mondays 20/h, other days 2/h
    assert upload(admin, "ED", ed_file(tmp_path, values))[0]
    set_filters(admin, "ED", url="trends")
    admin.select_option(S["t_group"], "weekday"); admin.wait_for_load_state("networkidle")
    p = points(admin)
    assert len(p) == 7                               # EXPECTED: 7 weekday groups
    assert max(p, key=lambda x: x[1])[0].lower().startswith("mon")


def test_tc_r17_07_08_month_grouping_and_year_end_boundary_are_correct(admin, tmp_path):
    start = datetime(2025, 12, 29)                   # Mon; 29-31 Dec = 1/h, 1-11 Jan = 9/h
    assert upload(admin, "ED", ed_file(tmp_path, [1] * 72 + [9] * 264, start=start))[0]
    set_filters(admin, "ED", url="trends")
    day = shown(admin)
    assert day["2025-12-31"] == pytest.approx(24)    # EXPECTED: 24 h x 1
    assert day["2026-01-01"] == pytest.approx(216)   # EXPECTED: 24 h x 9, on its own date
    admin.select_option(S["t_group"], "month"); admin.wait_for_load_state("networkidle")
    labels = [l for l, _ in points(admin)]
    assert len(labels) == 2                          # EXPECTED: Dec 2025 and Jan 2026
    assert any("2025-12" in l or "dec" in l.lower() for l in labels) and any("2026-01" in l or "jan" in l.lower() for l in labels)


def test_tc_r17_09_season_grouping_displays(loaded):                      # TBC: define what 'season' means
    set_filters(loaded, "ED", url="trends")
    loaded.select_option(S["t_group"], "season"); loaded.wait_for_load_state("networkidle")
    assert len(points(loaded)) >= 1


@pytest.mark.parametrize("ward", ["ED", "ICU"])
def test_tc_r17_10_11_holiday_demand_exceeds_nonholiday_demand(admin, tmp_path, ward):
    start = datetime(2026, 8, 24)                    # 31 Aug 2026 (Merdeka) is day index 7
    ed = [50 if h // 24 == 7 else 5 for h in range(24 * 21)]
    icu = [30 if d == 7 else 10 for d in range(21)]
    assert upload(admin, "ED", ed_file(tmp_path, ed, start=start))[0]
    assert upload(admin, "ICU", icu_file(tmp_path, icu, start=start))[0]
    set_filters(admin, ward, url="trends")
    admin.check(S["t_hol"]); admin.wait_for_load_state("networkidle")
    d = {l.lower(): v for l, v in points(admin)}
    hol = next(v for k, v in d.items() if k.startswith("holiday"))
    non = next(v for k, v in d.items() if k.startswith("non"))
    assert hol > non                                 # EXPECTED: holiday demand is higher


@pytest.mark.parametrize("ward", ["ED", "ICU"])
def test_tc_r17_12_missing_holiday_data_is_reported_not_treated_as_nonholiday(admin, tmp_path, ward):
    far = datetime(2099, 3, 2)                       # TBC: pick a year your holiday data does not cover
    assert upload(admin, "ED", ed_file(tmp_path, [5] * 336, start=far))[0]
    assert upload(admin, "ICU", icu_file(tmp_path, [10] * 14, start=far))[0]
    set_filters(admin, ward, url="trends")
    admin.check(S["t_hol"])
    assert visible(admin, S["t_hol_na"])             # EXPECTED: "holiday information unavailable"
