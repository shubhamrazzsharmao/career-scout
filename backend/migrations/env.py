from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool
from sqlalchemy.schema import CreateSchema

from app.core.config import database_connect_args, get_settings
from app.core.database import APP_SCHEMA, Base


def include_name(name, type_, _parent_names):
    return type_ != "schema" or name == APP_SCHEMA


def include_object(obj, _name, type_, _reflected, _compare_to):
    return type_ != "table" or obj.schema == APP_SCHEMA


def run_migrations(**connection_options) -> None:
    context.configure(
        **connection_options,
        target_metadata=Base.metadata,
        version_table_schema=APP_SCHEMA,
        include_schemas=True,
        include_name=include_name,
        include_object=include_object,
    )
    with context.begin_transaction():
        if context.get_x_argument(as_dictionary=True).get("bootstrap_schema") == "1":
            context.execute(CreateSchema(APP_SCHEMA, if_not_exists=True))
        context.run_migrations()


def run_migrations_online() -> None:
    url = get_settings().database_url
    try:
        engine = create_engine(
            url,
            poolclass=NullPool,
            connect_args=database_connect_args(url),
            hide_parameters=True,
        )
        try:
            with engine.connect() as connection:
                run_migrations(connection=connection)
        finally:
            engine.dispose()
    except SQLAlchemyError:
        raise SystemExit(
            "Database migration failed. Check PostgreSQL connectivity, TLS settings "
            "and permissions for the careerscout schema."
        ) from None


if context.is_offline_mode():
    run_migrations(url=get_settings().database_url, literal_binds=True)
else:
    run_migrations_online()
