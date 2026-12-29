from fastapi import APIRouter

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.health import router as health_router
from app.api.planning import router as planning_router
from app.api.weather import router as weather_router


api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(weather_router)
api_router.include_router(planning_router)
api_router.include_router(chat_router)
api_router.include_router(auth_router)
api_router.include_router(admin_router)