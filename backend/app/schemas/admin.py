from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)


class AdminStatistics(BaseModel):
    registered_users: int
    active_users: int
    users_who_logged_in: int
    total_logins: int


class AdminCreateUserRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=10,
        max_length=128,
    )

    @field_validator("email")
    @classmethod
    def normalize_email(
        cls,
        value: EmailStr,
    ) -> str:
        return str(value).strip().casefold()


class AdminUserRead(BaseModel):
    id: str
    email: str
    role: str
    is_active: bool
    login_count: int
    last_login_at: datetime | None
    created_at: datetime