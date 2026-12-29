from typing import Literal

from pydantic import BaseModel, Field


class RoutedPlace(BaseModel):
    osm_type: str
    osm_id: int
    name: str
    latitude: float
    longitude: float
    category: str
    opening_hours: str | None = None


class RouteMatrix(BaseModel):
    status: Literal["available", "unavailable"]
    message: str | None = None

    places: list[RoutedPlace] = Field(
        default_factory=list,
    )

    durations_seconds: list[
        list[float | None]
    ] = Field(default_factory=list)

    distances_metres: list[
        list[float | None]
    ] = Field(default_factory=list)

    source: str = "OSRM via UTCP"