from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)
from sqlalchemy import (
    delete,
    func,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import require_admin
from app.models.conversation import (
    ConversationModel,
    MessageModel,
)
from app.models.database import get_database_session
from app.models.user import UserModel
from app.schemas.admin import (
    AdminCreateUserRequest,
    AdminStatistics,
    AdminUserRead,
)
from app.services.auth_service import register_user


router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
)


def serialize_user(
    user: UserModel,
) -> AdminUserRead:
    return AdminUserRead(
        id=user.id,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        login_count=user.login_count,
        last_login_at=user.last_login_at,
        created_at=user.created_at,
    )


@router.get(
    "/stats",
    response_model=AdminStatistics,
)
async def get_admin_statistics(
    _: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> AdminStatistics:
    registered_users = await session.scalar(
        select(func.count(UserModel.id)).where(
            UserModel.role == "user",
        )
    )

    active_users = await session.scalar(
        select(func.count(UserModel.id)).where(
            UserModel.role == "user",
            UserModel.is_active.is_(True),
        )
    )

    users_who_logged_in = await session.scalar(
        select(func.count(UserModel.id)).where(
            UserModel.role == "user",
            UserModel.login_count > 0,
        )
    )

    total_logins = await session.scalar(
        select(
            func.coalesce(
                func.sum(UserModel.login_count),
                0,
            )
        ).where(
            UserModel.role == "user",
        )
    )

    return AdminStatistics(
        registered_users=registered_users or 0,
        active_users=active_users or 0,
        users_who_logged_in=(
            users_who_logged_in or 0
        ),
        total_logins=total_logins or 0,
    )


@router.get(
    "/users",
    response_model=list[AdminUserRead],
)
async def list_users(
    _: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> list[AdminUserRead]:
    result = await session.execute(
        select(UserModel)
        .where(UserModel.role == "user")
        .order_by(UserModel.created_at.desc())
    )

    return [
        serialize_user(user)
        for user in result.scalars().all()
    ]


@router.post(
    "/users",
    response_model=AdminUserRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    request: AdminCreateUserRequest,
    _: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> AdminUserRead:
    try:
        user = await register_user(
            session=session,
            email=str(request.email),
            password=request.password,
            role="user",
        )
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    return serialize_user(user)


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def remove_user(
    user_id: str,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> Response:
    user = await session.get(
        UserModel,
        user_id,
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    if user.id == admin.id or user.role == "admin":
        raise HTTPException(
            status_code=400,
            detail="Administrator accounts cannot be removed.",
        )

    conversation_ids = select(
        ConversationModel.id
    ).where(
        ConversationModel.user_id == user.id,
    )

    await session.execute(
        delete(MessageModel).where(
            MessageModel.conversation_id.in_(
                conversation_ids,
            )
        )
    )

    await session.execute(
        delete(ConversationModel).where(
            ConversationModel.user_id == user.id,
        )
    )

    await session.delete(user)
    await session.commit()

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )