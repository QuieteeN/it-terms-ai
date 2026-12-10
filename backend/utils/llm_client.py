"""Ollama HTTP client with explicit failures and small CPU-friendly defaults."""
import asyncio
import logging
import httpx
from backend.core.config import get_settings
from backend.core.exceptions import EngineUnavailableError, LLMTimeoutError, LLMResponseError

logger=logging.getLogger(__name__)

async def call_ollama_with_model(prompt: str, model: str | None = None) -> str:
    settings=get_settings()
    model=model or settings.LLM_MODEL
    payload={'model':model,'prompt':prompt,'stream':False,'options':{'temperature':0.1,'seed':42,'num_predict':320}, 'keep_alive':'2m'}
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(200,connect=10)) as client:
                response=await client.post(settings.ollama_url,json=payload)
                response.raise_for_status()
                result=response.json()
            text=result.get('response','')
            if not isinstance(text,str) or not text.strip():
                raise LLMResponseError('Ollama returned empty response')
            return text.strip()
        except httpx.TimeoutException as exc:
            if attempt==1: raise LLMTimeoutError(f'Ollama timed out for model {model}') from exc
        except (httpx.ConnectError, httpx.NetworkError) as exc:
            if attempt==1: raise EngineUnavailableError('Ollama connection unavailable') from exc
        except httpx.HTTPStatusError as exc:
            raise EngineUnavailableError(f'Ollama HTTP status {exc.response.status_code}; check model availability') from exc
        if attempt==0:
            await asyncio.sleep(1)
    raise EngineUnavailableError('Ollama unavailable')
