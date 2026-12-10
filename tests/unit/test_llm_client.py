import pytest
from unittest.mock import AsyncMock
from backend.agents.editor import Editor
from backend.core.config import get_settings

@pytest.mark.asyncio
async def test_agent_uses_real_service(monkeypatch):
    import backend.services.llm_service as svc
    async def fake(prompt, model=None): return 'response'
    monkeypatch.setattr(svc,'generate_text',fake)
    assert await Editor()._call_llm('hello')=='response'

@pytest.mark.asyncio
async def test_no_silent_fallback(monkeypatch):
    import backend.services.llm_service as svc
    from backend.core.exceptions import EngineUnavailableError
    async def broken(prompt,model=None): raise EngineUnavailableError('offline')
    monkeypatch.setattr(svc,'call_ollama_with_model',broken)
    get_settings.cache_clear()
    monkeypatch.setenv('FALLBACK_TO_HF_ON_ERROR','false')
    try:
        with pytest.raises(EngineUnavailableError): await svc.generate_text('hi')
    finally:
        get_settings.cache_clear()
