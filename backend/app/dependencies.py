from fastapi import (
    Cookie,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    COOKIE_NAME,
    decode_access_token,
)
from app.models.database import (
    get_database_session,
)
from app.models.user import UserModel
from app.repositories.user_repository import (
    get_user_by_id,
)


async def get_current_user(
    access_token: str | None = Cookie(
        default=None,
        alias=COOKIE_NAME,
    ),
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> UserModel:
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    try:
        payload = decode_access_token(
            access_token,
        )
        user_id = payload.get("sub")
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        ) from error

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
        )

    user = await get_user_by_id(
        session,
        user_id,
    )

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account unavailable.",
        )

    return user


async def require_admin(
    user: UserModel = Depends(
        get_current_user,
    ),
) -> UserModel:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    return user