from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


BACKEND_DIRECTORY = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    app_name: str = "Travel Planner API"
    environment: str = "development"
    frontend_url: str = "http://localhost:5173"

    llm_provider: Literal["openai", "gemini", "groq", "anthropic"] = "openai"
    llm_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6.2-sol"
    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-2.5-flash"
    groq_api_key: SecretStr | None = None
    groq_model: str = "llama-3.3-70b-versatile"
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-3-5-haiku-latest"

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIRECTORY / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    jwt_secret_key: SecretStr
    jwt_expiry_minutes: int = 480
    cookie_secure: bool = False

    admin_email: str
    admin_password: SecretStr

    @model_validator(mode="after")
    def validate_llm_api_key(self) -> "Settings":
        api_key = self.get_provider_api_key()

        if not api_key.strip():
            raise ValueError(
                "Set the API key for the selected LLM_PROVIDER "
                "or set LLM_API_KEY."
            )

        return self

    def get_provider_api_key(self) -> str:
        provider_key = getattr(
            self,
            f"{self.llm_provider}_api_key",
        )
        for api_key in (provider_key, self.llm_api_key):
            if api_key is not None:
                value = api_key.get_secret_value()
                if value.strip():
                    return value

        raise ValueError(
            "Set the API key for the selected LLM_PROVIDER "
            "or set LLM_API_KEY."
        )

    def get_provider_model(self) -> str:
        return getattr(self, f"{self.llm_provider}_model")


@lru_cache
def get_settings() -> Settings:
    return Settings()