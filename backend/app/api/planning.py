from uuid import uuid4

from fastapi import APIRouter

from app.planner.clarification import find_clarification_questions
from app.schemas.trip import PlanningStartResponse, TripRequest

router = APIRouter(prefix="/planning", tags=["Planning"])


@router.post("/start", response_model=PlanningStartResponse)
async def start_planning(trip: TripRequest) -> PlanningStartResponse:
    questions = find_clarification_questions(trip)

    return PlanningStartResponse(
        session_id=str(uuid4()),
        status="needs_clarification" if questions else "ready",
        trip=trip,
        questions=questions,
    )