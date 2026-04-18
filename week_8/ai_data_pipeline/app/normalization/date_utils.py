from datetime import datetime, date
from typing import Optional

DATE_FORMATS = [
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%m/%d/%Y",
    "%Y/%m/%d",
    "%d-%m-%Y",
    "%b %d, %Y",
    "%B %d, %Y",
]


def normalize_date(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None

    if isinstance(value, (date, datetime)):
        return value.date().isoformat()

    text = str(value).strip()
    if text == "":
        return None

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue

    try:
        return datetime.fromisoformat(text).date().isoformat()
    except ValueError:
        raise ValueError(f"Cannot parse date from {value!r}")
