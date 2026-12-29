from typing import Literal

from pydantic import BaseModel


class CurrencyConversion(BaseModel):
    status: Literal["available", "unavailable"]
    message: str | None = None

    source_currency: str | None = None
    target_currency: str | None = None

    original_amount: float | None = None
    converted_amount: float | None = None

    exchange_rate: float | None = None
    rate_date: str | None = None

    source: str = "Frankfurter via UTCP"