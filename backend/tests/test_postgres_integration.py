import os

import pytest
from fastapi.testclient import TestClient

from app.core import database
from app.core.config import get_settings, parse_database_url
from app.main import app


def isolated_test_url(value: str) -> str:
    try:
        url = parse_database_url(value)
    except ValueError:
        raise ValueError("Set a valid CAREERSCOUT_TEST_DATABASE_URL") from None

    if (
        url.host != "127.0.0.1"
        or url.port in {None, 5432}
        or url.username != "careerscout_test"
        or url.database != "careerscout_test"
        or url.query
    ):
        raise ValueError(
            "Use a dedicated loopback test database and role named careerscout_test "
            "on a non-default port, without connection options"
        )
    return value


@pytest.mark.integration
def test_readiness_against_local_postgres(monkeypatch):
    if os.environ.get("CAREERSCOUT_TEST_POSTGRES") != "1":
        pytest.skip(
            "Set CAREERSCOUT_TEST_POSTGRES=1 to opt in to local PostgreSQL checks"
        )

    try:
        test_url = isolated_test_url(
            os.environ.get("CAREERSCOUT_TEST_DATABASE_URL", "")
        )
    except ValueError as exc:
        pytest.fail(str(exc), pytrace=False)

    monkeypatch.setenv("DATABASE_URL", test_url)
    get_settings.cache_clear()
    database.get_engine.cache_clear()
    engine = database.get_engine()
    try:
        with TestClient(app) as client:
            response = client.get("/ready")
        assert response.status_code == 200
        assert response.json() == {"status": "ready"}
    finally:
        engine.dispose()
        database.get_engine.cache_clear()
        get_settings.cache_clear()


@pytest.mark.parametrize(
    "url",
    [
        "",
        "postgresql://careerscout_test:placeholder@db.example.org:55432/careerscout_test",
        "postgresql://careerscout_test:placeholder@127.0.0.1:5432/careerscout_test",
        "postgresql://careerscout:placeholder@127.0.0.1:55432/careerscout",
        "postgresql://careerscout_test:placeholder@127.0.0.1:55432/careerscout_test?sslmode=require",
    ],
    ids=["missing", "remote", "default-port", "development-database", "options"],
)
def test_isolated_test_url_rejects_unsafe_config(url):
    with pytest.raises(
        ValueError, match="CAREERSCOUT_TEST_DATABASE_URL|dedicated loopback"
    ):
        isolated_test_url(url)
