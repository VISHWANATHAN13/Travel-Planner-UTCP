from app.schemas.planning_advice import (
    BudgetAssessment,
    PlanningAdvice,
    TransportRecommendation,
)
from app.schemas.trip import TripRequest
from app.schemas.weather import TripWeather


def assess_budget(
    trip: TripRequest,
) -> BudgetAssessment:
    trip_days = (
        trip.end_date - trip.start_date
    ).days + 1

    per_person_per_day = (
        trip.budget
        / trip.travelers
        / trip_days
    )

    currency = trip.currency or "UNKNOWN"

    if currency != "INR":
        return BudgetAssessment(
            currency=currency,
            total_budget=trip.budget,
            trip_days=trip_days,
            travelers=trip.travelers,
            per_person_per_day=round(
                per_person_per_day,
                2,
            ),
            level="unknown",
            message=(
                "Budget assessment is not yet available "
                f"for {currency}."
            ),
            warning=(
                "Currency conversion is required before "
                "evaluating this budget."
            ),
        )

    minimum_daily_budget = 2000

    estimated_minimum_total = (
        trip.travelers
        * trip_days
        * minimum_daily_budget
    )

    affordable_days = max(
        1,
        int(
            trip.budget
            / trip.travelers
            / minimum_daily_budget
        ),
    )

    suggested_adjustment = None

    if per_person_per_day < 1000:
        level = "very_low"

        message = (
            "The original trip is not feasible within "
            "the stated budget."
        )

        warning = (
            "The estimate includes accommodation, food, "
            "local transport and activities."
        )

        suggested_adjustment = (
            f"Shorten the trip to approximately "
            f"{affordable_days} days, or increase the "
            f"budget to at least INR "
            f"{estimated_minimum_total:.0f} for "
            f"{trip_days} days."
        )

    elif per_person_per_day < 2500:
        level = "budget"

        message = "This is a budget-conscious trip."

        warning = (
            "Use low-cost accommodation, public transport "
            "and mostly free activities."
        )

    elif per_person_per_day < 5000:
        level = "moderate"
        message = "The budget appears moderate."
        warning = None

    else:
        level = "comfortable"

        message = (
            "The budget appears relatively comfortable."
        )

        warning = None
    
    if trip.budget < estimated_minimum_total:
        suggested_adjustment = (
        f"Shorten the trip to approximately "
        f"{affordable_days} days, or increase the "
        f"budget to at least INR "
        f"{estimated_minimum_total:.0f} for "
        f"{trip_days} days."
    )

    return BudgetAssessment(
        currency=currency,
        total_budget=trip.budget,
        trip_days=trip_days,
        travelers=trip.travelers,
        per_person_per_day=round(
            per_person_per_day,
            2,
        ),
        level=level,
        message=message,
        warning=warning,
        estimated_minimum_total=(
            estimated_minimum_total
        ),
        affordable_days=affordable_days,
        suggested_adjustment=suggested_adjustment,
    )

def recommend_transport(
    trip: TripRequest,
    weather: TripWeather,
    budget: BudgetAssessment,
) -> TransportRecommendation:
    travelers = trip.travelers or 1
    requested_mode = (
        trip.transport_preference or "decide_for_me"
    )

    rainy_days = 0

    if weather.status == "available":
        rainy_days = sum(
            1
            for day in weather.days
            if (
                day.precipitation_probability is not None
                and day.precipitation_probability >= 50
            )
        )

    reasons = [
        f"The group contains {travelers} travellers.",
        f"The trip lasts {budget.trip_days} days.",
    ]

    if rainy_days:
        reasons.append(
            f"{rainy_days} forecast days have significant "
            "rain probability."
        )

    # Validate explicit choices that cannot carry the group.
    unsuitable_group_transport = {
        "rental_car",
        "taxi",
    }

    if (
        requested_mode in unsuitable_group_transport
        and travelers >= 12
    ):
        requested_label = requested_mode.replace("_", " ")

        reasons.insert(
            0,
            (
                f"The requested {requested_label} cannot carry "
                f"all {travelers} travellers in one vehicle."
            ),
        )
        reasons.append(
            "Keeping the group together is simpler than "
            "coordinating several smaller vehicles."
        )

        warning = None

        if budget.level in {"very_low", "budget"}:
            warning = (
                "A chartered group vehicle may exceed the "
                "transport allocation. Request group quotations "
                "and use public transport on suitable days if "
                "the quotation exceeds the budget."
            )

        return TransportRecommendation(
            mode="chartered_minibus",
            summary=(
                "Use a chartered minibus or tempo traveller "
                "with a local driver. This replaces the requested "
                f"{requested_label} because the group contains "
                f"{travelers} travellers."
            ),
            reasons=reasons,
            warning=warning,
        )

    if (
        requested_mode in unsuitable_group_transport
        and travelers >= 6
    ):
        requested_label = requested_mode.replace("_", " ")

        reasons.insert(
            0,
            (
                f"A standard {requested_label} cannot carry "
                f"all {travelers} travellers with luggage."
            ),
        )
        reasons.append(
            "One larger vehicle is easier to coordinate than "
            "multiple cars."
        )

        return TransportRecommendation(
            mode="maxi_cab",
            summary=(
                "Use a maxi cab or a suitably sized passenger "
                "vehicle instead of a standard "
                f"{requested_label}."
            ),
            reasons=reasons,
            warning=None,
        )

    # Respect feasible explicit preferences.
    if requested_mode != "decide_for_me":
        selected = requested_mode.replace("_", " ")

        reasons.insert(
            0,
            "The user explicitly selected this option.",
        )

        warning = None

        if (
            requested_mode == "walking"
            and travelers >= 10
        ):
            warning = (
                "Walking is suitable only between nearby places. "
                "Arrange group transport for longer journeys and "
                "bad-weather periods."
            )

        return TransportRecommendation(
            mode=requested_mode,
            summary=(
                f"Use {selected}, based on the stated "
                "traveller preference."
            ),
            reasons=reasons,
            warning=warning,
        )

    # Automatically choose when the user asks the planner to decide.
    if travelers >= 12:
        mode = "chartered_minibus"
        summary = (
            "Use a chartered minibus or tempo traveller "
            "with a local driver for group movements."
        )

        reasons.append(
            "Keeping a large group together is simpler than "
            "coordinating several taxis."
        )

        warning = None

        if budget.level in {"very_low", "budget"}:
            warning = (
                "A private group vehicle may exceed the stated "
                "budget. Compare group quotations and combine "
                "public transport with a hired vehicle only for "
                "selected days if necessary."
            )

    elif travelers >= 6:
        mode = "maxi_cab"
        summary = (
            "Use a maxi cab or two coordinated taxis for "
            "most journeys."
        )
        warning = None

        reasons.append(
            "A standard car cannot carry the entire group."
        )

    elif budget.level in {"very_low", "budget"}:
        mode = "public_transport_and_walking"
        summary = (
            "Use public transport for longer journeys and "
            "walk between nearby activities."
        )
        warning = None

        reasons.append(
            "This combination best protects the limited budget."
        )

    else:
        mode = "mixed"
        summary = (
            "Use a mix of walking, public transport and taxis."
        )
        warning = None

        reasons.append(
            "The mixed option balances cost and convenience."
        )

    return TransportRecommendation(
        mode=mode,
        summary=summary,
        reasons=reasons,
        warning=warning,
    )


def build_planning_advice(
    trip: TripRequest,
    weather: TripWeather,
) -> PlanningAdvice:
    budget = assess_budget(trip)

    recommended_days = budget.trip_days
    uses_adjusted_duration = False

    if (
        budget.estimated_minimum_total is not None
        and budget.total_budget
        < budget.estimated_minimum_total
        and budget.affordable_days is not None
    ):
        recommended_days = min(
            budget.trip_days,
            budget.affordable_days,
        )

        uses_adjusted_duration = (
            recommended_days < budget.trip_days
        )

    if uses_adjusted_duration:
        itinerary_basis = (
            f"Create a {recommended_days}-day adjusted "
            f"itinerary within the original "
            f"{budget.trip_days}-day date window."
        )
    else:
        itinerary_basis = (
            f"Create an itinerary for all "
            f"{budget.trip_days} requested days."
        )

    return PlanningAdvice(
        budget=budget,
        transport=recommend_transport(
            trip=trip,
            weather=weather,
            budget=budget,
        ),
        recommended_trip_days=recommended_days,
        uses_adjusted_duration=(
            uses_adjusted_duration
        ),
        itinerary_basis=itinerary_basis,
    )