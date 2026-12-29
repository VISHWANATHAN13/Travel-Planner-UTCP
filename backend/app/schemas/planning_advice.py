from typing import Literal

from pydantic import BaseModel, Field


class BudgetAssessment(BaseModel):
    currency: str
    total_budget: float
    trip_days: int
    travelers: int
    per_person_per_day: float

    level: Literal[
        "very_low",
        "budget",
        "moderate",
        "comfortable",
        "unknown",
    ]

    message: str
    warning: str | None = None

    estimated_minimum_total: float | None = None
    affordable_days: int | None = None
    suggested_adjustment: str | None = None


class TransportRecommendation(BaseModel):
    mode: str
    summary: str
    reasons: list[str] = Field(default_factory=list)
    warning: str | None = None


class PlanningAdvice(BaseModel):
    budget: BudgetAssessment
    transport: TransportRecommendation
    
    recommended_trip_days: int
    uses_adjusted_duration: bool
    itinerary_basis: str