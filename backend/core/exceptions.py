
# backend/core/exceptions.py
from __future__ import annotations

from typing import Any
from fastapi import status


class ITTermsAIError(Exception):
    """Base exception for IT Terms AI."""

    code: str = "it_terms_ai_error"
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        status_code: int | None = None,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message

        if code is not None:
            self.code = code

        if status_code is not None:
            self.status_code = status_code

        self.context = dict(context or {})

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "detail": self.message,
            "code": self.code,
        }
        if self.context:
            payload["context"] = self.context
        return payload

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"code={self.code!r}, message={self.message!r}, "
            f"context={self.context!r})"
        )


# Configuration errors

class ConfigurationError(ITTermsAIError):
    code = "configuration_error"


class UnknownEvalModeError(ConfigurationError):
    code = "unknown_eval_mode"
    status_code = status.HTTP_400_BAD_REQUEST


# LLM errors

class EngineError(ITTermsAIError):
    code = "engine_error"
    status_code = status.HTTP_502_BAD_GATEWAY


class EngineUnavailableError(EngineError):
    code = "engine_unavailable"


class EngineFallbackTriggeredError(EngineError):
    code = "engine_fallback_triggered"
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE


class ModelNotLoadedError(EngineError):
    code = "model_not_loaded"


class LLMTimeoutError(EngineError):
    code = "llm_timeout"
    status_code = status.HTTP_504_GATEWAY_TIMEOUT


class LLMResponseError(EngineError):
    code = "llm_response_error"


# RAG and retrieval errors

class RetrievalError(ITTermsAIError):
    code = "retrieval_error"
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE


class VectorStoreUnavailableError(RetrievalError):
    code = "vector_store_unavailable"


class EmbeddingError(RetrievalError):
    code = "embedding_error"


class BM25IndexNotInitializedError(RetrievalError):
    code = "bm25_not_initialized"


# Knowledge base errors

class KnowledgeBaseError(ITTermsAIError):
    code = "knowledge_base_error"


class TermNotFoundError(KnowledgeBaseError):
    code = "term_not_found"
    status_code = status.HTTP_404_NOT_FOUND


class DuplicateTermError(KnowledgeBaseError):
    code = "duplicate_term"
    status_code = status.HTTP_409_CONFLICT


class ImportFormatError(KnowledgeBaseError):
    code = "import_format_error"
    status_code = status.HTTP_400_BAD_REQUEST


# Agent errors

class AgentError(ITTermsAIError):
    code = "agent_error"


class ValidationFailedError(AgentError):
    code = "validation_failed"
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT


class CriticFailureError(AgentError):
    code = "critic_failure"


class EditorFailureError(AgentError):
    code = "editor_failure"


# Human-in-the-Loop errors

class HITLError(ITTermsAIError):
    code = "hitl_error"


class ReviewItemNotFoundError(HITLError):
    code = "review_item_not_found"
    status_code = status.HTTP_404_NOT_FOUND


class CorrectionConflictError(HITLError):
    code = "correction_conflict"
    status_code = status.HTTP_409_CONFLICT


# Background worker errors

class WorkerError(ITTermsAIError):
    code = "worker_error"


class IndexRebuildError(WorkerError):
    code = "index_rebuild_error"
