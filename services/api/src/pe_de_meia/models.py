import datetime
import enum
import secrets
import uuid

from sqlalchemy import CheckConstraint, Enum, Index, MetaData, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Fixed names for constraints, so later migrations can find and change them.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class Kind(enum.StrEnum):
    income = "income"
    expense = "expense"


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (CheckConstraint("amount > 0", name="amount_positive"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    # In cents: R$ 12.34 is 1234.
    amount: Mapped[int]
    kind: Mapped[Kind] = mapped_column(
        Enum(Kind, native_enum=False, create_constraint=True)
    )
    date: Mapped[datetime.date]
    description: Mapped[str | None]


class User(Base):
    __tablename__ = "users"
    # "Sabrina" and "sabrina" are the same person, so only one of them can exist.
    __table_args__ = (
        Index("uq_users_username_lower", text("lower(username)"), unique=True),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    username: Mapped[str]
    password_hash: Mapped[str]
    is_admin: Mapped[bool]
    # Signs this person's logins. A new key ends all the old ones.
    token_key: Mapped[str] = mapped_column(default=secrets.token_hex)
