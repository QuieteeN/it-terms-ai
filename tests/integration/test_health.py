
# tests/integration/test_health.py

"""Integration tests for IT Terms AI API endpoints."""

from fastapi.testclient import TestClient

from backend.api.main import app


client = TestClient(app)


class TestRoot:
    def test_root_returns_200(self):
        response = client.get("/")
        assert response.status_code == 200

    def test_root_contains_message(self):
        response = client.get("/")
        data = response.json()

        assert "message" in data
        assert "is running!" in data["message"]


class TestHealthz:
    def test_healthz_returns_200(self):
        response = client.get("/healthz")
        assert response.status_code == 200

    def test_healthz_returns_ok_status(self):
        response = client.get("/healthz")
        assert response.json() == {"status": "ok"}


class TestLanguages:
    def test_languages_returns_200(self):
        response = client.get("/languages")
        assert response.status_code == 200

    def test_languages_contains_russian(self):
        response = client.get("/languages")
        data = response.json()

        assert "languages" in data
        assert data["languages"]["ru"] == "Русский"

    def test_languages_has_one_supported_language(self):
        response = client.get("/languages")
        data = response.json()

        assert len(data["languages"]) == 1

    def test_languages_does_not_expose_known(self):
        response = client.get("/languages")
        data = response.json()

        assert "known_languages" not in data
