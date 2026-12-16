import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from testcontainers.community.postgres import PostgresContainer

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    """One real Postgres for the whole test run, with the migrations applied."""
    with PostgresContainer("postgres:19", driver="asyncpg") as postgres:
        url = postgres.get_connection_url()
        # The environment beats .env, so the app uses this database and never
        # a developer's local one.
        os.environ["PE_DE_MEIA_DATABASE_URL"] = url
        command.upgrade(Config(ALEMBIC_INI), "head")
        yield url
