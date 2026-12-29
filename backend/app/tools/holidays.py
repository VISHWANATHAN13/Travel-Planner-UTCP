import logging
from datetime import date

from app.schemas.holidays import (
    PublicHoliday,
    TripHolidays,
)
from app.schemas.trip import TripRequest
from app.services.weather_service import (
    geocode_destination,
)
from app.utcp.client import create_utcp_client


logger = logging.getLogger(__name__)


async def get_trip_holidays(
    trip: TripRequest,
) -> TripHolidays:
    if (
        not trip.destination
        or not trip.start_date
        or not trip.end_date
    ):
        return TripHolidays(
            status="unavailable",
            message=(
                "Destination and trip dates are required "
                "to check public holidays."
            ),
        )

    client = await create_utcp_client()

    try:
        location = await geocode_destination(
            client=client,
            destination=trip.destination,
        )

        if location is None:
            return TripHolidays(
                status="unavailable",
                message=(
                    f"Could not locate {trip.destination} "
                    "for the holiday lookup."
                ),
            )

        country_code = (
            location.get("country_code") or ""
        ).upper()

        state = location.get("admin1")

        # This provider is intentionally India-specific.
        if country_code != "IN":
            return TripHolidays(
                status="unavailable",
                country_code=country_code or None,
                state=state,
                message=(
                    "Public-holiday lookup currently supports "
                    "Indian destinations only."
                ),
            )

        years = range(
            trip.start_date.year,
            trip.end_date.year + 1,
        )

        collected: list[PublicHoliday] = []
        seen: set[tuple[date, str]] = set()

        for year in years:
            arguments: dict = {
                "year": year,
                "type": "bank",
            }

            if state:
                arguments["state"] = state

            result = await client.call_tool(
                "travel_tools.get_india_holidays",
                arguments,
            )

            if not isinstance(result, dict):
                logger.warning(
                    "Unexpected holiday response type: %s",
                    type(result).__name__,
                )
                continue

            api_error = result.get("error")

            if api_error:
                logger.error(
                    "Holiday API error: %s",
                    api_error,
                )
                continue

            entries = result.get("data", [])

            if not isinstance(entries, list):
                logger.warning(
                    "Holiday API returned invalid data: %s",
                    type(entries).__name__,
                )
                continue

            for entry in entries:
                raw_date = entry.get("date")
                name = entry.get("name")

                if not raw_date or not name:
                    continue

                try:
                    holiday_date = date.fromisoformat(
                        raw_date,
                    )
                except ValueError:
                    logger.warning(
                        "Ignoring invalid holiday date: %s",
                        raw_date,
                    )
                    continue

                if not (
                    trip.start_date
                    <= holiday_date
                    <= trip.end_date
                ):
                    continue

                unique_key = (
                    holiday_date,
                    name.casefold(),
                )

                if unique_key in seen:
                    continue

                seen.add(unique_key)

                collected.append(
                    PublicHoliday(
                        date=holiday_date,
                        name=name,
                        weekday=entry.get("weekday"),
                        holiday_type=entry.get("type"),
                        region=entry.get("region"),
                        states=[
                            str(value)
                            for value in (
                                entry.get("states") or []
                            )
                        ],
                    )
                )

        collected.sort(
            key=lambda holiday: holiday.date,
        )

        return TripHolidays(
            status="available",
            country_code=country_code,
            state=state,
            holidays=collected,
        )

    except Exception as error:
        logger.exception(
            "Holiday lookup failed for destination=%s",
            trip.destination,
        )

        return TripHolidays(
            status="unavailable",
            message=(
                "The public-holiday service is temporarily "
                f"unavailable. Error: "
                f"{type(error).__name__}"
            ),
        )

    finally:
        await client.close()