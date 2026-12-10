"""Select Ollama or local Hugging Face model; never silently fake responses."""
import asyncio
import logging
from backend.core.config import get_settings
from backend.utils.llm_client import call_ollama_with_model
from backend.core.exceptions import EngineError

logger=logging.getLogger(__name__)

async def generate_text(prompt: str, model: str | None = None) -> str:
    settings=get_settings()
    backend=settings.LLM_BACKEND
    if backend=='huggingface':
        from backend.utils.hf_llm import generate_hf
        return await asyncio.to_thread(generate_hf,prompt)
    try:
        return await call_ollama_with_model(prompt,model or settings.LLM_MODEL)
    except EngineError:
        if not settings.FALLBACK_TO_HF_ON_ERROR:
            raise
        logger.warning('Ollama failed; switching to Hugging Face after explicit fallback setting')
        from backend.utils.hf_llm import generate_hf
        return await asyncio.to_thread(generate_hf,prompt)
