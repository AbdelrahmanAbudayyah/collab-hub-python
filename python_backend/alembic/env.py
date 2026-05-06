from logging.config import fileConfig
from sqlalchemy import create_engine, pool
from alembic import context

from app.config import settings
from app.database import Base
import app.models  # noqa: F401 — ensure all models are registered on Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

# Alembic uses sync pymysql — derive sync URL from the async-capable DB_URL
_sync_url = settings.db_url
if "aiomysql" in _sync_url:
    _sync_url = _sync_url.replace("mysql+aiomysql://", "mysql+pymysql://", 1)


def run_migrations_offline() -> None:
    context.configure(
        url=_sync_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = create_engine(_sync_url, poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
