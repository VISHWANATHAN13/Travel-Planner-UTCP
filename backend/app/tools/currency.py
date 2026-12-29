import logging

from app.schemas.currency import CurrencyConversion
from app.schemas.trip import TripRequest
from app.services.weather_service import (
    geocode_destination,
)
from app.utcp.client import create_utcp_client


logger = logging.getLogger(__name__)


DESTINATION_CURRENCIES = {
    "IN": "INR",
}


async def convert_trip_budget(
    trip: TripRequest,
) -> CurrencyConversion:
    if (
        not trip.destination
        or not trip.currency
        or trip.budget is None
    ):
        return CurrencyConversion(
            status="unavailable",
            message=(
                "Destination, budget and source currency "
                "are required for currency conversion."
            ),
        )

    client = await create_utcp_client()

    try:
        location = await geocode_destination(
            client=client,
            destination=trip.destination,
        )

        if location is None:
            return CurrencyConversion(
                status="unavailable",
                message=(
                    f"Could not locate {trip.destination} "
                    "for currency conversion."
                ),
            )

        country_code = (
            location.get("country_code") or ""
        ).upper()

        target_currency = DESTINATION_CURRENCIES.get(
            country_code,
        )

        if target_currency is None:
            return CurrencyConversion(
                status="unavailable",
                source_currency=trip.currency,
                original_amount=trip.budget,
                message=(
                    "Destination-currency detection currently "
                    "supports Indian destinations only."
                ),
            )

        source_currency = trip.currency.upper()

        if source_currency == target_currency:
            return CurrencyConversion(
                status="available",
                message=(
                    "The supplied budget already uses the "
                    "destination currency."
                ),
                source_currency=source_currency,
                target_currency=target_currency,
                original_amount=trip.budget,
                converted_amount=trip.budget,
                exchange_rate=1.0,
            )

        result = await client.call_tool(
            "travel_tools.get_exchange_rate",
            {
                "base": source_currency.lower(),
                "quote": target_currency.lower(),
            },
        )

        if not isinstance(result, dict):
            return CurrencyConversion(
                status="unavailable",
                source_currency=source_currency,
                target_currency=target_currency,
                original_amount=trip.budget,
                message=(
                    "The exchange-rate service returned an "
                    "unexpected response."
                ),
            )

        if result.get("status") in {
            400,
            404,
            422,
        }:
            return CurrencyConversion(
                status="unavailable",
                source_currency=source_currency,
                target_currency=target_currency,
                original_amount=trip.budget,
                message=(
                    result.get("message")
                    or "The currency pair is unsupported."
                ),
            )

        rate = result.get("rate")

        if not isinstance(rate, (int, float)):
            logger.error(
                "Currency response did not contain a rate: %s",
                result,
            )

            return CurrencyConversion(
                status="unavailable",
                source_currency=source_currency,
                target_currency=target_currency,
                original_amount=trip.budget,
                message=(
                    "No exchange rate was returned for "
                    f"{source_currency}/{target_currency}."
                ),
            )

        converted_amount = round(
            trip.budget * float(rate),
            2,
        )

        return CurrencyConversion(
            status="available",
            source_currency=source_currency,
            target_currency=target_currency,
            original_amount=trip.budget,
            converted_amount=converted_amount,
            exchange_rate=round(float(rate), 6),
            rate_date=result.get("date"),
        )

    except Exception as error:
        logger.exception(
            "Currency conversion failed for destination=%s",
            trip.destination,
        )

        return CurrencyConversion(
            status="unavailable",
            source_currency=trip.currency,
            original_amount=trip.budget,
            message=(
                "Currency conversion is temporarily "
                f"unavailable. Error: "
                f"{type(error).__name__}"
            ),
        )

    finally:
        await client.close()