
# tests/unit/test_exceptions.py

"""Unit tests for IT Terms AI exceptions."""

from fastapi import status

from backend.core.exceptions import (
    ITTermsAIError,
    ConfigurationError,
    EngineFallbackTriggeredError,
    EngineUnavailableError,
    TermNotFoundError,
    ReviewItemNotFoundError,
    UnknownEvalModeError,
)


class TestITTermsAIError:
    def test_default_code_and_status(self):
        e = ITTermsAIError("boom")
        assert e.code == "it_terms_ai_error"
        assert e.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert e.context == {}

    def test_to_dict_without_context(self):
        e = ITTermsAIError("boom")
        assert e.to_dict() == {
            "detail": "boom",
            "code": "it_terms_ai_error",
        }

    def test_to_dict_with_context(self):
        e = ITTermsAIError(
            "boom",
            context={"term": "Docker"},
        )
        assert e.to_dict() == {
            "detail": "boom",
            "code": "it_terms_ai_error",
            "context": {"term": "Docker"},
        }

    def test_override_code(self):
        e = ITTermsAIError("boom", code="custom")
        assert e.code == "custom"

    def test_override_status_code(self):
        e = ITTermsAIError("boom", status_code=418)
        assert e.status_code == 418


class TestSubclasses:
    def test_engine_unavailable_is_502(self):
        e = EngineUnavailableError("Ollama unavailable")
        assert e.status_code == status.HTTP_502_BAD_GATEWAY
        assert e.code == "engine_unavailable"

    def test_engine_fallback_is_503(self):
        e = EngineFallbackTriggeredError("switched")
        assert e.status_code == status.HTTP_503_SERVICE_UNAVAILABLE

    def test_unknown_eval_mode_is_400(self):
        e = UnknownEvalModeError("bad mode")
        assert e.status_code == status.HTTP_400_BAD_REQUEST
        assert isinstance(e, ConfigurationError)

    def test_not_found_errors_are_404(self):
        term_error = TermNotFoundError("Docker not found")
        review_error = ReviewItemNotFoundError("Review not found")

        assert term_error.status_code == status.HTTP_404_NOT_FOUND
        assert review_error.status_code == status.HTTP_404_NOT_FOUND

    def test_all_inherit_from_base(self):
        for cls in [
            EngineUnavailableError,
            UnknownEvalModeError,
            TermNotFoundError,
            ReviewItemNotFoundError,
        ]:
            assert issubclass(cls, ITTermsAIError)
