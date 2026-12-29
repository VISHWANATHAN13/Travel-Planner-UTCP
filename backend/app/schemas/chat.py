from typing import Literal

from app.schemas.places import PlaceDiscovery
from app.schemas.planning_advice import PlanningAdvice
from app.schemas.trip import (
    ClarificationQuestion,
    TransportPreference,
    TripRequest,
)
from app.schemas.budget_plan import BudgetPlan
from app.schemas.routing import RouteMatrix

from app.schemas.weather import TripWeather
from pydantic import BaseModel, Field
from app.schemas.itinerary import Itinerary
from app.schemas.holidays import TripHolidays
from app.schemas.currency import CurrencyConversion


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    current_trip: TripRequest = Field(default_factory=TripRequest)


class TripExtraction(BaseModel):
    is_travel_request: bool
    destination: str | None
    destination_evidence: str | None
    start_date: str | None
    end_date: str | None
    travelers: int | None
    budget: float | None
    currency: str | None
    interests: list[str]
    transport_preference: TransportPreference | None


class ChatResponse(BaseModel):
    status: Literal[
        "needs_clarification",
        "ready",
        "unsupported",
    ]
    assistant_message: str
    trip: TripRequest
    questions: list[ClarificationQuestion]
    card_type: Literal[
        "clarification",
        "trip_summary",
        "message",
    ]
    weather: TripWeather | None = None
    advice: PlanningAdvice | None = None
    places: PlaceDiscovery | None = None
    routing: RouteMatrix | None = Field(
    default=None,
    exclude=True,
    )
    itinerary: Itinerary | None = None
    budget_plan: BudgetPlan | None = None
    holidays: TripHolidays | None = None
    currency_conversion: CurrencyConversion | None = None