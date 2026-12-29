import asyncio
import copy
import json
import logging
import time
from dataclasses import dataclass
from typing import Any


logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    value: Any
    expires_at: float


TOOL_CACHE_TTL_SECONDS = {
    # City coordinates rarely change.
    "travel_tools.geocode_city": 7 * 24 * 60 * 60,

    # Current weather changes frequently.
    "travel_tools.get_current_weather": 5 * 60,

    # Forecasts change during the day.
    "travel_tools.get_daily_forecast": 30 * 60,

    # OSM attractions change slowly.
    "travel_tools.search_nearby_places": 6 * 60 * 60,

    # Distances normally remain stable.
    "travel_tools.get_driving_matrix": 24 * 60 * 60,

    # Published holidays rarely change.
    "travel_tools.get_india_holidays": 24 * 60 * 60,

    # Reference rates update during the day.
    "travel_tools.get_exchange_rate": 6 * 60 * 60,
}


TOOL_MAX_ATTEMPTS = {
    "travel_tools.geocode_city": 2,
    "travel_tools.get_current_weather": 2,
    "travel_tools.get_daily_forecast": 2,

    # Do not automatically repeat expensive public queries.
    "travel_tools.search_nearby_places": 1,

    "travel_tools.get_driving_matrix": 2,
    "travel_tools.get_india_holidays": 2,
    "travel_tools.get_exchange_rate": 2,
}


_cache: dict[str, CacheEntry] = {}
_key_locks: dict[str, asyncio.Lock] = {}
_cache_guard = asyncio.Lock()


def build_cache_key(
    tool_name: str,
    arguments: dict[str, Any],
) -> str:
    serialized = json.dumps(
        arguments,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )

    return f"{tool_name}:{serialized}"


def response_can_be_cached(value: Any) -> bool:
    if value is None:
        return False

    if isinstance(value, dict):
        if value.get("error"):
            return False

        if value.get("remark"):
            return False

        status = value.get("status")

        if (
            isinstance(status, int)
            and status >= 400
        ):
            return False

    return True


async def get_cached_value(
    cache_key: str,
) -> Any | None:
    async with _cache_guard:
        entry = _cache.get(cache_key)

        if entry is None:
            return None

        if entry.expires_at <= time.monotonic():
            _cache.pop(cache_key, None)
            return None

        return copy.deepcopy(entry.value)


async def store_cached_value(
    cache_key: str,
    value: Any,
    ttl_seconds: int,
) -> None:
    async with _cache_guard:
        _cache[cache_key] = CacheEntry(
            value=copy.deepcopy(value),
            expires_at=(
                time.monotonic() + ttl_seconds
            ),
        )


async def get_key_lock(
    cache_key: str,
) -> asyncio.Lock:
    async with _cache_guard:
        lock = _key_locks.get(cache_key)

        if lock is None:
            lock = asyncio.Lock()
            _key_locks[cache_key] = lock

        return lock


async def clear_utcp_cache() -> None:
    async with _cache_guard:
        _cache.clear()
        _key_locks.clear()


async def remove_expired_cache_entries() -> int:
    now = time.monotonic()

    async with _cache_guard:
        expired_keys = [
            key
            for key, entry in _cache.items()
            if entry.expires_at <= now
        ]

        for key in expired_keys:
            _cache.pop(key, None)
            _key_locks.pop(key, None)

        return len(expired_keys)


class ResilientUtcpClient:
    def __init__(self, client):
        self._client = client

    async def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> Any:
        ttl_seconds = TOOL_CACHE_TTL_SECONDS.get(
            tool_name,
            0,
        )

        cache_key = build_cache_key(
            tool_name=tool_name,
            arguments=arguments,
        )

        if ttl_seconds > 0:
            cached = await get_cached_value(
                cache_key,
            )

            if cached is not None:
                logger.info(
                    "UTCP cache hit: tool=%s",
                    tool_name,
                )
                return cached

        key_lock = await get_key_lock(cache_key)

        async with key_lock:
            # Another request may have populated the cache
            # while this request waited for the lock.
            if ttl_seconds > 0:
                cached = await get_cached_value(
                    cache_key,
                )

                if cached is not None:
                    logger.info(
                        "UTCP cache hit after wait: tool=%s",
                        tool_name,
                    )
                    return cached

            maximum_attempts = TOOL_MAX_ATTEMPTS.get(
                tool_name,
                1,
            )

            last_error: Exception | None = None

            for attempt in range(
                1,
                maximum_attempts + 1,
            ):
                try:
                    logger.info(
                        "UTCP external call: tool=%s "
                        "attempt=%s/%s",
                        tool_name,
                        attempt,
                        maximum_attempts,
                    )

                    result = await self._client.call_tool(
                        tool_name,
                        arguments,
                    )

                    # API-level errors such as Overpass
                    # timeout remarks are returned immediately.
                    # Repeating the same expensive query is
                    # unlikely to help.
                    if not response_can_be_cached(result):
                        logger.warning(
                            "UTCP response not cached: "
                            "tool=%s",
                            tool_name,
                        )
                        return result

                    if ttl_seconds > 0:
                        await store_cached_value(
                            cache_key=cache_key,
                            value=result,
                            ttl_seconds=ttl_seconds,
                        )

                    return result

                except Exception as error:
                    last_error = error

                    logger.warning(
                        "UTCP network call failed: "
                        "tool=%s attempt=%s/%s "
                        "error=%s",
                        tool_name,
                        attempt,
                        maximum_attempts,
                        type(error).__name__,
                    )

                    if attempt < maximum_attempts:
                        # Short exponential backoff:
                        # 0.5 seconds, then 1 second.
                        delay = 0.5 * (
                            2 ** (attempt - 1)
                        )
                        await asyncio.sleep(delay)

            if last_error is not None:
                raise last_error

            raise RuntimeError(
                f"UTCP call failed for {tool_name}."
            )

    async def close(self) -> None:
        await self._client.close()