import datetime
from decimal import Decimal

import pydantic
import sqlmodel
from sqlalchemy import ForeignKeyConstraint, Column, VARCHAR, null, DECIMAL
from sqlmodel._compat import SQLModelConfig


class Transaction(sqlmodel.SQLModel, table=True):
    __table_args__ = (
        ForeignKeyConstraint(
            ['account_identification','transaction_reference','statement_number', 'sequence_number'],
            ['statement.account_identification', 'statement.transaction_reference', 'statement.statement_number', 'statement.sequence_number'],
        ),
    )

    model_config = SQLModelConfig(extra="forbid")

    account_identification: str = sqlmodel.Field(primary_key=True)
    transaction_reference: str = sqlmodel.Field(primary_key=True)
    statement_number: str = sqlmodel.Field(primary_key=True)
    sequence_number: str | None = sqlmodel.Field(default="N/A", primary_key=True)

    amount: Decimal = sqlmodel.Field(sa_column=Column(DECIMAL(13,5)))
    id: str = sqlmodel.Field(primary_key=True)
    bank_reference: str = sqlmodel.Field(primary_key=True)
    date: datetime.date = sqlmodel.Field(primary_key=True)
    customer_reference: str = sqlmodel.Field(primary_key=True)
    extra_details: str
    funds_code: str | None
    status: str

    type: str
    code: str

    payment_reason: str

    counterparty_iban: str
    counterparty_bic: str
    counterparty_name: str

    statement: Statement  = sqlmodel.Relationship(back_populates='transactions')


class Statement(sqlmodel.SQLModel, table=True):
    model_config = SQLModelConfig(extra="forbid")
    account_identification: str = sqlmodel.Field(primary_key=True)
    transaction_reference: str = sqlmodel.Field(primary_key=True)
    statement_number: str = sqlmodel.Field(primary_key=True)
    sequence_number: str | None = sqlmodel.Field(default="N/A", primary_key=True)
    opening_balance: Decimal = sqlmodel.Field(sa_column=Column(DECIMAL(13,5)))
    opening_date: datetime.date

    available_balance: Decimal= sqlmodel.Field(sa_column=Column(DECIMAL(13,5)))
    available_date: datetime.date

    closing_balance: Decimal= sqlmodel.Field(sa_column=Column(DECIMAL(13,5)))
    closing_date: datetime.date
    transactions: list[Transaction] = sqlmodel.Relationship(back_populates='statement')


Statements = list[Statement]
