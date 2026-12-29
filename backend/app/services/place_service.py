import logging
import math
import re
from difflib import SequenceMatcher

from app.schemas.places import Place, PlaceDiscovery
from app.schemas.trip import TripRequest
from app.services.weather_service import (
    geocode_destination,
)
from app.utcp.client import create_utcp_client

logger = logging.getLogger(__name__)


INTEREST_TERMS = {
    "trekking": [
        "trek",
        "trail",
        "peak",
        "viewpoint",
        "waterfall",
        "cave",
        "nature",
    ],
    "hiking": [
        "hiking",
        "trail",
        "peak",
        "viewpoint",
        "waterfall",
        "nature",
    ],
    "boating": [
        "boat",
        "boathouse",
        "lake",
        "marina",
    ],
    "swimming": [
        "swimming",
        "pool",
        "lake",
        "waterfall",
        "beach",
    ],
    "adventure": [
        "peak",
        "cave",
        "waterfall",
        "viewpoint",
        "trail",
    ],
    "nature": [
        "nature",
        "park",
        "peak",
        "waterfall",
        "viewpoint",
        "reserve",
    ],
}


def build_overpass_query(
    latitude: float,
    longitude: float,
    radius: int = 12000,
) -> str:
    return f"""
[out:json][timeout:20];
(
  nwr(around:{radius},{latitude},{longitude})
    ["tourism"~"attraction|viewpoint|museum"];

  nwr(around:{radius},{latitude},{longitude})
    ["natural"~"waterfall|peak|cave_entrance"];

  nwr(around:{radius},{latitude},{longitude})
    ["leisure"~"park|nature_reserve|marina"];

  nwr(around:{radius},{latitude},{longitude})
    ["historic"~"monument|archaeological_site|ruins"];
);
out center 40;
""".strip()

def get_coordinates(
    element: dict,
) -> tuple[float, float] | None:
    if "lat" in element and "lon" in element:
        return element["lat"], element["lon"]

    center = element.get("center")

    if (
        center
        and "lat" in center
        and "lon" in center
    ):
        return center["lat"], center["lon"]

    return None


def determine_category(
    name: str,
    tags: dict[str, str],
) -> str:
    normalized_name = name.casefold()

    if any(
        term in normalized_name
        for term in (
            "temple",
            "church",
            "mosque",
            "shrine",
            "cathedral",
        )
    ):
        return "place_of_worship"

    if "boat" in normalized_name:
        return "boating"

    if "cave" in normalized_name:
        return "cave_entrance"

    if "view" in normalized_name:
        return "viewpoint"

    if tags.get("amenity") == "place_of_worship":
        return "place_of_worship"

    if tags.get("historic"):
        return tags["historic"]

    for key in (
        "natural",
        "leisure",
        "tourism",
        "route",
    ):
        if tags.get(key):
            return tags[key]

    return "place"

def normalize_name(name: str) -> str:
    return re.sub(
        r"[^a-z0-9]",
        "",
        name.casefold(),
    )


def distance_metres(
    first: Place,
    second: Place,
) -> float:
    earth_radius = 6_371_000

    lat1 = math.radians(first.latitude)
    lat2 = math.radians(second.latitude)

    latitude_difference = math.radians(
        second.latitude - first.latitude
    )
    longitude_difference = math.radians(
        second.longitude - first.longitude
    )

    value = (
        math.sin(latitude_difference / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(longitude_difference / 2) ** 2
    )

    return earth_radius * 2 * math.atan2(
        math.sqrt(value),
        math.sqrt(1 - value),
    )


def names_are_similar(
    first: str,
    second: str,
) -> bool:
    first_normalized = normalize_name(first)
    second_normalized = normalize_name(second)

    if not first_normalized or not second_normalized:
        return False

    if first_normalized == second_normalized:
        return True

    if (
        first_normalized in second_normalized
        or second_normalized in first_normalized
    ):
        return True

    similarity = SequenceMatcher(
        None,
        first_normalized,
        second_normalized,
    ).ratio()

    return similarity >= 0.86


def place_quality(place: Place) -> tuple[int, int]:
    return (
        len(place.tags),
        len(place.name),
    )


def deduplicate_places(
    places: list[Place],
) -> list[Place]:
    cleaned: list[Place] = []

    for candidate in places:
        duplicate_index = None

        for index, existing in enumerate(cleaned):
            distance = distance_metres(
                candidate,
                existing,
            )

            similar_named_site = (
                distance <= 750
                and names_are_similar(
                    candidate.name,
                    existing.name,
                )
            )

            same_physical_site = (
                distance <= 75
                and categories_can_merge(
                    candidate,
                    existing,
                )
            )

            if similar_named_site or same_physical_site:
                duplicate_index = index
                break

        if duplicate_index is None:
            cleaned.append(candidate)
            continue

        existing = cleaned[duplicate_index]

        if place_quality(candidate) > place_quality(existing):
            candidate.tags = {
                **existing.tags,
                **candidate.tags,
            }

            cleaned[duplicate_index] = candidate
        else:
            existing.tags = {
                **candidate.tags,
                **existing.tags,
            }

    return cleaned


def rank_places(
    places: list[Place],
    interests: list[str],
) -> list[Place]:
    normalized_interests = [
        interest.casefold().strip()
        for interest in interests
    ]

    outdoor_categories = {
        "peak",
        "waterfall",
        "viewpoint",
        "nature_reserve",
        "cave_entrance",
        "boating",
    }

    cultural_interests = {
        "history",
        "culture",
        "religion",
        "architecture",
    }

    for place in places:
        description = place.tags.get(
            "description",
            "",
        )

        # Use the corrected category instead of all raw tags.
        searchable_text = " ".join(
            [
                place.name,
                place.category,
                description,
            ]
        ).casefold()

        score = 1

        if place.category in outdoor_categories:
            score += 2

        if (
            place.category == "place_of_worship"
            and not cultural_interests.intersection(
                normalized_interests
            )
        ):
            place.relevance_score = 0
            continue

        for interest in normalized_interests:
            terms = INTEREST_TERMS.get(
                interest,
                [interest],
            )

            if any(
                term in searchable_text
                for term in terms
            ):
                score += 3

        place.relevance_score = score

    return sorted(
        places,
        key=lambda place: (
            place.relevance_score,
            len(place.tags),
        ),
        reverse=True,
    )

async def discover_places(
    trip: TripRequest,
) -> PlaceDiscovery:
    if not trip.destination:
        return PlaceDiscovery(
            status="unavailable",
            message="A destination is required.",
        )

    client = await create_utcp_client()

    try:
        location = await geocode_destination(
            client=client,
            destination=trip.destination,
        )

        if location is None:
            return PlaceDiscovery(
                status="unavailable",
                message=f"Could not locate {trip.destination}.",
            )

        logger.info(
            "Discovering places for %s at latitude=%s longitude=%s",
            trip.destination,
            location["latitude"],
            location["longitude"],
        )

        # Start locally, then expand only when nothing useful is found.
        search_radii = (12000,)
        places: list[Place] = []

        for radius in search_radii:
            query = build_overpass_query(
                latitude=location["latitude"],
                longitude=location["longitude"],
                radius=radius,
            )

            result = await client.call_tool(
                "travel_tools.search_nearby_places",
                {"data": query},
            )

            if not isinstance(result, dict):
                return PlaceDiscovery(
                    status="unavailable",
                    message="The place service returned an invalid response.",
                )

            if result.get("remark"):
                logger.error(
                    "Overpass error: %s",
                    result["remark"],
                )

                return PlaceDiscovery(
                    status="unavailable",
                    message="OpenStreetMap place discovery failed temporarily.",
                )

            elements = result.get("elements", [])

            logger.info(
                "OVERPASS: destination=%s radius=%s elements=%s",
                trip.destination,
                radius,
                len(elements),
            )

            for element in elements:
                tags = element.get("tags") or {}
                name = tags.get("name")
                coordinates = get_coordinates(element)
                osm_id = element.get("id")

                if (
                    not name
                    or coordinates is None
                    or osm_id is None
                ):
                    continue

                latitude, longitude = coordinates

                places.append(
                    Place(
                        osm_type=element.get("type", "unknown"),
                        osm_id=osm_id,
                        name=name,
                        latitude=latitude,
                        longitude=longitude,
                        category=determine_category(
                            name=name,
                            tags=tags,
                        ),
                        tags={
                            key: str(value)
                            for key, value in tags.items()
                        },
                    )
                )

            if places:
                break

        cleaned_places = deduplicate_places(places)

        ranked_places = rank_places(
            places=cleaned_places,
            interests=trip.interests,
        )

        if not ranked_places:
            logger.warning(
                "No usable places found for destination=%s",
                trip.destination,
            )

            return PlaceDiscovery(
                status="unavailable",
                message=(
                    "No named attractions were found within "
                    "25 km of the destination."
                ),
            )

        return PlaceDiscovery(
            status="available",
            places=ranked_places[:15],
            source="OpenStreetMap via Overpass and UTCP",
        )

    except Exception as error:
        logger.exception(
            "Place discovery failed for destination=%s",
            trip.destination,
        )

        return PlaceDiscovery(
            status="unavailable",
            message=(
                "Place discovery is temporarily unavailable. "
                f"Error: {type(error).__name__}"
            ),
        )

    finally:
        await client.close()
    
def categories_can_merge(
    first: Place,
    second: Place,
) -> bool:
    if first.category == second.category:
        return True

    outdoor_site_categories = {
        "attraction",
        "viewpoint",
        "cave_entrance",
        "peak",
        "waterfall",
    }

    return (
        first.category in outdoor_site_categories
        and second.category in outdoor_site_categories
    )