import re

from app.schemas.itinerary import Itinerary
from app.schemas.routing import RouteMatrix


OUTDOOR_CATEGORIES = {
    "peak",
    "viewpoint",
    "waterfall",
    "nature_reserve",
    "cave_entrance",
    "boating",
    "attraction",
}


def format_time(minutes: int) -> str:
    minutes %= 24 * 60

    hours = minutes // 60
    remaining_minutes = minutes % 60

    return f"{hours:02d}:{remaining_minutes:02d}"


def parse_simple_opening_hours(
    value: str | None,
) -> tuple[int, int] | None:
    if not value:
        return None

    match = re.search(
        r"(\d{2}):(\d{2})-(\d{2}):(\d{2})",
        value,
    )

    if not match:
        return None

    opening = (
        int(match.group(1)) * 60
        + int(match.group(2))
    )

    closing = (
        int(match.group(3)) * 60
        + int(match.group(4))
    )

    return opening, closing


def add_daily_schedule(
    itinerary: Itinerary,
    routing: RouteMatrix,
) -> Itinerary:
    if itinerary.status != "available":
        return itinerary

    routing_by_name = {
        place.name: place
        for place in routing.places
    }

    indoor_places = [
        place.name
        for place in routing.places
        if place.category in {
            "museum",
            "place_of_worship",
        }
    ]

    for day in itinerary.days:
        # Placeholder hotel departure and transfer.
        current_time = 8 * 60 + 30

        day.hotel_departure_time = format_time(
            current_time
        )

        # Assumed hotel-to-first-place transfer.
        current_time += 30

        lunch_added = False
        day_warnings: list[str] = []

        for activity in day.activities:
            if (
                activity
                .travel_from_previous_minutes
                is not None
            ):
                current_time += (
                    activity
                    .travel_from_previous_minutes
                )

            routed_place = routing_by_name.get(
                activity.place_name
            )

            opening_hours = (
                routed_place.opening_hours
                if routed_place
                else None
            )

            activity.opening_hours = opening_hours

            parsed_hours = parse_simple_opening_hours(
                opening_hours
            )

            if parsed_hours:
                opening, closing = parsed_hours

                if current_time < opening:
                    current_time = opening
            else:
                closing = None

            activity.start_time = format_time(
                current_time
            )

            current_time += (
                activity.estimated_visit_minutes
            )

            activity.end_time = format_time(
                current_time
            )

            if (
                closing is not None
                and current_time > closing
            ):
                day_warnings.append(
                    f"{activity.place_name} may close "
                    f"before the planned visit ends."
                )

            if (
                activity.estimated_visit_minutes >= 120
            ):
                rest_start = current_time
                current_time += 15

                day.rest_periods.append(
                    f"{format_time(rest_start)}–"
                    f"{format_time(current_time)}"
                )

            if (
                not lunch_added
                and current_time >= 12 * 60
            ):
                day.lunch_start_time = format_time(
                    current_time
                )

                current_time += 60

                day.lunch_end_time = format_time(
                    current_time
                )

                lunch_added = True

        if not lunch_added:
            current_time = max(
                current_time,
                12 * 60 + 30,
            )

            day.lunch_start_time = format_time(
                current_time
            )

            current_time += 60

            day.lunch_end_time = format_time(
                current_time
            )

        # Placeholder return transfer.
        current_time += 30

        day.estimated_hotel_return_time = (
            format_time(current_time)
        )

        has_outdoor_activities = any(
            activity.category
            in OUTDOOR_CATEGORIES
            for activity in day.activities
        )

        if (
            has_outdoor_activities
            and day.precipitation_probability
            is not None
            and day.precipitation_probability >= 40
        ):
            if indoor_places:
                day.rain_fallback = (
                    "If conditions worsen, replace an "
                    f"outdoor activity with "
                    f"{indoor_places[0]}, subject to "
                    "availability."
                )
            else:
                day.rain_fallback = (
                    "If conditions worsen, move outdoor "
                    "activities to a drier itinerary day."
                )

        if day.warning:
            day_warnings.insert(0, day.warning)

        if day_warnings:
            day.warning = " ".join(day_warnings)

    itinerary.warnings.append(
        "Hotel departure and return transfers are "
        "30-minute placeholders until accommodation "
        "coordinates are known."
    )

    itinerary.warnings.append(
        "Opening hours are enforced only when OpenStreetMap "
        "provides a simple machine-readable time range."
    )

    return itinerary