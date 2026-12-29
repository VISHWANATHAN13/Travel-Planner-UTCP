from datetime import timedelta
from math import ceil

from app.schemas.itinerary import (
    Itinerary,
    ItineraryActivity,
    ItineraryDay,
)
from app.schemas.places import PlaceDiscovery
from app.schemas.planning_advice import PlanningAdvice
from app.schemas.routing import RouteMatrix
from app.schemas.trip import TripRequest
from app.schemas.weather import ForecastDay, TripWeather


OUTDOOR_CATEGORIES = {
    "peak",
    "viewpoint",
    "waterfall",
    "nature_reserve",
    "cave_entrance",
    "boating",
    "attraction",
}


VISIT_MINUTES = {
    "peak": 120,
    "viewpoint": 60,
    "waterfall": 90,
    "nature_reserve": 120,
    "cave_entrance": 90,
    "boating": 90,
    "museum": 90,
    "attraction": 75,
    "place_of_worship": 45,
}


def select_weather_window(
    trip: TripRequest,
    weather: TripWeather,
    day_count: int,
) -> list[ForecastDay | None]:
    if (
        weather.status == "available"
        and len(weather.days) >= day_count
    ):
        windows = [
            weather.days[index : index + day_count]
            for index in range(
                len(weather.days) - day_count + 1
            )
        ]

        return min(
            windows,
            key=lambda window: sum(
                day.precipitation_probability or 0
                for day in window
            ),
        )

    return [
        None
        for _ in range(day_count)
    ]


def group_nearby_places(
    routing: RouteMatrix,
    day_count: int,
) -> list[list[int]]:
    unassigned = list(range(len(routing.places)))
    groups: list[list[int]] = []

    for day_index in range(day_count):
        if not unassigned:
            groups.append([])
            continue

        remaining_days = day_count - day_index

        target_size = min(
            3,
            max(
                1,
                ceil(
                    len(unassigned)
                    / remaining_days
                ),
            ),
        )

        seed = unassigned.pop(0)
        group = [seed]
        current = seed

        while unassigned and len(group) < target_size:
            next_place = min(
                unassigned,
                key=lambda index: (
                    routing.distances_metres[
                        current
                    ][index]
                    if routing.distances_metres[
                        current
                    ][index]
                    is not None
                    else float("inf")
                ),
            )

            unassigned.remove(next_place)
            group.append(next_place)
            current = next_place

        groups.append(group)

    return groups


def outdoor_activity_count(
    group: list[int],
    routing: RouteMatrix,
) -> int:
    return sum(
        1
        for index in group
        if routing.places[index].category
        in OUTDOOR_CATEGORIES
    )


def assign_groups_to_weather(
    groups: list[list[int]],
    weather_days: list[ForecastDay | None],
    routing: RouteMatrix,
) -> list[list[int]]:
    groups_by_outdoor_priority = sorted(
        groups,
        key=lambda group: outdoor_activity_count(
            group,
            routing,
        ),
        reverse=True,
    )

    weather_positions = sorted(
        range(len(weather_days)),
        key=lambda index: (
            weather_days[index]
            .precipitation_probability
            if (
                weather_days[index] is not None
                and weather_days[index]
                .precipitation_probability
                is not None
            )
            else 101
        ),
    )

    assigned = [
        []
        for _ in weather_days
    ]

    for group, weather_index in zip(
        groups_by_outdoor_priority,
        weather_positions,
    ):
        assigned[weather_index] = group

    return assigned


def build_itinerary(
    trip: TripRequest,
    weather: TripWeather,
    places: PlaceDiscovery,
    routing: RouteMatrix,
    advice: PlanningAdvice,
) -> Itinerary:
    if (
        places.status != "available"
        or routing.status != "available"
    ):
        return Itinerary(
            status="unavailable",
            message=(
                "Verified places and routing data are "
                "required to build the itinerary."
            ),
        )

    day_count = advice.recommended_trip_days

    weather_days = select_weather_window(
        trip=trip,
        weather=weather,
        day_count=day_count,
    )

    groups = group_nearby_places(
        routing=routing,
        day_count=day_count,
    )

    groups = assign_groups_to_weather(
        groups=groups,
        weather_days=weather_days,
        routing=routing,
    )

    days: list[ItineraryDay] = []

    for day_index, group in enumerate(groups):
        forecast = weather_days[day_index]

        if forecast is not None:
            itinerary_date = forecast.date
        else:
            itinerary_date = (
                trip.start_date
                + timedelta(days=day_index)
            ).isoformat()

        activities: list[ItineraryActivity] = []
        total_minutes = 0
        total_metres = 0.0

        previous_index = None

        for activity_index, place_index in enumerate(
            group,
            start=1,
        ):
            place = routing.places[place_index]

            travel_minutes = None
            travel_km = None

            if previous_index is not None:
                duration = routing.durations_seconds[
                    previous_index
                ][place_index]

                distance = routing.distances_metres[
                    previous_index
                ][place_index]

                if duration is not None:
                    travel_minutes = round(
                        duration / 60
                    )
                    total_minutes += travel_minutes

                if distance is not None:
                    travel_km = round(
                        distance / 1000,
                        1,
                    )
                    total_metres += distance

            activities.append(
                ItineraryActivity(
                    order=activity_index,
                    place_name=place.name,
                    category=place.category,
                    estimated_visit_minutes=(
                        VISIT_MINUTES.get(
                            place.category,
                            75,
                        )
                    ),
                    travel_from_previous_minutes=(
                        travel_minutes
                    ),
                    travel_from_previous_km=travel_km,
                )
            )

            previous_index = place_index

        rain_probability = (
            forecast.precipitation_probability
            if forecast is not None
            else None
        )

        warning = None

        if (
            rain_probability is not None
            and rain_probability >= 50
            and any(
                routing.places[index].category
                in OUTDOOR_CATEGORIES
                for index in group
            )
        ):
            warning = (
                "Outdoor activities may need rescheduling "
                "because of rain."
            )

        days.append(
            ItineraryDay(
                day_number=day_index + 1,
                date=itinerary_date,
                precipitation_probability=(
                    rain_probability
                ),
                weather_code=(
                    forecast.weather_code
                    if forecast is not None
                    else None
                ),
                activities=activities,
                total_travel_minutes=total_minutes,
                total_travel_km=round(
                    total_metres / 1000,
                    1,
                ),
                warning=warning,
            )
        )

    return Itinerary(
        status="available",
        adjusted_duration=(
            advice.uses_adjusted_duration
        ),
        basis=advice.itinerary_basis,
        days=days,
        warnings=[
            (
                "Visit durations are planning estimates, "
                "not live availability."
            ),
            (
                "Verify opening hours, entry fees, road "
                "conditions and group access before travel."
            ),
            (
                "Travel values cover driving between listed "
                "activities, not hotel transfers."
            ),
        ],
    )