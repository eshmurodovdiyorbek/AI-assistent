
from logging.config import fileConfig

from sqlalchemy import pool
from alembic import context

from backend.database.connection import Base, engine
import backend.database.models
from backend.database.models.integration_connection import IntegrationConnection



# Alembic konfiguratsiyasi
config = context.config

# Logging sozlamalari
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# SQLAlchemy modellarining metadata ma'lumotlari
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Migrationlarni database bilan ulanmasdan yaratish."""

    url = str(engine.url)

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Migrationlarni database bilan ulab bajarish."""

    connectable = engine

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
