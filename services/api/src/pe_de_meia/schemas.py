import datetime
import uuid
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from pe_de_meia.models import Kind


class TransactionIn(BaseModel):
    # In cents: R$ 12.34 is 1234.
    amount: int = Field(gt=0)
    kind: Kind
    date: datetime.date
    description: str | None = None


class TransactionOut(TransactionIn):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID


class MonthSummaryOut(BaseModel):
    month: str
    # In cents, like amount. balance is income minus expenses.
    income: int
    expenses: int
    balance: int


class UserIn(BaseModel):
    username: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=2, max_length=50)
    ]
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    username: str
    is_admin: bool


class LoginIn(BaseModel):
    username: Annotated[str, StringConstraints(strip_whitespace=True)]
    password: str = Field(max_length=128)
    remember_me: bool = False
