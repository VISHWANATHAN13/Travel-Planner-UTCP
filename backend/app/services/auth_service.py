from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.security import (
    hash_password,
    verify_password,
)
from app.models.conversation import ConversationModel
from app.models.user import UserModel
from app.repositories.user_repository import (
    get_user_by_email,
)


settings = get_settings()


async def register_user(
    session: AsyncSession,
    email: str,
    password: str,
    role: str = "user",
) -> UserModel:
    normalized_email = email.strip().casefold()

    existing = await get_user_by_email(
        session,
        normalized_email,
    )

    if existing is not None:
        raise ValueError(
            "An account with this email already exists."
        )

    user = UserModel(
        id=str(uuid4()),
        email=normalized_email,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
    )

    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user


async def authenticate_user(
    session: AsyncSession,
    email: str,
    password: str,
) -> UserModel:
    user = await get_user_by_email(
        session,
        email.strip().casefold(),
    )

    if (
        user is None
        or not verify_password(
            password,
            user.password_hash,
        )
    ):
        raise ValueError(
            "Incorrect email or password."
        )

    if not user.is_active:
        raise PermissionError(
            "This account has been disabled."
        )

    user.login_count += 1
    user.last_login_at = datetime.now(timezone.utc)

    await session.commit()
    await session.refresh(user)

    return user


async def bootstrap_admin(
    session: AsyncSession,
) -> UserModel:
    email = settings.admin_email.strip().casefold()

    existing = await get_user_by_email(
        session,
        email,
    )

    if existing is not None:
        admin = existing

        if admin.role != "admin":
            admin.role = "admin"
            admin.is_active = True
            admin.password_hash = hash_password(
                settings.admin_password
                .get_secret_value()
            )

            await session.commit()
            await session.refresh(admin)
    else:
        admin = await register_user(
            session=session,
            email=email,
            password=(
                settings.admin_password
                .get_secret_value()
            ),
            role="admin",
        )

    # Preserve legacy anonymous conversations by
    # assigning them to the bootstrap admin.
    await session.execute(
        update(ConversationModel)
        .where(
            ConversationModel.user_id.is_(None)
        )
        .values(user_id=admin.id)
    )

    await session.commit()

    return admin