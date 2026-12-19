"""End-to-end Flask API, Dynamic Real-Life Application, and Frontend Route Tests."""

import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


@pytest.mark.parametrize(
    "endpoint,payload,expected_substr",
    [
        ("/api/modular", {"operation": "mod", "a": 100, "n": 7}, "Wednesday"),
        ("/api/modular", {"operation": "pow", "a": 2, "b": 10, "n": 7}, "2^10 mod 7 = 2"),
        ("/api/congruence", {"a": 23, "b": 3, "n": 10}, "23"),
        ("/api/linear-congruence", {"a": 2, "b": 4, "n": 6}, "2"),
        ("/api/polynomial", {"mode": "remainder", "coefficients": "1, 0, -2, 5", "a": 3}, "26"),
        ("/api/diophantine", {"a": 6, "b": 9, "c": 15}, "15"),
        ("/api/chinese-remainder", {"congruences": [{"r": 2, "m": 3}, {"r": 3, "m": 5}]}, "8"),
        ("/api/euler", {"a": 3, "n": 10}, "4"),
        ("/api/wilson", {"p": 5}, "5"),
        ("/api/fermat", {"a": 2, "p": 7}, "7"),
        ("/api/rsa/generate", {"p": 61, "q": 53, "e": 17}, "3233"),
        ("/api/rsa/encrypt", {"m": 65, "e": 17, "n": 3233}, "2790"),
        ("/api/rsa/decrypt", {"c": 2790, "d": 2753, "n": 3233, "expected_m": 65}, "65"),
        ("/api/calendar", {"start_day": "Monday", "days": 100, "direction": "future"}, "Wednesday"),
        ("/api/seasons", {"start_month": 3, "additional_months": 15, "profile": "india"}, "June"),
        ("/api/rainfall", {"preset": "bengaluru"}, "September"),
        ("/api/clock", {"mode": "12", "start_hour": 10, "start_min": 0, "add_hours": 27, "add_mins": 0}, "01:00"),
        ("/api/scheduling", {"employees": 3, "days": 7, "start_shift": 0}, "Morning"),
        ("/api/isbn", {"mode": "verify", "isbn": "0-306-40615-2"}, "0306406152"),
    ],
)
def test_real_life_present_on_every_endpoint(client, endpoint, payload, expected_substr):
    resp = client.post(endpoint, json=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ok"] is True
    assert "real_life" in data
    rl = data["real_life"]
    assert rl.get("title")
    assert rl.get("application")
    assert rl.get("example")
    assert rl.get("why_useful")
    assert rl.get("cs_engineering_connection")
    assert expected_substr in rl["example"]


def test_all_pages_and_ucr_script_present(client):
    routes = [
        "/",
        "/introduction",
        "/concepts",
        "/calculators?tool=congruence",
        "/calculators?tool=linear-congruence",
        "/calculators?tool=polynomial",
        "/calculators?tool=diophantine",
        "/calculators?tool=crt",
        "/calculators?tool=euler",
        "/calculators?tool=wilson",
        "/calculators?tool=fermat",
        "/rsa",
        "/applications",
        "/applications?tool=seasons",
        "/applications?tool=rainfall",
        "/applications?tool=clock",
        "/applications?tool=scheduling",
        "/simulations",
        "/quiz",
        "/conclusion",
    ]
    for route in routes:
        resp = client.get(route)
        assert resp.status_code == 200, f"Route failed: {route}"
        html = resp.get_data(as_text=True)
        assert "MODULO LAB" in html
        assert "static/js/main.js" in html

    # Check static JS contains the Universal Result Component & Real-Life heading
    js_resp = client.get("/static/js/main.js")
    assert js_resp.status_code == 200
    js_text = js_resp.get_data(as_text=True)
    assert "WHERE IS THIS USED IN REAL LIFE?" in js_text
    assert 'data-real-life="true"' in js_text


def test_quiz_endpoints(client):
    q_resp = client.get("/api/quiz/questions?difficulty=all")
    assert q_resp.status_code == 200
    assert len(q_resp.get_json()["questions"]) == 15

    chk = client.post("/api/quiz/check", json={"id": "q1", "answer": "2"})
    assert chk.status_code == 200
    assert chk.get_json()["is_correct"] is True
