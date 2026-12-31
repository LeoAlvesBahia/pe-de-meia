import asyncio
import datetime
import uuid
from typing import Annotated

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from pe_de_meia.db import get_session
from pe_de_meia.models import User
from pe_de_meia.schemas import LoginRequest, UserRead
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


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def log_out(response: Response) -> None:
    response.delete_cookie("login")


async def get_current_user(
    session: Annotated[AsyncSession, Depends(get_session)],
    login: Annotated[str | None, Cookie()] = None,
) -> User:
    not_logged_in = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Not logged in"
    )
    if login is None:
        raise not_logged_in
    try:
        # Not checked yet: we need the id to find the key that checks it.
        unchecked = jwt.decode(login, options={"verify_signature": False})
        user_id = uuid.UUID(str(unchecked.get("sub")))
        user = await session.get(User, user_id)
        if user is None:
            raise not_logged_in
        jwt.decode(login, user.token_key, algorithms=["HS256"])
    except jwt.InvalidTokenError, ValueError:
        raise not_logged_in from None
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get(
    "/me", responses={status.HTTP_401_UNAUTHORIZED: {"description": "Not logged in"}}
)
async def who_am_i(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)
