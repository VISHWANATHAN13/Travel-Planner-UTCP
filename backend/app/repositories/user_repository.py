from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import UserModel


async def get_user_by_id(
    session: AsyncSession,
    user_id: str,
) -> UserModel | None:
    return await session.get(
        UserModel,
        user_id,
    )


async def get_user_by_email(
    session: AsyncSession,
    email: str,
) -> UserModel | None:
    result = await session.execute(
        select(UserModel).where(
            UserModel.email == email.casefold()
        )
    )

    return result.scalar_one_or_none()