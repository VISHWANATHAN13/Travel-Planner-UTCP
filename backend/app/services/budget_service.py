from app.schemas.budget_plan import (
    BudgetAllocation,
    BudgetPlan,
)
from app.schemas.planning_advice import PlanningAdvice
from app.schemas.trip import TripRequest


def build_budget_plan(
    trip: TripRequest,
    advice: PlanningAdvice,
) -> BudgetPlan:
    if (
        not trip.budget
        or not trip.currency
        or not trip.travelers
    ):
        return BudgetPlan(
            status="unavailable",
            message=(
                "Budget, currency and traveller count "
                "are required."
            ),
        )

    planned_days = advice.recommended_trip_days
    planned_nights = max(planned_days - 1, 1)

    if (
        advice.transport.mode
        == "chartered_minibus"
    ):
        percentages = {
            "Accommodation": 32,
            "Food": 25,
            "Transport": 30,
            "Activities": 8,
            "Contingency": 5,
        }
    else:
        percentages = {
            "Accommodation": 35,
            "Food": 25,
            "Transport": 20,
            "Activities": 15,
            "Contingency": 5,
        }

    notes = {
        "Accommodation": (
            f"Shared budget accommodation for "
            f"{planned_nights} nights."
        ),
        "Food": (
            "Simple meals, drinking water and basic snacks."
        ),
        "Transport": (
            advice.transport.summary
        ),
        "Activities": (
            "Entry fees and low-cost group activities."
        ),
        "Contingency": (
            "Unexpected fees, weather changes or minor "
            "emergencies."
        ),
    }

    allocations: list[BudgetAllocation] = []

    for category, percentage in percentages.items():
        amount = (
            trip.budget
            * percentage
            / 100
        )

        allocations.append(
            BudgetAllocation(
                category=category,
                percentage=percentage,
                amount=round(amount, 2),
                per_person=round(
                    amount / trip.travelers,
                    2,
                ),
                note=notes[category],
            )
        )

    return BudgetPlan(
        status="available",
        currency=trip.currency,
        total_budget=trip.budget,
        planned_days=planned_days,
        planned_nights=planned_nights,
        per_person_total=round(
            trip.budget / trip.travelers,
            2,
        ),
        per_person_per_day=round(
            trip.budget
            / trip.travelers
            / planned_days,
            2,
        ),
        allocations=allocations,
    )