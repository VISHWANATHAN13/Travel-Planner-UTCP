from datetime import date, timedelta
from typing import Any

from fastapi import HTTPException

from app.schemas.trip import TripRequest
from app.schemas.weather import ForecastDay, TripWeather
from app.utcp.client import create_utcp_client
import re
from datetime import date, timedelta


async def get_city_weather(city: str) -> dict[str, Any]:
    client = await create_utcp_client()

    try:
        geocoding = await client.call_tool(
            "travel_tools.geocode_city",
            {
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json",
            },
        )

        locations = geocoding.get("results", [])

        if not locations:
            raise HTTPException(
                status_code=404,
                detail=f"No city was found for '{city}'.",
            )

        location = locations[0]

        weather = await client.call_tool(
            "travel_tools.get_current_weather",
            {
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,"
                    "apparent_temperature,"
                    "precipitation,"
                    "weather_code,"
                    "wind_speed_10m"
                ),
                "timezone": "auto",
            },
        )

        return {
            "location": {
                "name": location["name"],
                "country": location.get("country"),
                "admin1": location.get("admin1"),
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "timezone": location.get("timezone"),
            },
            "weather": weather.get("current", {}),
            "units": weather.get("current_units", {}),
            "source": {
                "provider": "Open-Meteo",
                "called_via": "UTCP",
            },
        }

    finally:
        await client.close()


async def get_trip_weather(
    trip: TripRequest,
) -> TripWeather:
    if (
        not trip.destination
        or not trip.start_date
        or not trip.end_date
    ):
        return TripWeather(
            status="unavailable",
            message=(
                "Destination and travel dates are required."
            ),
        )

    today = date.today()
    final_forecast_date = today + timedelta(days=15)

    if (
        trip.start_date < today
        or trip.end_date > final_forecast_date
    ):
        return TripWeather(
            status="unavailable",
            message=(
                "A live forecast is currently available only "
                f"through {final_forecast_date.isoformat()}."
            ),
        )

    client = await create_utcp_client()

    try:
        location = await geocode_destination(
            client=client,
            destination=trip.destination,
        )

        if location is None:
            return TripWeather(
                status="unavailable",
                message=(
                    f"Could not validate "
                    f"{trip.destination}."
                ),
            )

        forecast = await client.call_tool(
            "travel_tools.get_daily_forecast",
            {
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "start_date": trip.start_date.isoformat(),
                "end_date": trip.end_date.isoformat(),
                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_probability_max"
                ),
                "timezone": "auto",
            },
        )

        daily = forecast.get("daily", {})

        times = daily.get("time", [])
        weather_codes = daily.get(
            "weather_code",
            [],
        )
        maximums = daily.get(
            "temperature_2m_max",
            [],
        )
        minimums = daily.get(
            "temperature_2m_min",
            [],
        )
        precipitation = daily.get(
            "precipitation_probability_max",
            [],
        )

        days: list[ForecastDay] = []

        for index, forecast_date in enumerate(times):
            days.append(
                ForecastDay(
                    date=forecast_date,
                    weather_code=(
                        weather_codes[index]
                    ),
                    temperature_max=(
                        maximums[index]
                    ),
                    temperature_min=(
                        minimums[index]
                    ),
                    precipitation_probability=(
                        precipitation[index]
                        if index < len(precipitation)
                        else None
                    ),
                )
            )

        if not days:
            return TripWeather(
                status="unavailable",
                message=(
                    "The weather API returned no forecast "
                    "for the requested dates."
                ),
            )

        return TripWeather(
            status="available",
            timezone=forecast.get("timezone"),
            days=days,
        )

    except Exception:
        return TripWeather(
            status="unavailable",
            message=(
                "The live weather service is unavailable."
            ),
        )

    finally:
        await client.close()

async def geocode_destination(
    client,
    destination: str,
) -> dict | None:
    destination = destination.strip()

    simplified = re.sub(
        r"\s+(hills?|city|town|district)$",
        "",
        destination,
        flags=re.IGNORECASE,
    ).strip()

    queries = [destination]

    if simplified.casefold() != destination.casefold():
        queries.append(simplified)

    for query in queries:
        response = await client.call_tool(
            "travel_tools.geocode_city",
            {
                "name": query,
                "count": 1,
                "language": "en",
                "format": "json",
            },
        )

        locations = response.get("results", [])

        if locations:
            return locations[0]

    return None