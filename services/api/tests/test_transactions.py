import datetime
import uuid

from httpx2 import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from pe_de_meia.models import Kind, Transaction


async def test_create_transaction_saves_it(
    client: AsyncClient, make_session: async_sessionmaker[AsyncSession]
) -> None:
    # 1822-09-07: Brazil becomes independent.
    response = await client.post(
        "/transactions",
        json={
            "amount": 1500,
            "kind": "expense",
            "date": "1822-09-07",
            "description": "Groceries",
        },
    )

    assert response.status_code == 201
    created = response.json()
    assert created["amount"] == 1500
    assert created["kind"] == "expense"
    assert created["date"] == "1822-09-07"
    assert created["description"] == "Groceries"

    async with make_session() as session:
        saved = await session.get(Transaction, uuid.UUID(created["id"]))
    assert saved is not None
    assert saved.amount == 1500
    assert saved.kind == Kind.expense
    assert saved.date == datetime.date(1822, 9, 7)
    assert saved.description == "Groceries"


async def test_create_transaction_rejects_amount_zero(client: AsyncClient) -> None:
    # 1930-04-06: Gandhi breaks the salt law, against the salt tax.
    response = await client.post(
        "/transactions",
        json={"amount": 0, "kind": "expense", "date": "1930-04-06"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "amount"]


async def test_create_transaction_rejects_unknown_kind(client: AsyncClient) -> None:
    # 1943-05-01: the CLT, Brazil's labor law, is signed.
    response = await client.post(
        "/transactions",
        json={"amount": 1500, "kind": "salary", "date": "1943-05-01"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "kind"]


async def test_list_transactions_returns_only_that_month_oldest_first(
    client: AsyncClient,
) -> None:
    # July 1994: the real starts on the 1st, Brazil wins the World Cup on the 17th.
    # Saved out of order, with one day on each side of July.
    for date, description in [
        ("1994-07-17", "World Cup"),
        ("1994-06-30", "Last day of June"),
        ("1994-07-01", "First day of the real"),
        ("1994-08-01", "First day of August"),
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

    response = await client.get("/transactions", params={"month": "1994-07"})

    assert response.status_code == 200
    descriptions = [transaction["description"] for transaction in response.json()]
    assert descriptions == ["First day of the real", "World Cup"]


async def test_list_transactions_keeps_the_order_after_an_edit(
    client: AsyncClient,
) -> None:
    # 1955-12-01: Rosa Parks refuses to give up her seat.
    transaction = {"amount": 1000, "kind": "expense", "date": "1955-12-01"}
    created = await client.post(
        "/transactions", json={**transaction, "description": "Bus"}
    )
    for description in ["Lunch", "Market"]:
        await client.post(
            "/transactions", json={**transaction, "description": description}
        )

    transaction_id = created.json()["id"]
    await client.put(
        f"/transactions/{transaction_id}",
        json={**transaction, "amount": 2000, "description": "Bus"},
    )

    response = await client.get("/transactions", params={"month": "1955-12"})

    descriptions = [transaction["description"] for transaction in response.json()]
    assert descriptions == ["Bus", "Lunch", "Market"]


async def test_list_transactions_rejects_an_invalid_month(client: AsyncClient) -> None:
    # 1962: the law of the 13th salary, but there is no 13th month.
    response = await client.get("/transactions", params={"month": "1962-13"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "month"]


async def test_delete_transaction_removes_it(
    client: AsyncClient, make_session: async_sessionmaker[AsyncSession]
) -> None:
    # 1989-11-09: the Berlin Wall falls.
    created = await client.post(
        "/transactions",
        json={"amount": 1500, "kind": "expense", "date": "1989-11-09"},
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
    # From 1822-09-07, independence, to 1889-11-15, when the Republic replaces
    # the Empire.
    created = await client.post(
        "/transactions",
        json={
            "amount": 1500,
            "kind": "expense",
            "date": "1822-09-07",
            "description": "Groceries",
        },
    )
    transaction_id = created.json()["id"]

    response = await client.put(
        f"/transactions/{transaction_id}",
        json={"amount": 2500, "kind": "income", "date": "1889-11-15"},
    )

    assert response.status_code == 200
    assert response.json()["amount"] == 2500
    async with make_session() as session:
        saved = await session.get(Transaction, uuid.UUID(transaction_id))
    assert saved is not None
    assert saved.amount == 2500
    assert saved.kind == Kind.income
    assert saved.date == datetime.date(1889, 11, 15)
    assert saved.description is None


async def test_edit_transaction_returns_404_for_an_unknown_id(
    client: AsyncClient,
) -> None:
    response = await client.put(
        f"/transactions/{uuid.uuid4()}",
        json={"amount": 2500, "kind": "income", "date": "1889-11-15"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"


async def test_month_summary_totals_only_that_month(client: AsyncClient) -> None:
    # 1929-10-29: Black Tuesday, in the Wall Street crash.
    # One day on each side of October is left out.
    for amount, kind, date in [
        (500000, "income", "1929-10-01"),
        (120000, "expense", "1929-10-29"),
        (60000, "expense", "1929-10-31"),
        (99999, "expense", "1929-09-30"),
        (77777, "income", "1929-11-01"),
    ]:
        await client.post(
            "/transactions", json={"amount": amount, "kind": kind, "date": date}
        )

    response = await client.get("/transactions/summary", params={"month": "1929-10"})

    assert response.status_code == 200
    assert response.json() == {
        "month": "1929-10",
        "income": 500000,
        "expenses": 180000,
        "balance": 320000,
    }


async def test_month_summary_of_an_empty_month_is_zeros(client: AsyncClient) -> None:
    # July 1969: the first people on the moon.
    response = await client.get("/transactions/summary", params={"month": "1969-07"})

    assert response.status_code == 200
    assert response.json() == {
        "month": "1969-07",
        "income": 0,
        "expenses": 0,
        "balance": 0,
    }
