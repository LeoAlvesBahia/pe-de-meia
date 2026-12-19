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


async def test_list_transactions_returns_only_that_month_oldest_first(
    client: AsyncClient,
) -> None:
    # Saved out of order, with one day on each side of December.
    for date, description in [
        ("2026-12-20", "Rent"),
        ("2026-11-30", "Last day of November"),
        ("2026-12-01", "Salary"),
        ("2027-01-01", "First day of January"),
    ]:
        await client.post(
            "/transactions",
            json={
                "amount": 1000,
                "kind": "expense",
                "date": date,
                "description": description,
            },
        )

    response = await client.get("/transactions", params={"month": "2026-12"})

    assert response.status_code == 200
    descriptions = [transaction["description"] for transaction in response.json()]
    assert descriptions == ["Salary", "Rent"]


async def test_list_transactions_rejects_an_invalid_month(client: AsyncClient) -> None:
    response = await client.get("/transactions", params={"month": "2026-13"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "month"]


async def test_delete_transaction_removes_it(
    client: AsyncClient, make_session: async_sessionmaker[AsyncSession]
) -> None:
    created = await client.post(
        "/transactions",
        json={"amount": 1500, "kind": "expense", "date": "2026-12-15"},
    )
    transaction_id = created.json()["id"]

    response = await client.delete(f"/transactions/{transaction_id}")

    assert response.status_code == 204
    async with make_session() as session:
        deleted = await session.get(Transaction, uuid.UUID(transaction_id))
    assert deleted is None


async def test_delete_transaction_returns_404_for_an_unknown_id(
    client: AsyncClient,
) -> None:
    response = await client.delete(f"/transactions/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"


async def test_edit_transaction_replaces_it(
    client: AsyncClient, make_session: async_sessionmaker[AsyncSession]
) -> None:
    created = await client.post(
        "/transactions",
        json={
            "amount": 1500,
            "kind": "expense",
            "date": "2026-12-15",
            "description": "Groceries",
        },
    )
    transaction_id = created.json()["id"]

    response = await client.put(
        f"/transactions/{transaction_id}",
        json={"amount": 2500, "kind": "income", "date": "2026-12-20"},
    )

    assert response.status_code == 200
    assert response.json()["amount"] == 2500
    async with make_session() as session:
        saved = await session.get(Transaction, uuid.UUID(transaction_id))
    assert saved is not None
    assert saved.amount == 2500
    assert saved.kind == Kind.income
    assert saved.date == datetime.date(2026, 12, 20)
    assert saved.description is None


async def test_edit_transaction_returns_404_for_an_unknown_id(
    client: AsyncClient,
) -> None:
    response = await client.put(
        f"/transactions/{uuid.uuid4()}",
        json={"amount": 2500, "kind": "income", "date": "2026-12-20"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"


async def test_month_summary_totals_only_that_month(client: AsyncClient) -> None:
    # One day on each side of December is left out.
    for amount, kind, date in [
        (500000, "income", "2026-12-05"),
        (120000, "expense", "2026-12-10"),
        (60000, "expense", "2026-12-31"),
        (99999, "expense", "2026-11-30"),
        (77777, "income", "2027-01-01"),
    ]:
        await client.post(
            "/transactions", json={"amount": amount, "kind": kind, "date": date}
        )

    response = await client.get("/transactions/summary", params={"month": "2026-12"})

    assert response.status_code == 200
    assert response.json() == {
        "month": "2026-12",
        "income": 500000,
        "expenses": 180000,
        "balance": 320000,
    }


async def test_month_summary_of_an_empty_month_is_zeros(client: AsyncClient) -> None:
    response = await client.get("/transactions/summary", params={"month": "2026-12"})

    assert response.status_code == 200
    assert response.json() == {
        "month": "2026-12",
        "income": 0,
        "expenses": 0,
        "balance": 0,
    }
