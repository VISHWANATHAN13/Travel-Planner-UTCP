from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)


class SignupRequest(BaseModel):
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


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=1,
        max_length=128,
    )

    @field_validator("email")
    @classmethod
    def normalize_email(
        cls,
        value: EmailStr,
    ) -> str:
        return str(value).strip().casefold()


class UserRead(BaseModel):
    id: str
    email: str
    role: Literal["user", "admin"]
    is_active: bool
    login_count: int
    last_login_at: datetime | None
    created_at: datetime