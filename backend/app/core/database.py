from collections.abc import Iterator
from functools import cache

from sqlalchemy import Engine, MetaData, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import database_connect_args, get_settings

APP_SCHEMA = "careerscout"


class Base(DeclarativeBase):
    metadata = MetaData(schema=APP_SCHEMA)


@cache
def get_engine() -> Engine:
    url = get_settings().database_url
    return create_engine(
        url,
        connect_args=database_connect_args(url),
        pool_size=2,
        max_overflow=0,
        pool_timeout=5,
        pool_recycle=300,
        pool_pre_ping=True,
        hide_parameters=True,
    )


@cache
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine())


def get_session() -> Iterator[Session]:
    """Close the session on exit. Callers own commits."""
    with get_session_factory()() as session:
        yield session


def check_database() -> None:
    with get_engine().connect() as connection:
        connection.execute(text("SELECT 1"))
