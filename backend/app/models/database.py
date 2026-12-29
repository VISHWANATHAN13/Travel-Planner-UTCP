from collections.abc import AsyncIterator
from pathlib import Path

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase


BACKEND_DIRECTORY = Path(__file__).resolve().parents[2]
DATABASE_PATH = (
    BACKEND_DIRECTORY / "travel_planner.db"
)
DATABASE_URL = (
    f"sqlite+aiosqlite:///{DATABASE_PATH}"
)


class Base(DeclarativeBase):
    pass


engine = create_async_engine(
    DATABASE_URL,
    echo=False,
)


AsyncSessionFactory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_database_session(
) -> AsyncIterator[AsyncSession]:
    async with AsyncSessionFactory() as session:
        yield session


async def initialize_database() -> None:
    # Import every model before create_all().
    from app.models.conversation import (  # noqa: F401
        ConversationModel,
        MessageModel,
    )
    from app.models.user import (  # noqa: F401
        UserModel,
    )

    async with engine.begin() as connection:
        await connection.run_sync(
            Base.metadata.create_all,
        )

        # Migrate databases created before conversations
        # were associated with authenticated users.
        result = await connection.exec_driver_sql(
            "PRAGMA table_info(conversations)"
        )

        columns = {
            row[1]
            for row in result.fetchall()
        }

        if "user_id" not in columns:
            await connection.exec_driver_sql(
                "ALTER TABLE conversations "
                "ADD COLUMN user_id VARCHAR(36)"
            )

        await connection.exec_driver_sql(
            "CREATE INDEX IF NOT EXISTS "
            "ix_conversations_user_id "
            "ON conversations(user_id)"
        )