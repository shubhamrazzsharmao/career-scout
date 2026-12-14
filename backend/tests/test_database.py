from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from app.core import database
from app.core.config import Settings, database_connect_args, parse_database_url


def test_settings_read_env_file_and_allow_environment_override(tmp_path, monkeypatch):
    for key in (
        "DATABASE_URL",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_PORT",
    ):
        monkeypatch.delenv(key, raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "POSTGRES_DB=test_db\nPOSTGRES_USER=test_user\nPOSTGRES_PASSWORD='test@:/pass'\n"
        "POSTGRES_PORT=5432\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("POSTGRES_PORT", "55432")

    settings = Settings(_env_file=env_file)
    url = settings.database_url
    assert url.drivername == "postgresql+psycopg"
    assert url.host == "127.0.0.1"
    assert url.port == 55432
    assert url.database == "test_db"
    assert url.password == "test@:/pass"
    assert "test@:/pass" not in str(url)


def test_settings_reject_empty_password_without_displaying_inputs(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("POSTGRES_DB", "test_db")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "")
    monkeypatch.setenv("POSTGRES_PORT", "5432")

    with pytest.raises(ValidationError) as exc:
        Settings(_env_file=None)
    assert "POSTGRES_PASSWORD" in str(exc.value)
    assert "input_value" not in str(exc.value)


@pytest.mark.parametrize("request_fails", [False, True])
def test_session_dependency_exits_context_without_committing(
    monkeypatch, request_fails
):
    session_context = MagicMock()
    session = session_context.__enter__.return_value
    monkeypatch.setattr(
        database, "get_session_factory", lambda: lambda: session_context
    )

    dependency = database.get_session()
    assert next(dependency) is session
    if request_fails:
        with pytest.raises(RuntimeError, match="request failed"):
            dependency.throw(RuntimeError("request failed"))
        assert session_context.__exit__.call_args.args[0] is RuntimeError
    else:
        with pytest.raises(StopIteration):
            next(dependency)
        session_context.__exit__.assert_called_once_with(None, None, None)
    session.commit.assert_not_called()


def test_hosted_url_overrides_local_and_requires_tls(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://postgres.fake:synthetic%40password@"
        "aws-0-example.pooler.supabase.com:5432/postgres\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("POSTGRES_PORT", "invalid-local-port")

    settings = Settings(_env_file=env_file)
    url = settings.database_url
    assert url.drivername == "postgresql+psycopg"
    assert url.port == 5432
    assert url.password == "synthetic@password"
    assert url.query["sslmode"] == "require"
    assert "synthetic" not in repr(settings)

    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://user:placeholder@db.example.org/postgres"
        "?sslmode=verify-full&sslrootcert=%2Ftmp%2Ftest.cer",
    )
    assert Settings(_env_file=env_file).database_url.query == {
        "sslmode": "verify-full",
        "sslrootcert": "/tmp/test.cer",
    }


@pytest.mark.parametrize(
    "url",
    [
        "not-a-url-private-placeholder",
        "postgresql+asyncpg://user:private-placeholder@db.example.org/postgres",
        "postgresql://user:private-placeholder@db.example.org:bad/postgres",
        "postgresql://user:private-placeholder@db.example.org/postgres?sslmode=prefer",
        "postgresql://user:private-placeholder@aws-0-example.pooler.supabase.com:6543/postgres",
        "postgresql://user:private-placeholder@localhost/postgres?host=db.example.org",
        "postgresql://user:private-placeholder@db.example.org/postgres?sslmode=require&sslmode=disable",
    ],
    ids=[
        "malformed",
        "async-driver",
        "bad-port",
        "weak-tls",
        "transaction-pooler",
        "host-override",
        "duplicate-tls",
    ],
)
def test_bad_url_is_rejected_without_disclosing_secret(url, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("POSTGRES_PORT", "5432")
    with pytest.raises(ValidationError) as exc:
        Settings(_env_file=None)
    assert "DATABASE_URL" in str(exc.value)
    assert "private-placeholder" not in str(exc.value)


def test_local_engine_ignores_libpq_hostaddr_override():
    url = parse_database_url("postgresql://user:placeholder@localhost:55432/test")
    assert url.host == "127.0.0.1"
    assert database_connect_args(url)["hostaddr"] == "127.0.0.1"
