import datetime
import uuid
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from pe_de_meia.models import Kind


class TransactionCreate(BaseModel):
    # In cents: R$ 12.34 is 1234.
    amount: int = Field(gt=0)
    kind: Kind
    date: datetime.date
    description: str | None = None


class TransactionRead(TransactionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID


class MonthSummary(BaseModel):
    month: str
    # In cents, like amount. balance is income minus expenses.
    income: int
    expenses: int
    balance: int


class UserCreate(BaseModel):
    username: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=2, max_length=50)
    ]
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    username: str
    is_admin: bool


class LoginRequest(BaseModel):
    username: Annotated[str, StringConstraints(strip_whitespace=True)]
    password: str = Field(max_length=128)
    remember_me: bool = False
