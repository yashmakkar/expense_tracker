from __future__ import annotations

from decimal import Decimal
from typing import Any


def format_indian_number(value: Any, decimal_places: int = 2) -> str:
    amount = Decimal(str(value or 0))
    sign = "-" if amount < 0 else ""
    amount = abs(amount)
    fixed = f"{amount:.{decimal_places}f}"
    whole, fractional = fixed.split(".")

    if len(whole) > 3:
        head = whole[:-3]
        tail = whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join([*groups, tail])

    return f"{sign}{whole}.{fractional}"


def format_currency(value: Any) -> str:
    return f"₹ {format_indian_number(value)}"


def with_currency_column(dataframe, column: str):
    display = dataframe.copy()
    if column in display.columns:
        display[column] = display[column].apply(format_currency)
    return display
