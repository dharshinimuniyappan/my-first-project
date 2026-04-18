import re
from decimal import Decimal, InvalidOperation
from typing import Optional, Union

CURRENCY_CLEANER = re.compile(r"[^0-9\.\-]")


def normalize_amount(value: Optional[Union[str, int, float, Decimal]]) -> Optional[Decimal]:
    if value is None:
        return None

    if isinstance(value, Decimal):
        return value

    text = str(value).strip()
    if text == "":
        return None

    text = CURRENCY_CLEANER.sub("", text)
    if text in {"", ".", "-", "-."}:
        return None

    try:
        return Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Cannot parse amount from {value!r}")
