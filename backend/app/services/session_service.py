from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import ConversationModel
from app.repositories.conversation_repository import (
    create_conversation,
    delete_conversation,
    get_conversation,
    save_conversation_turn,
)
from app.schemas.chat import ChatResponse
from app.schemas.conversation import (
    ConversationState,
    StoredMessage,
)
from app.schemas.trip import TripRequest
from app.services.chat_service import (
    process_chat_message,
)


def build_conversation_state(
    conversation: ConversationModel,
) -> ConversationState:
    current_trip = TripRequest.model_validate_json(
        conversation.current_trip_json,
    )

    latest_response = None

    if conversation.latest_response_json:
        latest_response = ChatResponse.model_validate_json(
            conversation.latest_response_json,
        )

    return ConversationState(
        id=conversation.id,
        title=conversation.title,
        current_trip=current_trip,
        messages=[
            StoredMessage(
                id=message.id,
                role=message.role,
                content=message.content,
                created_at=message.created_at,
            )
            for message in conversation.messages
        ],
        latest_response=latest_response,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )


async def start_conversation(
    session: AsyncSession,
    user_id: str,
) -> ConversationState:
    conversation = await create_conversation(
        session=session,
        user_id=user_id,
    )

    return build_conversation_state(conversation)


async def load_conversation(
    session: AsyncSession,
    conversation_id: str,
    user_id: str,
) -> ConversationState:
    conversation = await get_conversation(
        session=session,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        raise LookupError("Conversation not found.")

    return build_conversation_state(conversation)


async def process_persistent_message(
    session: AsyncSession,
    conversation_id: str,
    user_id: str,
    message: str,
) -> ConversationState:
    conversation = await get_conversation(
        session=session,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        raise LookupError("Conversation not found.")

    current_trip = TripRequest.model_validate_json(
        conversation.current_trip_json,
    )

    response = await process_chat_message(
        message=message,
        current_trip=current_trip,
    )

    title = (
        f"Trip to {response.trip.destination}"
        if response.trip.destination
        else "New trip"
    )

    updated = await save_conversation_turn(
        session=session,
        conversation=conversation,
        user_message=message,
        assistant_message=response.assistant_message,
        current_trip_json=(
            response.trip.model_dump_json()
        ),
        response_json=response.model_dump_json(),
        title=title,
    )

    return build_conversation_state(updated)


async def remove_conversation(
    session: AsyncSession,
    conversation_id: str,
    user_id: str,
) -> None:
    conversation = await get_conversation(
        session=session,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        raise LookupError("Conversation not found.")

    await delete_conversation(
        session=session,
        conversation=conversation,
    )