from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


TransportPreference = Literal[
    "walking",
    "public_transport",
    "taxi",
    "rental_car",
    "mixed",
    "decide_for_me",
]


class TripRequest(BaseModel):
    destination: str | None = Field(default=None, max_length=100)
    start_date: date | None = None
    end_date: date | None = None
    travelers: int | None = Field(default=None, ge=1, le=20)
    budget: float | None = Field(default=None, gt=0)
    currency: str | None = None
    interests: list[str] = Field(default_factory=list, max_length=10)
    transport_preference: TransportPreference | None = None

    @field_validator("destination")
    @classmethod
    def normalize_destination(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()
        return value or None

    @field_validator("currency")
    @classmethod
    def normalize_currency(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        normalized = value.strip().casefold()

        currency_aliases = {
            "₹": "INR",
            "rs": "INR",
            "rs.": "INR",
            "rupee": "INR",
            "rupees": "INR",
            "indian rupee": "INR",
            "indian rupees": "INR",
            "inr": "INR",

            "$": "USD",
            "dollar": "USD",
            "dollars": "USD",
            "us dollar": "USD",
            "us dollars": "USD",
            "usd": "USD",

            "€": "EUR",
            "euro": "EUR",
            "euros": "EUR",
            "eur": "EUR",

            "£": "GBP",
            "pound": "GBP",
            "pounds": "GBP",
            "british pound": "GBP",
            "british pounds": "GBP",
            "gbp": "GBP",
        }

        currency = currency_aliases.get(
            normalized,
            value.strip().upper(),
        )

        if (
            len(currency) != 3
            or not currency.isalpha()
        ):
            raise ValueError(
                "Currency must be a three-letter code "
                "such as INR, USD, EUR or GBP."
            )

        return currency

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValueError("End date cannot be before start date.")

            if (self.end_date - self.start_date).days > 14:
                raise ValueError("V1 supports trips of up to 14 days.")

        return self


class ClarificationQuestion(BaseModel):
    field: str
    question: str
    options: list[str] = Field(default_factory=list)


class PlanningStartResponse(BaseModel):
    session_id: str
    status: Literal["needs_clarification", "ready"]
    trip: TripRequest
    questions: list[ClarificationQuestion]