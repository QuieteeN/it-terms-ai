
# tests/unit/test_config.py

"""Unit tests for IT Terms AI settings."""

import pytest

from backend.core.config import Settings, get_settings


def make_settings(**overrides) -> Settings:
    """Create settings without reading the .env file."""
    return Settings(_env_file=None, **overrides)


class TestSettingsDefaults:
    def test_project_name_default(self):
        s = make_settings()
        assert s.PROJECT_NAME == "IT Terms AI"

    def test_debug_default(self):
        s = make_settings()
        assert isinstance(s.DEBUG, bool)

    def test_llm_backend_default(self):
        s = make_settings()
        assert s.LLM_BACKEND == "ollama"

    def test_llm_model_default(self):
        s = make_settings()
        assert s.LLM_MODEL == "qwen2.5:3b"

    def test_eval_mode_is_plain_string(self):
        s = make_settings(EVAL_MODE="future_mode")
        assert s.EVAL_MODE == "future_mode"


class TestAsyncDatabaseUrl:
    def test_sqlite_to_aiosqlite(self):
        s = make_settings(
            DATABASE_URL="sqlite:///./test.db"
        )
        assert s.ASYNC_DATABASE_URL == (
            "sqlite+aiosqlite:///./test.db"
        )

    def test_postgresql_to_asyncpg(self):
        s = make_settings(
            DATABASE_URL="postgresql://user:pass@host:5432/db"
        )
        assert s.ASYNC_DATABASE_URL == (
            "postgresql+asyncpg://user:pass@host:5432/db"
        )

    def test_already_async_unchanged(self):
        url = "postgresql+asyncpg://u:p@h:5432/db"
        s = make_settings(DATABASE_URL=url)
        assert s.ASYNC_DATABASE_URL == url


class TestUrls:
    def test_ollama_url(self):
        s = make_settings(
            OLLAMA_HOST="myhost",
            OLLAMA_PORT=9999,
        )
        assert s.ollama_url == (
            "http://myhost:9999/api/generate"
        )

    def test_qdrant_url(self):
        s = make_settings(
            QDRANT_HOST="qdrant.local",
            QDRANT_PORT=6334,
        )
        assert s.qdrant_url == (
            "http://qdrant.local:6334"
        )


class TestCorsOrigins:
    def test_empty_returns_empty_list(self):
        s = make_settings(CORS_ORIGINS="")
        assert s.cors_origins_list == []

    def test_single_origin(self):
        s = make_settings(
            CORS_ORIGINS="https://a.com"
        )
        assert s.cors_origins_list == [
            "https://a.com"
        ]

    def test_multiple_with_spaces(self):
        s = make_settings(
            CORS_ORIGINS="https://a.com , https://b.com"
        )
        assert s.cors_origins_list == [
            "https://a.com",
            "https://b.com",
        ]

    def test_ignores_empty_entries(self):
        s = make_settings(
            CORS_ORIGINS="https://a.com,,https://b.com,"
        )
        assert s.cors_origins_list == [
            "https://a.com",
            "https://b.com",
        ]


class TestLLMBackendValidation:
    def test_invalid_backend_raises(self):
        with pytest.raises(
            ValueError,
            match="LLM_BACKEND must be one of",
        ):
            make_settings(LLM_BACKEND="google")

    def test_valid_ollama_backend(self):
        s = make_settings(LLM_BACKEND="ollama")
        assert s.LLM_BACKEND == "ollama"

    def test_valid_huggingface_backend(self):
        s = make_settings(LLM_BACKEND="huggingface")
        assert s.LLM_BACKEND == "huggingface"

    def test_valid_auto_backend(self):
        s = make_settings(LLM_BACKEND="auto")
        assert s.LLM_BACKEND == "auto"


class TestProductionSecrets:
    def test_debug_true_allows_default_secret(self):
        s = make_settings(DEBUG=True)
        assert s.DEBUG is True

    def test_debug_false_rejects_default_secret(self):
        with pytest.raises(
            ValueError,
            match="JWT_SECRET_KEY",
        ):
            make_settings(DEBUG=False)

    def test_debug_false_rejects_short_secret(self):
        with pytest.raises(
            ValueError,
            match="at least 32 characters",
        ):
            make_settings(
                DEBUG=False,
                JWT_SECRET_KEY="short",
            )

    def test_debug_false_accepts_long_secret(self):
        s = make_settings(
            DEBUG=False,
            JWT_SECRET_KEY="x" * 64,
        )
        assert s.DEBUG is False


class TestGetSettingsSingleton:
    def test_returns_same_object(self):
        s1 = get_settings()
        s2 = get_settings()
        assert s1 is s2

    def test_returns_settings_instance(self):
        assert isinstance(get_settings(), Settings)
