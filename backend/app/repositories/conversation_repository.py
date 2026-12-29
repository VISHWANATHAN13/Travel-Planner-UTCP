from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.conversation import (
    ConversationModel,
    MessageModel,
)


WELCOME_MESSAGE = (
    "Tell me about the city trip you would like to plan."
)


async def create_conversation(
    session: AsyncSession,
    user_id: str,
) -> ConversationModel:
    conversation = ConversationModel(
        id=str(uuid4()),
        user_id=user_id,
        title="New trip",
        current_trip_json="{}",
    )

    conversation.messages.append(
        MessageModel(
            id=str(uuid4()),
            role="assistant",
            content=WELCOME_MESSAGE,
        )
    )

    session.add(conversation)
    await session.commit()

    return await get_conversation(
        session=session,
        conversation_id=conversation.id,
        user_id=user_id,
    )


async def get_conversation(
    session: AsyncSession,
    conversation_id: str,
    user_id: str,
) -> ConversationModel | None:
    result = await session.execute(
        select(ConversationModel)
        .options(
            selectinload(
                ConversationModel.messages,
            )
        )
        .where(
            ConversationModel.id
            == conversation_id,
            ConversationModel.user_id
            == user_id,
        )
    )

    return result.scalar_one_or_none()


async def save_conversation_turn(
    session: AsyncSession,
    conversation: ConversationModel,
    user_message: str,
    assistant_message: str,
    current_trip_json: str,
    response_json: str,
    title: str,
) -> ConversationModel:
    conversation.messages.extend(
        [
            MessageModel(
                id=str(uuid4()),
                role="user",
                content=user_message,
            ),
            MessageModel(
                id=str(uuid4()),
                role="assistant",
                content=assistant_message,
                response_json=response_json,
            ),
        ]
    )

    conversation.current_trip_json = (
        current_trip_json
    )
    conversation.latest_response_json = response_json
    conversation.title = title

    await session.commit()

    return await get_conversation(
        session=session,
        conversation_id=conversation.id,
        user_id=conversation.user_id,
    )


async def delete_conversation(
    session: AsyncSession,
    conversation: ConversationModel,
) -> None:
    await session.delete(conversation)
    await session.commit()