import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field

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
