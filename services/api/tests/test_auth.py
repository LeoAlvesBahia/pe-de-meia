import datetime

import jwt
import pytest
from httpx2 import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from pe_de_meia.models import User


@pytest.fixture
async def sabrina(
    client: AsyncClient, make_session: async_sessionmaker[AsyncSession]
) -> User:
    """Sabrina has an account, but isn't logged in."""
    await client.post(
        "/users/first", json={"username": "Sabrina", "password": "sabrina-password"}
    )
    async with make_session() as session:
        result = await session.scalars(select(User))
        return result.one()


async def test_right_password_logs_in(client: AsyncClient, sabrina: User) -> None:
    # "sabrina" and "Sabrina" are the same person.
    login = await client.post(
        "/auth/login", json={"username": "sabrina", "password": "sabrina-password"}
    )
    me = await client.get("/auth/me")

    assert login.status_code == 204
    assert me.status_code == 200
    assert me.json()["username"] == "Sabrina"


@pytest.mark.parametrize(
    ("username", "password"),
    [("Sabrina", "wrong-password"), ("Bruno", "sabrina-password")],
)
async def test_wrong_username_or_password(
    client: AsyncClient, sabrina: User, username: str, password: str
) -> None:
    login = await client.post(
        "/auth/login", json={"username": username, "password": password}
    )
    me = await client.get("/auth/me")

    assert login.status_code == 401
    assert me.status_code == 401


async def test_jwt_signed_with_another_key(client: AsyncClient, sabrina: User) -> None:
    tomorrow = datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=1)
    content = {"sub": str(sabrina.id), "exp": tomorrow}
    another_key = "0" * 64
    token = jwt.encode(content, another_key, algorithm="HS256")
    client.cookies.set("login", token)

    me = await client.get("/auth/me")

    assert me.status_code == 401


async def test_expired_jwt(client: AsyncClient, sabrina: User) -> None:
    # 2000-01-01: the world survives the Y2K bug.
    expired_at = datetime.datetime(2000, 1, 1, tzinfo=datetime.UTC)
    content = {"sub": str(sabrina.id), "exp": expired_at}
    token = jwt.encode(content, sabrina.token_key, algorithm="HS256")
    client.cookies.set("login", token)

    me = await client.get("/auth/me")

    assert me.status_code == 401


async def test_log_out(client: AsyncClient, sabrina: User) -> None:
    await client.post(
        "/auth/login", json={"username": "Sabrina", "password": "sabrina-password"}
    )
    before = await client.get("/auth/me")
    logout = await client.post("/auth/logout")
    after = await client.get("/auth/me")

    assert before.status_code == 200
    assert logout.status_code == 204
    assert after.status_code == 401
