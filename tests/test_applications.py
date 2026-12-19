"""Automated tests for Real-Life Application modules."""

import pytest

from applications.calendar import calculate_calendar
from applications.clock import calculate_clock
from applications.isbn import calculate_isbn
from applications.rainfall import analyze_rainfall
from applications.scheduling import calculate_scheduling
from applications.seasons import calculate_seasons
from mathematics.common import ValidationError


def test_calendar_mod_7_and_datetime():
    res = calculate_calendar({"start_day": "Monday", "days": 100, "direction": "future"})
    assert res["result"]["result_day"] == "Wednesday"
    assert res["result"]["complete_weeks"] == 14
    assert res["result"]["remaining_days"] == 2

    dt_res = calculate_calendar({"start_date": "2026-01-05", "days": 10, "direction": "future"})
    assert dt_res["result"]["target_date"] == "2026-01-15"
    assert dt_res["result"]["result_day"] == "Thursday"


def test_clock_mod_12_and_24():
    res12 = calculate_clock({"mode": "12", "start_hour": 10, "start_min": 0, "add_hours": 27, "add_mins": 0})
    assert res12["result"]["final_hour"] == 1
    assert res12["result"]["formatted"] == "01:00"

    res24 = calculate_clock({"mode": "24", "start_hour": 22, "start_min": 45, "add_hours": 2, "add_mins": 30})
    assert res24["result"]["formatted"] == "01:15"


def test_seasons_mod_12():
    res = calculate_seasons({"start_month": 3, "additional_months": 15, "profile": "india"})
    assert res["result"]["future_month"] == 6
    assert res["result"]["future_month_name"] == "June"
    assert "Monsoon" in res["result"]["future_season"]


def test_rainfall_analysis():
    res = analyze_rainfall({"preset": "bengaluru"})
    assert res["result"]["annual_total"] > 0
    assert res["result"]["wettest_month"] == "September"
    assert res["result"]["driest_month"] == "January"
    assert len(res["result"]["table"]) == 12
    assert len(res["result"]["matplotlib_png_base64"]) > 100

    csv_res = analyze_rainfall({"csv_text": "10,20,30,40,50,60,70,80,90,100,110,120"})
    assert csv_res["result"]["annual_total"] == 780.0
    assert csv_res["result"]["average"] == 65.0


def test_shift_scheduling():
    res = calculate_scheduling({"employees": 3, "days": 6, "start_shift": 0, "shift_names": "Morning, Evening, Night"})
    assert res["result"]["modulus"] == 3
    assert len(res["result"]["schedule"]) == 3
    assert res["result"]["shift_counts"] == {"Morning": 6, "Evening": 6, "Night": 6}


def test_isbn_10():
    gen = calculate_isbn({"mode": "generate", "isbn": "030640615"})
    assert gen["result"]["check_digit"] == "2"
    assert gen["result"]["full_isbn"] == "0306406152"

    ver_ok = calculate_isbn({"mode": "verify", "isbn": "0-306-40615-2"})
    assert ver_ok["result"]["is_valid"] is True

    ver_bad = calculate_isbn({"mode": "verify", "isbn": "0-306-40615-9"})
    assert ver_bad["result"]["is_valid"] is False

    with pytest.raises(ValidationError):
        calculate_isbn({"isbn": "12345"})
