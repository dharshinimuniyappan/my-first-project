from typing import Optional


def normalize_text(value: Optional[str]) -> str:
    if value is None:
        return ""

    return " ".join(str(value).strip().split())
