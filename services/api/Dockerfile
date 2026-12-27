FROM ghcr.io/astral-sh/uv:0.13-python3.15-trixie-slim

WORKDIR /app

# The packages first: Docker reuses this step until they change.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY alembic.ini ./
COPY migrations ./migrations
COPY src ./src
RUN uv sync --locked --no-dev

# So uvicorn and alembic run without "uv run".
ENV PATH="/app/.venv/bin:$PATH"

# Don't run the API as root.
USER nobody

# 0.0.0.0 accepts requests from outside the container.
CMD ["uvicorn", "pe_de_meia.main:app", "--host", "0.0.0.0", "--port", "8000"]
