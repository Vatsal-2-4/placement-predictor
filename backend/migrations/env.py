from alembic import context
from sqlalchemy import create_engine

from backend.app.main import DATABASE_URL, Base
import os


def migrate():
    engine = create_engine(os.environ.get("MIGRATION_DATABASE_URL") or DATABASE_URL)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


migrate()
