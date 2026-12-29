from fastapi import APIRouter, Query

from app.services.weather_service import get_city_weather

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/current")
async def current_weather(
    city: str = Query(min_length=2, max_length=100),
) -> dict:
    return await get_city_weather(city.strip())