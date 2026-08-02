from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class ExpenseCreate(BaseModel):
    amount: Decimal
    date: date
    category: str
    description: str | None = None
