from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


@pytest.mark.usefixtures("database_url")
def test_migrations_match_the_models() -> None:
    # Fails when a model changes without a new migration.
    command.check(Config(ALEMBIC_INI))
