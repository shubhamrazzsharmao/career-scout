from functools import cache
from pathlib import Path

from pydantic import Field, SecretStr, ValidationError, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL, make_url
from sqlalchemy.exc import ArgumentError

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"
LOOPBACK_HOSTS = {"127.0.0.1", "::1"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    database_url_override: SecretStr | None = Field(
        default=None, validation_alias="DATABASE_URL", exclude=True
    )
    postgres_db: str | None = None
    postgres_user: str | None = None
    postgres_password: SecretStr | None = None
    postgres_port: int | str = 5432

    @model_validator(mode="after")
    def validate_database_config(self) -> "Settings":
        self.database_url
        return self

    @property
    def database_url(self) -> URL:
        if self.database_url_override:
            return parse_database_url(self.database_url_override.get_secret_value())

        if not (self.postgres_db and self.postgres_user and self.postgres_password):
            raise ValueError(
                "Local PostgreSQL requires POSTGRES_DB, POSTGRES_USER and POSTGRES_PASSWORD"
            )

        try:
            port = int(self.postgres_port)
        except ValueError:
            raise ValueError("POSTGRES_PORT must be between 1 and 65535") from None
        if not 1 <= port <= 65535:
            raise ValueError("POSTGRES_PORT must be between 1 and 65535")

        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host="127.0.0.1",
            port=port,
            database=self.postgres_db,
        )


def parse_database_url(value: str) -> URL:
    try:
        url = make_url(value)
    except (ArgumentError, ValueError):
        raise ValueError("DATABASE_URL is not a valid PostgreSQL URL") from None
    if url.drivername not in {"postgresql", "postgresql+psycopg"}:
        raise ValueError("DATABASE_URL must use postgresql or postgresql+psycopg")
    if not (url.host and url.database and url.username and url.password):
        raise ValueError(
            "DATABASE_URL requires a host, database, username and password"
        )
    if url.port is not None and not 1 <= url.port <= 65535:
        raise ValueError("DATABASE_URL port must be between 1 and 65535")
    port = url.port or 5432
    if (
        url.host.lower().rstrip(".").endswith((".pooler.supabase.com", ".supabase.co"))
        and port != 5432
    ):
        raise ValueError(
            "Supabase DATABASE_URL must use Direct or Session mode on port 5432"
        )

    if set(url.query) - {"sslmode", "sslrootcert"} or any(
        not isinstance(item, str) or not item for item in url.query.values()
    ):
        raise ValueError(
            "DATABASE_URL only accepts single sslmode and sslrootcert options"
        )
    sslmode = url.query.get("sslmode")
    if url.host.lower() == "localhost":
        url = url.set(host="127.0.0.1")
    if url.host not in LOOPBACK_HOSTS:
        if sslmode is None:
            url = url.update_query_dict({"sslmode": "require"})
        elif sslmode not in {"require", "verify-ca", "verify-full"}:
            raise ValueError(
                "Remote DATABASE_URL requires sslmode=require, verify-ca or verify-full"
            )
    elif sslmode is not None and sslmode not in {
        "disable",
        "allow",
        "prefer",
        "require",
        "verify-ca",
        "verify-full",
    }:
        raise ValueError("DATABASE_URL has an unsupported sslmode")
    return url.set(drivername="postgresql+psycopg", port=port)


def database_connect_args(url: URL) -> dict[str, str | int]:
    args: dict[str, str | int] = {"connect_timeout": 5, "gssencmode": "disable"}
    if url.host in LOOPBACK_HOSTS:
        # Override libpq's PGHOSTADDR so local tests cannot be redirected.
        args["hostaddr"] = url.host
    return args


@cache
def get_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        raise RuntimeError(str(exc)) from None
