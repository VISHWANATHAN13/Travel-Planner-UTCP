import json
from datetime import date

from app.config import get_settings
from app.llm.adapters import extract_with_provider
from app.schemas.chat import TripExtraction
from app.schemas.trip import TripRequest


async def extract_trip_updates(
    message: str,
    current_trip: TripRequest,
) -> TripExtraction:
    settings = get_settings()
    existing_trip = current_trip.model_dump(mode="json")

    system_prompt = (
        "Extract trip updates into the requested structured format. "
        "An existing trip does not make every new message a travel request. "
        "General knowledge, politics, coding, entertainment, news and other "
        "unrelated questions must set is_travel_request=false, even when "
        "current trip data exists. Short answers to a pending trip "
        "clarification question remain travel requests. "
        f"Today's date is {date.today().isoformat()}. "
        f"Existing trip: {json.dumps(existing_trip)}"
    )

    extraction = await extract_with_provider(
        provider=settings.llm_provider,
        api_key=settings.get_provider_api_key(),
        model=settings.get_provider_model(),
        system_prompt=system_prompt,
        message=message,
    )

    candidate = (
        extraction.destination
        or extraction.destination_evidence
    )
    # print("EXTRACTION:", extraction.model_dump())

    if candidate:
        candidate = candidate.strip(" .,!?")

        if candidate.casefold() in message.casefold():
            extraction.destination = candidate
            extraction.destination_evidence = candidate
        else:
            extraction.destination = None
            extraction.destination_evidence = None
    else:
        extraction.destination = None
        extraction.destination_evidence = None

    return extraction