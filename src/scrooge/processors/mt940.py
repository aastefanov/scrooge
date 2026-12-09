import json
import os
from collections import defaultdict
from typing import Any, no_type_check, IO

import mt940

from scrooge.models import Statement, Statements, Transaction
from scrooge.proctypes import StatementProcessor

UNICREDIT_F86_CODES = {
    "00": "type",
    "10": "batch_number",
    "20": "description2",
    "21": "payment_reason",
    "22": "payment_reason",
    "23": "payment_reason",
    "24": "payment_reason",
    "25": "payment_reason",
    "26": "payment_reason",
    "27": "payment_reason",
    "30": "counterparty_bic",
    "31": "counterparty_iban",
    "32": "counterparty_name",
    "33": "counterparty_name",
}


def unicredit_field86(
    transactions: mt940.models.Transactions,
    tag: mt940.tags.Tag,  # type: ignore[unused-parameter]
    tag_dict: dict[str, Any],
    result: dict[str, Any],  # type: ignore[unused-parameter]
) -> dict[str, Any]:
    iban = transactions.data.get("account_identification", {})
    if iban[0:2] != "BG" or iban[4:8] != "UNCR":
        return tag_dict

    unicredit = {}

    separator = tag_dict["transaction_details"][3]
    code, *details = tag_dict["transaction_details"].split(separator)

    unicredit["code"] = code

    coded = defaultdict(str)
    for s in details:
        coded[UNICREDIT_F86_CODES[s[0:2]]] += s[2:]

    unicredit.update(coded)

    del tag_dict["transaction_details"]

    return {**tag_dict, "custom": unicredit}

# Pydantic handles this
@no_type_check
def reparse_transaction(t: mt940.models.Transaction):
    return Transaction(
        amount=t.data.get("amount", {}).amount,
        id=t.data.get("id", None),
        bank_reference=t.data.get("bank_reference", None),
        date=t.data.get("date", None),
        customer_reference=t.data.get("customer_reference", None),
        extra_details=t.data.get("extra_details", None),
        funds_code=t.data.get("funds_code", None),
        status=t.data.get("status", None),

        code=t.data.get('custom', {}).get('code', None),
        type=t.data.get('custom', {}).get('type', None),
        payment_reason=t.data.get('custom', {}).get('payment_reason', None),
        counterparty_bic=t.data.get('custom', {}).get('counterparty_bic', None),
        counterparty_iban=t.data.get('custom', {}).get('counterparty_iban', None),
        counterparty_name=t.data.get('custom', {}).get('counterparty_name', None),
    )

def reparse_statement(s: mt940.models.Transactions):
    return Statement(
        account_identification=s.data.get("account_identification", {}),
        transaction_reference=s.data.get("transaction_reference", {}),
        statement_number=s.data.get("statement_number", {}),
        sequence_number=s.data.get("sequence_number", {}),
        closing_balance=s.data.get("final_closing_balance", {}).amount.amount,
        closing_date=s.data.get("final_closing_balance", {}).date,
        available_balance=s.data.get("available_balance", {}).amount.amount,
        available_date=s.data.get("available_balance", {}).date,
        opening_balance=s.data.get("final_opening_balance", {}).amount.amount,
        opening_date=s.data.get("final_opening_balance", {}).date,
        transactions=[reparse_transaction(x) for x in s.transactions],
    )

class MT940Processor(StatementProcessor):
    def parse(self, obj: str | bytes | os.PathLike[str] | int | IO[str] | IO[bytes]) -> Statements:
        tags = []
        processors = {"post_transaction_details": [unicredit_field86]}

        raw = mt940.parse_statements(
            obj, tags={tag.id: tag for tag in tags}, processors=processors  # ty: ignore[invalid-argument-type]
        )

        return Statements([reparse_statement(s) for s in raw])