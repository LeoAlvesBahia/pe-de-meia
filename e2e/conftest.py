import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# -p gives this copy of the app its own name, so it gets its own containers and
# an empty database.
COMPOSE = ["docker", "compose", "-p", "pe-de-meia-e2e"]
COMPOSE += ["-f", "compose.yaml", "-f", "e2e/compose.yaml"]


@pytest.fixture(scope="session")
def base_url() -> Iterator[str]:
    try:
        subprocess.run([*COMPOSE, "up", "--wait", "--build"], cwd=ROOT, check=True)
        yield "http://localhost:8081"
    finally:
        subprocess.run([*COMPOSE, "down", "-v"], cwd=ROOT, check=True)
