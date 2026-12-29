# Pé de Meia

Manage your own money: record your income and expenses, and see what is left each month. "Pé de meia" is Brazilian for money set aside for the future.

## Status

v0.2: you use the app in the browser. You can:

- Add, edit and delete transactions
- See a month's transactions
- See the month's income, expenses and balance

Amounts are in Brazilian reais (R$) only.

## Stack

Python 3.15, FastAPI, SQLAlchemy (async), Alembic, PostgreSQL, uv, Ruff, pytest, Testcontainers, Playwright, Docker Compose, nginx, GitHub Actions.

Frontend: React, TypeScript, Vite, TanStack Query, Tailwind CSS, Orval, Bun, Oxlint, Vitest.

Built with Claude Code.

## Run it

You need Docker.

```
git clone https://github.com/LeoAlvesBahia/pe-de-meia.git
cd pe-de-meia
docker compose up -d
```

Then open http://localhost:8080.

There is no login yet, so the app only opens on your own computer. Don't put it on the internet.

To update it:

```
git pull
docker compose up -d --build
```

`docker compose down` stops the app and keeps your transactions. With `-v` at the end, it deletes them.

## Develop

You need uv, Docker and Bun.

```
docker compose -f compose.dev.yaml up -d --wait
cd services/api
cp .env.example .env
uv run alembic upgrade head
uv run uvicorn pe_de_meia.main:app --reload
```

Then open http://127.0.0.1:8000/docs. Amounts are in cents: R$ 15,00 is `1500`.

To run the frontend, in a second terminal, from the repo root:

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

The end-to-end tests open the whole app in a real browser. From the repo root:

```
cd e2e
uv run playwright install chromium
uv run pytest
```

They start their own copy of the app, with an empty database, so your transactions are safe.
