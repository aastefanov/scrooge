import datetime
from decimal import Decimal

import pydantic
import sqlmodel
from sqlmodel._compat import SQLModelConfig


class Amount(sqlmodel.SQLModel):
    model_config = SQLModelConfig(extra="forbid")
    amount: Decimal
    currency: str


class Balance(sqlmodel.SQLModel):
    model_config = SQLModelConfig(extra="forbid")
    amount: Amount
    date: datetime.date
    status: str

class Account(sqlmodel.SQLModel):
    bic: str
    iban: str
    name: str

class Transaction(sqlmodel.SQLModel):
    model_config = SQLModelConfig(extra="forbid")
    amount: Decimal
    # amount: Amount
    id: str
    bank_reference: str
    date: datetime.date
    customer_reference: str
    extra_details: str
    funds_code: str | None
    status: str

    type: str
    code: str

    payment_reason: str
    counterparty: Account


class Statement(sqlmodel.SQLModel):
    model_config = SQLModelConfig(extra="forbid")
    account_identification: str
    transaction_reference: str
    statement_number: str
    sequence_number: str | None = None
    opening_balance: Decimal
    opening_date: datetime.date

    available_balance: Decimal
    available_date: datetime.date

    closing_balance: Decimal
    closing_date: datetime.date
    transactions: list[Transaction]


Statements = pydantic.RootModel[list[Statement]]
