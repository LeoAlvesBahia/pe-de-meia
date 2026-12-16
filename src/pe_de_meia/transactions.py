from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from pe_de_meia.db import get_session
from pe_de_meia.models import Transaction
from pe_de_meia.schemas import TransactionCreate, TransactionRead

router = APIRouter(prefix="/transactions", tags=["transactions"])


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
