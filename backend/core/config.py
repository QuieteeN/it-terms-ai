
# backend/core/config.py

from functools import lru_cache

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


_DEFAULT_JWT_SECRET = "change_me_to_a_long_random_string"
_ALLOWED_BACKENDS = frozenset({"auto", "ollama", "huggingface"})


class Settings(BaseSettings):
    # Application
    PROJECT_NAME: str = "IT Terms AI"
    DEBUG: bool = True
    EVAL_MODE: str = "full"
    ACTIVE_LEARNING_ENABLED: bool = True

    # CORS
    CORS_ORIGINS: str = ""

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            item.strip()
            for item in self.CORS_ORIGINS.split(",")
            if item.strip()
        ]

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./it_terms.db"

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        url = self.DATABASE_URL

        if url.startswith("postgresql://"):
            return url.replace(
                "postgresql://", "postgresql+asyncpg://", 1
            )

        if url.startswith("sqlite:///"):
            return url.replace(
                "sqlite:///", "sqlite+aiosqlite:///", 1
            )

        return url

    # LLM backend
    LLM_BACKEND: str = "ollama"
    FALLBACK_TO_HF_ON_ERROR: bool = False

    @field_validator("LLM_BACKEND")
    @classmethod
    def validate_backend(cls, value: str) -> str:
        if value not in _ALLOWED_BACKENDS:
            raise ValueError(
                f"LLM_BACKEND must be one of "
                f"{sorted(_ALLOWED_BACKENDS)}, got '{value}'"
            )
        return value

    # Ollama
    OLLAMA_HOST: str = "localhost"
    OLLAMA_PORT: int = 11434

    LLM_MODEL: str = "qwen2.5:3b"
    CRITIC_MODEL: str = "qwen2.5:3b"
    EDITOR_MODEL: str = "qwen2.5:3b"

    @property
    def ollama_url(self) -> str:
        return (
            f"http://{self.OLLAMA_HOST}:"
            f"{self.OLLAMA_PORT}/api/generate"
        )

    # Hugging Face
    HF_TOKEN: str | None = None
    HF_MODEL: str = "Qwen/Qwen2.5-0.5B-Instruct"

    # Qdrant
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION_NAME: str = "it_terms_vectors"
    QDRANT_API_KEY: str | None = None

    @property
    def qdrant_url(self) -> str:
        return (
            f"http://{self.QDRANT_HOST}:{self.QDRANT_PORT}"
        )

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Security
    JWT_SECRET_KEY: str = Field(
        default=_DEFAULT_JWT_SECRET,
        repr=False,
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 10080

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if not self.DEBUG:
            if (
                self.JWT_SECRET_KEY == _DEFAULT_JWT_SECRET
                or len(self.JWT_SECRET_KEY) < 32
            ):
                raise ValueError(
                    "JWT_SECRET_KEY must contain at least "
                    "32 characters and must not be the "
                    "default value when DEBUG=false"
                )

        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()