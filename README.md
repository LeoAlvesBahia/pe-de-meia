# Pé de Meia

Track monthly income and expenses. "Pé de meia" is Brazilian for money set aside for the future.

## Status

v0 is done: an API you use through its `/docs` page.

- [x] Create a transaction
- [x] List a month's transactions
- [x] Delete a transaction
- [x] Edit a transaction
- [x] Month summary (income, expenses, balance)

A web frontend is in progress: you can see a month's summary and transactions. Later, the app is split into services, with Keycloak, Kafka, Kubernetes and AWS.

## Stack

Python 3.15, FastAPI, SQLAlchemy (async), Alembic, PostgreSQL, uv, Ruff, pytest, Testcontainers, Docker Compose, GitHub Actions.

Frontend: React, TypeScript, Vite, TanStack Query, Tailwind CSS, Orval, Bun, Oxlint, Vitest.

Built with Claude Code.

## Run it

You need uv, Docker and Bun.

```
docker compose up -d
cd services/api
cp .env.example .env
uv run alembic upgrade head
uv run uvicorn pe_de_meia.main:app --reload
```

Then open http://127.0.0.1:8000/docs. Amounts are in cents: R$ 15,00 is `1500`.

The frontend shows a month's summary and transactions. In a second terminal, from the repo root:

```
cd services/web
bun install
bun run dev
```

Then open http://localhost:5173.

When the API changes, regenerate the frontend's client with the API running:

```
cd services/web
bun run generate-client
```

## Tests

```
cd services/api
uv run pytest
```

The tests start their own PostgreSQL container, so Docker must be running.

The frontend tests, from the repo root:

```
cd services/web
bun run test
```

## License

AGPL-3.0
