"""Integration tests for routes, security headers, error handling and rate limiting."""

import pytest

from app import create_app


@pytest.fixture()
def client():
    return create_app({"TESTING": True, "RATE_LIMIT_PER_MINUTE": 0}).test_client()


PAGES = ["/", "/introduction", "/concepts", "/calculators", "/rsa", "/applications",
         "/simulations", "/quiz", "/conclusion"]


@pytest.mark.parametrize("path", PAGES)
def test_pages_render(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert b"MODULO LAB" in response.data


def test_health_endpoint(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_security_headers_present(client):
    headers = client.get("/").headers
    assert "default-src 'self'" in headers["Content-Security-Policy"]
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "DENY"


def test_api_responses_are_not_cached(client):
    response = client.post("/api/modular", json={"a": 17, "n": 5, "operation": "mod"})
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"


def test_modular_api_result(client):
    data = client.post("/api/modular", json={"a": 100, "n": 7, "operation": "mod"}).get_json()
    assert data["ok"] is True
    assert data["result"]["primary"] == "2"


def test_invalid_input_returns_400(client):
    response = client.post("/api/modular", json={"a": "abc", "n": 7, "operation": "mod"})
    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_zero_modulus_is_rejected(client):
    response = client.post("/api/modular", json={"a": 5, "n": 0, "operation": "mod"})
    assert response.status_code == 400


def test_non_object_json_is_rejected(client):
    response = client.post("/api/modular", json=[1, 2, 3])
    assert response.status_code == 400


def test_unknown_page_shows_friendly_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert b"Page not found" in response.data


def test_unknown_api_returns_json_404(client):
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    assert response.get_json()["ok"] is False


def test_wrong_method_returns_json_405(client):
    response = client.get("/api/modular")
    assert response.status_code == 405
    assert response.get_json()["ok"] is False


def test_oversized_body_returns_413(client):
    response = client.post("/api/modular", data=b"x" * (1024 * 1024 + 10), content_type="application/json")
    assert response.status_code == 413


def test_rsa_round_trip(client):
    keys = client.post("/api/rsa/generate", json={"p": 61, "q": 53, "e": 17}).get_json()
    assert keys["ok"] is True


def test_quiz_questions_available(client):
    data = client.get("/api/quiz/questions?difficulty=all").get_json()
    assert data["ok"] is True and len(data["questions"]) > 0


def test_rate_limit_returns_429_with_retry_after():
    limited = create_app({"TESTING": True, "RATE_LIMIT_PER_MINUTE": 3}).test_client()
    codes = [limited.post("/api/modular", json={"a": 1, "n": 5, "operation": "mod"}).status_code for _ in range(5)]
    assert codes[:3] == [200, 200, 200]
    assert codes[3] == 429
    assert "Retry-After" in limited.post("/api/modular", json={"a": 1, "n": 5, "operation": "mod"}).headers
