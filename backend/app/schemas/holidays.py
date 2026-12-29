from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class PublicHoliday(BaseModel):
    date: date
    name: str
    weekday: str | None = None
    holiday_type: str | None = None
    region: str | None = None
    states: list[str] = Field(default_factory=list)


class TripHolidays(BaseModel):
    status: Literal["available", "unavailable"]
    message: str | None = None
    country_code: str | None = None
    state: str | None = None
    holidays: list[PublicHoliday] = Field(
        default_factory=list,
    )
    source: str = "India Holidays API via UTCP"