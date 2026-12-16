import os
from collections.abc import Iterator

import pytest
from testcontainers.community.postgres import PostgresContainer


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    """One real Postgres for the whole test run."""
    with PostgresContainer("postgres:19", driver="asyncpg") as postgres:
        url = postgres.get_connection_url()
        # The environment beats .env, so the app uses this database and never
        # a developer's local one.
        os.environ["PE_DE_MEIA_DATABASE_URL"] = url
        yield url
