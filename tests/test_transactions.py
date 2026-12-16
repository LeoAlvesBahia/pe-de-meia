import datetime
import uuid

from httpx2 import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from pe_de_meia.models import Kind, Transaction


async def test_create_transaction_saves_it(
    client: AsyncClient, make_session: async_sessionmaker[AsyncSession]
) -> None:
    response = await client.post(
        "/transactions",
        json={
            "amount": 1500,
            "kind": "expense",
            "date": "2026-12-15",
            "description": "Groceries",
        },
    )

    assert response.status_code == 201
    created = response.json()
    assert created["amount"] == 1500
    assert created["kind"] == "expense"
    assert created["date"] == "2026-12-15"
    assert created["description"] == "Groceries"

    async with make_session() as session:
        saved = await session.get(Transaction, uuid.UUID(created["id"]))
    assert saved is not None
    assert saved.amount == 1500
    assert saved.kind == Kind.expense
    assert saved.date == datetime.date(2026, 12, 15)
    assert saved.description == "Groceries"


async def test_create_transaction_rejects_amount_zero(client: AsyncClient) -> None:
    response = await client.post(
        "/transactions",
        json={"amount": 0, "kind": "expense", "date": "2026-12-15"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "amount"]


async def test_create_transaction_rejects_unknown_kind(client: AsyncClient) -> None:
    response = await client.post(
        "/transactions",
        json={"amount": 1500, "kind": "salary", "date": "2026-12-15"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "kind"]
