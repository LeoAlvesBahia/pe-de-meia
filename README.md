# Pé de Meia

Track monthly income and expenses. "Pé de meia" is Brazilian for money set aside for the future.

## Status

v0 is done: an API you use through its `/docs` page.

- [x] Create a transaction
- [x] List a month's transactions
- [x] Delete a transaction
- [x] Edit a transaction
- [x] Month summary (income, expenses, balance)

Next comes a web frontend. Later, the app is split into services, with Keycloak, Kafka, Kubernetes and AWS.

## Stack

Python 3.15, FastAPI, SQLAlchemy (async), Alembic, PostgreSQL, uv, Ruff, pytest, Testcontainers, Docker Compose, GitHub Actions.

Built with Claude Code.

## Run it

You need uv and Docker.

```
docker compose up -d
cd services/api
cp .env.example .env
uv run alembic upgrade head
uv run uvicorn pe_de_meia.main:app --reload
```

Then open http://127.0.0.1:8000/docs. Amounts are in cents: R$ 15,00 is `1500`.

## Tests

```
cd services/api
uv run pytest
```

The tests start their own PostgreSQL container, so Docker must be running.

## License

AGPL-3.0
