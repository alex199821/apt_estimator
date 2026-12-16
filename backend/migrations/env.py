"""Alembic: runs the migrations in versions/ against the database in db.url() (or the URL given to db.migrate)."""
from alembic import context

from app import db

config = context.config
target_metadata = db.metadata
url = config.get_main_option("sqlalchemy.url") or db.url()


def run_offline():
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_online():
    with db.engine(url).connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_offline() if context.is_offline_mode() else run_online()
