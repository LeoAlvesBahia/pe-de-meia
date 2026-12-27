import datetime
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from pe_de_meia.db import get_session
from pe_de_meia.models import Kind, Transaction
from pe_de_meia.schemas import MonthSummary, TransactionCreate, TransactionRead

router = APIRouter(prefix="/transactions", tags=["transactions"])

# A month as year and month: 2026-12.
MONTH_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"


def month_bounds(month: str) -> tuple[datetime.date, datetime.date]:
    """The first day of the month, and the first day of the month after it."""
    first_day = datetime.date.fromisoformat(f"{month}-01")
    if first_day.month == 12:
        next_month = datetime.date(first_day.year + 1, 1, 1)
    else:
        next_month = datetime.date(first_day.year, first_day.month + 1, 1)
    return first_day, next_month


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_transaction(
    data: TransactionCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TransactionRead:
    transaction = Transaction(
        amount=data.amount,
        kind=data.kind,
        date=data.date,
        description=data.description,
    )
    session.add(transaction)
    await session.commit()
    return TransactionRead.model_validate(transaction)


@router.get("")
async def list_transactions(
    month: Annotated[str, Query(pattern=MONTH_PATTERN)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[TransactionRead]:
    first_day, next_month = month_bounds(month)
    query = (
        select(Transaction)
        .where(Transaction.date >= first_day, Transaction.date < next_month)
        # The id breaks ties: UUID v7 ids are in the order they were created.
        .order_by(Transaction.date, Transaction.id)
    )
    transactions = await session.scalars(query)
    return [TransactionRead.model_validate(t) for t in transactions]


@router.get("/summary")
async def month_summary(
    month: Annotated[str, Query(pattern=MONTH_PATTERN)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MonthSummary:
    first_day, next_month = month_bounds(month)
    query = (
        select(Transaction.kind, func.sum(Transaction.amount))
        .where(Transaction.date >= first_day, Transaction.date < next_month)
        .group_by(Transaction.kind)
    )
    result = await session.execute(query)
    totals = {kind: total for kind, total in result}
    income = totals.get(Kind.income, 0)
    expenses = totals.get(Kind.expense, 0)
    return MonthSummary(
        month=month, income=income, expenses=expenses, balance=income - expenses
    )


@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Transaction not found"}},
)
async def delete_transaction(
    transaction_id: uuid.UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> None:
    transaction = await session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )
    await session.delete(transaction)
    await session.commit()


@router.put(
    "/{transaction_id}",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Transaction not found"}},
)
async def edit_transaction(
    transaction_id: uuid.UUID,
    data: TransactionCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TransactionRead:
    transaction = await session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )
    transaction.amount = data.amount
    transaction.kind = data.kind
    transaction.date = data.date
    transaction.description = data.description
    await session.commit()
    return TransactionRead.model_validate(transaction)
