from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.security import (
    COOKIE_NAME,
    create_access_token,
)
from app.dependencies import get_current_user
from app.models.database import (
    get_database_session,
)
from app.models.user import UserModel
from app.schemas.auth import (
    LoginRequest,
    SignupRequest,
    UserRead,
)
from app.services.auth_service import (
    authenticate_user,
    register_user,
)


settings = get_settings()

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


def set_auth_cookie(
    response: Response,
    user: UserModel,
) -> None:
    token = create_access_token(
        user_id=user.id,
        role=user.role,
    )

    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.jwt_expiry_minutes * 60,
        path="/",
    )


def user_response(
    user: UserModel,
) -> UserRead:
    return UserRead(
        id=user.id,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        login_count=user.login_count,
        last_login_at=user.last_login_at,
        created_at=user.created_at,
    )


@router.post(
    "/signup",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
async def signup(
    request: SignupRequest,
    response: Response,
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> UserRead:
    try:
        user = await register_user(
            session=session,
            email=str(request.email),
            password=request.password,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    set_auth_cookie(response, user)
    return user_response(user)


@router.post(
    "/login",
    response_model=UserRead,
)
async def login(
    request: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(
        get_database_session,
    ),
) -> UserRead:
    try:
        user = await authenticate_user(
            session=session,
            email=str(request.email),
            password=request.password,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=401,
            detail=str(error),
        ) from error
    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        ) from error

    set_auth_cookie(response, user)
    return user_response(user)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def logout(response: Response) -> None:
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
    )

    return response


@router.get(
    "/me",
    response_model=UserRead,
)
async def get_me(
    user: UserModel = Depends(
        get_current_user,
    ),
) -> UserRead:
    return user_response(user)