from httpx2 import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from pe_de_meia.models import User
from pe_de_meia.users import password_hasher


async def test_only_the_first_person_can_register(
    client: AsyncClient, make_session: async_sessionmaker[AsyncSession]
) -> None:
    sabrina = await client.post(
        "/users/first", json={"username": "Sabrina", "password": "sabrina-password"}
    )
    bruno = await client.post(
        "/users/first", json={"username": "Bruno", "password": "bruno-password"}
    )

    assert sabrina.status_code == 201
    assert bruno.status_code == 403
    async with make_session() as session:
        result = await session.scalars(select(User))
        users = result.all()
    assert len(users) == 1
    assert users[0].username == "Sabrina"
    assert users[0].is_admin
    assert password_hasher.verify("sabrina-password", users[0].password_hash)
