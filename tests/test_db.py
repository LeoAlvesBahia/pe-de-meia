import pytest
from sqlalchemy import text

from pe_de_meia.db import get_session


@pytest.mark.usefixtures("database_url")
async def test_session_runs_a_query() -> None:
    async for session in get_session():
        result = await session.execute(text("SELECT 1"))

        assert result.scalar_one() == 1
