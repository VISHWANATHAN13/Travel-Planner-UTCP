from typing import Literal

from pydantic import BaseModel
from pydantic import BaseModel, Field


class ForecastDay(BaseModel):
    date: str
    weather_code: int
    temperature_max: float
    temperature_min: float
    precipitation_probability: int | None


class TripWeather(BaseModel):
    status: Literal["available", "unavailable"]
    message: str | None = None
    timezone: str | None = None
    days: list[ForecastDay] = Field(default_factory=list)
    source: str = "Open-Meteo via UTCP"