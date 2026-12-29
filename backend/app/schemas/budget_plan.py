from typing import Literal

from pydantic import BaseModel, Field


class BudgetAllocation(BaseModel):
    category: str
    percentage: float
    amount: float
    per_person: float
    note: str


class BudgetPlan(BaseModel):
    status: Literal["available", "unavailable"]
    message: str | None = None

    currency: str | None = None
    total_budget: float | None = None
    planned_days: int | None = None
    planned_nights: int | None = None

    per_person_total: float | None = None
    per_person_per_day: float | None = None

    allocations: list[BudgetAllocation] = Field(
        default_factory=list,
    )

    disclaimer: str = (
        "These values are planning allocations, not live "
        "hotel, vehicle, food or attraction quotations."
    )