import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user
from app.llm.adapters import LLMProviderError
from app.models.database import (
    get_database_session,
)
from app.models.user import UserModel
from app.schemas.conversation import (
    ConversationState,
    PersistentMessageRequest,
)
from app.services.session_service import (
    load_conversation,
    process_persistent_message,
    remove_conversation,
    start_conversation,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post(
    "/conversations",
    response_model=ConversationState,
)
async def create_persistent_conversation(
    user: UserModel = Depends(
        get_current_user,
    ),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> ConversationState:
    return await start_conversation(
        session=session,
        user_id=user.id,
    )


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationState,
)
async def get_persistent_conversation(
    conversation_id: str,
    user: UserModel = Depends(
        get_current_user,
    ),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> ConversationState:
    try:
        return await load_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user.id,
        )
    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=ConversationState,
)
async def send_persistent_message(
    conversation_id: str,
    request: PersistentMessageRequest,
    user: UserModel = Depends(
        get_current_user,
    ),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> ConversationState:
    try:
        return await process_persistent_message(
            session=session,
            conversation_id=conversation_id,
            user_id=user.id,
            message=request.message.strip(),
        )
    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error
    except ValidationError as error:
        logger.exception(
            "Persistent trip validation failed"
        )

        raise HTTPException(
            status_code=422,
            detail=error.errors(
                include_context=False,
                include_url=False,
            ),
        ) from error
    except LLMProviderError as error:
        logger.exception("LLM provider %s request failed", error.provider)

        raise HTTPException(
            status_code=502,
            detail=(
                f"{error.provider} request failed: "
                f"{error.cause_type}"
            ),
        ) from error


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_persistent_conversation(
    conversation_id: str,
    user: UserModel = Depends(
        get_current_user,
    ),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> Response:
    try:
        await remove_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user.id,
        )
    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )