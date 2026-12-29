from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import (
    CORSMiddleware,
)

from app.api.router import api_router
from app.api.utcp import router as utcp_router
from app.config import get_settings
from app.models.database import (
    AsyncSessionFactory,
    initialize_database,
)
from app.services.auth_service import (
    bootstrap_admin,
)


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await initialize_database()

    async with AsyncSessionFactory() as session:
        await bootstrap_admin(session)

    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(utcp_router)
app.include_router(
    api_router,
    prefix="/api/v1",
)