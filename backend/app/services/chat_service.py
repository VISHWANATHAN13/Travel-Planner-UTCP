from app.llm.intent_parser import extract_trip_updates
from app.planner.clarification import (
    find_clarification_questions,
)
from app.schemas.chat import ChatResponse
from app.schemas.trip import TripRequest
from app.services.decision_service import (
    build_planning_advice,
)
from app.services.routing_service import (
    build_route_matrix,
)
from app.services.itinerary_service import (
    build_itinerary,
)
from app.services.budget_service import (
    build_budget_plan,
)
from app.services.schedule_service import (
    add_daily_schedule,
)

from app.services.place_service import discover_places
from app.services.weather_service import get_trip_weather
from app.tools.holidays import get_trip_holidays
from app.tools.currency import convert_trip_budget


async def process_chat_message(
    message: str,
    current_trip: TripRequest,
) -> ChatResponse:
    extraction = await extract_trip_updates(
        message=message,
        current_trip=current_trip,
    )

    normalized_message = message.casefold()

    asks_planner_to_decide = (
        "decide" in normalized_message
        or "you choose" in normalized_message
        or "choose for me" in normalized_message
        or "best transport" in normalized_message
    )

    if (
    not extraction.is_travel_request
    and not asks_planner_to_decide
    ):
        has_started_trip = any(
            value not in (None, "", [])
            for value in current_trip.model_dump().values()
        )

        if has_started_trip:
            assistant_message = (
                "I’m focused on planning your current trip. "
                "Please answer the pending trip question or "
                "ask something related to the itinerary."
            )
        else:
            assistant_message = (
                "I’m a dedicated travel-planning assistant, "
                "so I can’t answer unrelated questions. "
                "Which city would you like to visit?"
            )

        return ChatResponse(
            status="unsupported",
            assistant_message=assistant_message,
            trip=current_trip,
            questions=[],
            card_type="message",
        )

    merged = current_trip.model_dump()

    updates = extraction.model_dump(
        exclude={
            "is_travel_request",
            "destination_evidence",
        },
        exclude_none=True,
    )

    if not updates.get("interests"):
        updates.pop("interests", None)

    if (
        current_trip.transport_preference is None
        and "transport_preference" not in updates
        and asks_planner_to_decide
    ):
        updates["transport_preference"] = (
            "decide_for_me"
        )

    merged.update(updates)
    trip = TripRequest.model_validate(merged)

    questions = find_clarification_questions(trip)

    if questions:
        return ChatResponse(
            status="needs_clarification",
            assistant_message=questions[0].question,
            trip=trip,
            questions=questions,
            card_type="clarification",
        )

    weather = await get_trip_weather(trip)
    holidays = await get_trip_holidays(trip)

    currency_conversion = await convert_trip_budget(
        trip,
    )

    planning_trip = trip

    if (
        currency_conversion.status == "available"
        and currency_conversion.converted_amount
        is not None
        and currency_conversion.target_currency
    ):
        planning_trip = trip.model_copy(
            update={
                "budget": (
                    currency_conversion.converted_amount
                ),
                "currency": (
                    currency_conversion.target_currency
                ),
            }
        )

    places = await discover_places(trip)

    routing = await build_route_matrix(places)

    advice = build_planning_advice(
        trip=planning_trip,
        weather=weather,
    )

    budget_plan = build_budget_plan(
        trip=planning_trip,
        advice=advice,
    )

    itinerary = build_itinerary(
        trip=planning_trip,
        weather=weather,
        places=places,
        routing=routing,
        advice=advice,
    )

    itinerary = add_daily_schedule(
        itinerary=itinerary,
        routing=routing,
    )

    if (
        itinerary.status == "available"
        and holidays.status == "available"
    ):
        itinerary_dates = {
            day.date
            for day in itinerary.days
        }

        for holiday in holidays.holidays:
            holiday_date = holiday.date.isoformat()

            if holiday_date in itinerary_dates:
                itinerary.warnings.append(
                    (
                        f"{holiday_date} is listed as "
                        f"{holiday.name}. Confirm attraction "
                        "opening hours, transport availability "
                        "and possible crowds."
                    )
                )

    return ChatResponse(
        status="ready",
        assistant_message=(
            "I have enough information to plan your trip "
            f"to {trip.destination}."
        ),
        trip=trip,
        questions=[],
        card_type="trip_summary",
        weather=weather,
        holidays=holidays,
        currency_conversion=currency_conversion,
        advice=advice,
        budget_plan=budget_plan,
        places=places,
        routing=routing,
        itinerary=itinerary,
    )