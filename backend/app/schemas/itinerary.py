from typing import Literal

from pydantic import BaseModel, Field


class ItineraryActivity(BaseModel):
    order: int
    place_name: str
    category: str
    estimated_visit_minutes: int

    travel_from_previous_minutes: int | None = None
    travel_from_previous_km: float | None = None
    start_time: str | None = None
    end_time: str | None = None
    opening_hours: str | None = None


class ItineraryDay(BaseModel):
    day_number: int
    date: str

    precipitation_probability: int | None = None
    weather_code: int | None = None

    activities: list[ItineraryActivity] = Field(
        default_factory=list,
    )

    total_travel_minutes: int = 0
    total_travel_km: float = 0
    warning: str | None = None
    hotel_departure_time: str | None = None
    estimated_hotel_return_time: str | None = None

    lunch_start_time: str | None = None
    lunch_end_time: str | None = None

    rest_periods: list[str] = Field(
        default_factory=list,
    )

    rain_fallback: str | None = None


class Itinerary(BaseModel):
    status: Literal["available", "unavailable"]
    message: str | None = None

    adjusted_duration: bool = False
    basis: str | None = None

    days: list[ItineraryDay] = Field(
        default_factory=list,
    )

    warnings: list[str] = Field(default_factory=list)

    sources: list[str] = Field(
        default_factory=lambda: [
            "OpenStreetMap via Overpass and UTCP",
            "OSRM via UTCP",
            "Open-Meteo via UTCP",
        ]
    )
  