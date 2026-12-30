import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from pe_de_meia.db import get_session
from pe_de_meia.models import User
from pe_de_meia.schemas import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])

password_hasher = PasswordHash.recommended()


@router.post(
    "/first",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_403_FORBIDDEN: {"description": "Registration is closed"}},
)
async def create_first_user(
    data: UserCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRead:
    existing_user = await session.scalar(select(User).limit(1))
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Registration is closed"
        )
    password_hash = await asyncio.to_thread(password_hasher.hash, data.password)
    user = User(
        username=data.username,
        password_hash=password_hash,
        is_admin=True,
    )
    session.add(user)
    await session.commit()
    return UserRead.model_validate(user)
