import logging

from app.schemas.places import PlaceDiscovery
from app.schemas.routing import (
    RoutedPlace,
    RouteMatrix,
)
from app.utcp.client import create_utcp_client

logger = logging.getLogger(__name__)


def build_coordinate_string(
    places: list[RoutedPlace],
) -> str:
    return ";".join(
        f"{place.longitude:.6f},"
        f"{place.latitude:.6f}"
        for place in places
    )


async def build_route_matrix(
    discovery: PlaceDiscovery,
) -> RouteMatrix:
    if (
        discovery.status != "available"
        or len(discovery.places) < 2
    ):
        return RouteMatrix(
            status="unavailable",
            message=(
                "At least two verified places are required "
                "for route calculation."
            ),
        )

    # Keep public demo-server requests bounded.
    selected_places = discovery.places[:12]

    routed_places = [
       RoutedPlace(
        osm_type=place.osm_type,
        osm_id=place.osm_id,
        name=place.name,
        latitude=place.latitude,
        longitude=place.longitude,
        category=place.category,
        opening_hours=place.tags.get(
            "opening_hours"
        ),
    )
        for place in selected_places
    ]

    coordinates = build_coordinate_string(
        routed_places,
    )

    client = await create_utcp_client()

    try:
        result = await client.call_tool(
            "travel_tools.get_driving_matrix",
            {
                "coordinates": coordinates,
                "annotations": "duration,distance",
            },
        )

        if not isinstance(result, dict):
            return RouteMatrix(
                status="unavailable",
                message=(
                    "The routing service returned an "
                    "unexpected response format."
                ),
            )

        if result.get("code") != "Ok":
            return RouteMatrix(
                status="unavailable",
                message=(
                    result.get(
                        "message",
                        "OSRM could not calculate routes.",
                    )
                ),
            )

        durations = result.get("durations")
        distances = result.get("distances")

        if not durations or not distances:
            return RouteMatrix(
                status="unavailable",
                message=(
                    "OSRM returned an incomplete route matrix."
                ),
            )

        return RouteMatrix(
            status="available",
            places=routed_places,
            durations_seconds=durations,
            distances_metres=distances,
        )

    except Exception as error:
        logger.exception(
            "OSRM route-matrix request failed"
        )

        return RouteMatrix(
            status="unavailable",
            message=(
                "Routing is temporarily unavailable. "
                f"Error: {type(error).__name__}"
            ),
        )

    finally:
        await client.close()