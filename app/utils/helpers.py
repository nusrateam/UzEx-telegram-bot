import re
from typing import Optional


def clean_text(text: Optional[str]) -> Optional[str]:
    if not text:
        return None
    return " ".join(text.split())


def format_price(price: Optional[float], currency: str = "UZS") -> str:
    if price is None:
        return "Nomalum"
    return f"{price:,.2f} {currency}"


def format_date(dt) -> str:
    if not dt:
        return "Nomalum"
    if hasattr(dt, "strftime"):
        return dt.strftime("%d.%m.%Y %H:%M")
    return str(dt)


def extract_source_id_from_url(url: str) -> Optional[str]:
    match = re.search(r"/(\d+)(?:/|$)", url)
    if match:
        return match.group(1)
    return None
