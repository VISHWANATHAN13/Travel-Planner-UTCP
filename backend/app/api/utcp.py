from fastapi import APIRouter

from app.utcp.manual import get_travel_tools_manual

router = APIRouter(tags=["UTCP"])


@router.get("/utcp")
async def get_utcp_manual() -> dict:
    return get_travel_tools_manual()