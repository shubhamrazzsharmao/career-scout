import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.api import health
from app.core.config import get_settings
from app.main import app


@pytest.fixture
def client(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("POSTGRES_DB", "unit_test")
    monkeypatch.setenv("POSTGRES_USER", "unit_test")
    monkeypatch.setenv("POSTGRES_PASSWORD", "unit-test-placeholder")
    monkeypatch.setenv("POSTGRES_PORT", "5432")
    try:
        with TestClient(app) as client:
            yield client
    finally:
        get_settings.cache_clear()


def database_unavailable():
    raise OperationalError("SELECT 1", None, RuntimeError("internal error details"))


def test_liveness_does_not_check_database(client, monkeypatch):
    def unexpected_check():
        pytest.fail("Liveness attempted a database check")

    monkeypatch.setattr(health, "check_database", unexpected_check)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_when_database_check_succeeds(client, monkeypatch):
    checks = []
    monkeypatch.setattr(health, "check_database", lambda: checks.append("checked"))
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
    assert checks == ["checked"]


def test_readiness_failure_does_not_affect_liveness(client, monkeypatch):
    monkeypatch.setattr(health, "check_database", database_unavailable)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert client.get("/health").status_code == 200
