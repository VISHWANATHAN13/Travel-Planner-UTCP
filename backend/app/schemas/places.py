from typing import Literal

from pydantic import BaseModel, Field


class Place(BaseModel):
    osm_type: str
    osm_id: int
    name: str
    latitude: float
    longitude: float
    category: str
    relevance_score: int = 0
    tags: dict[str, str] = Field(default_factory=dict)


class PlaceDiscovery(BaseModel):
    status: Literal["available", "unavailable"]
    message: str | None = None
    places: list[Place] = Field(default_factory=list)
    source: str = (
        "OpenStreetMap via Overpass and UTCP"
    )