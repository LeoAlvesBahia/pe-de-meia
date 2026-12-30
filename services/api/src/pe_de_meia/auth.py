import asyncio
import datetime
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from pe_de_meia.db import get_session
from pe_de_meia.models import User
from pe_de_meia.schemas import LoginRequest
from pe_de_meia.users import password_hasher

router = APIRouter(prefix="/auth", tags=["auth"])

# Checked when the username doesn't exist, so the answer takes the same time.
FAKE_HASH = password_hasher.hash("not a real password")


@router.post(
    "/login",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Wrong username or password"}
    },
)
async def log_in(
    data: LoginRequest,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> None:
    same_username = func.lower(User.username) == func.lower(data.username)
    user = await session.scalar(select(User).where(same_username))

    password_hash = user.password_hash if user else FAKE_HASH
    is_right_password = await asyncio.to_thread(
        password_hasher.verify, data.password, password_hash
    )
    if user is None or not is_right_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong username or password",
        )

    duration = datetime.timedelta(days=7 if data.remember_me else 1)
    expires_at = datetime.datetime.now(datetime.UTC) + duration
    content = {"sub": str(user.id), "exp": expires_at}
    token = jwt.encode(content, user.token_key, algorithm="HS256")
    response.set_cookie(
        "login",
        token,
        # Without a date, the browser deletes the cookie when it closes.
        expires=expires_at if data.remember_me else None,
        httponly=True,
    )
