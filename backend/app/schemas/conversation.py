from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.chat import ChatResponse
from app.schemas.trip import TripRequest


class PersistentMessageRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000,
    )


class StoredMessage(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class ConversationState(BaseModel):
    id: str
    title: str
    current_trip: TripRequest
    messages: list[StoredMessage]
    latest_response: ChatResponse | None = None
    created_at: datetime
    updated_at: datetime