import os
from collections.abc import AsyncGenerator, Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from httpx2 import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from pe_de_meia.db import get_session
from pe_de_meia.main import app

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


@pytest.fixture
async def make_session(
    database_url: str,
) -> AsyncGenerator[async_sessionmaker[AsyncSession]]:
    """Opens sessions on the test database. Every test starts with empty tables."""
    # A new engine per test: each test runs in its own event loop, and SQLAlchemy
    # says not to share an engine between loops.
    engine = create_async_engine(database_url)
    yield async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.execute(text("TRUNCATE transactions, users"))
    await engine.dispose()


@pytest.fixture
async def client(
    make_session: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncClient]:
    """Sends requests straight to the app, which uses the test database."""

    async def get_test_session() -> AsyncGenerator[AsyncSession]:
        async with make_session() as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
