import pytest
from unittest.mock import AsyncMock
from backend.services import pipeline

@pytest.mark.asyncio
async def test_baseline_has_no_faked_score(monkeypatch):
    class FakeDB: pass
    async def fake(prompt, model=None):
        return 'API — интерфейс, с помощью которого программы отправляют запросы и обмениваются данными. Пример: приложение получает прогноз погоды через API.'
    monkeypatch.setattr(pipeline,'generate_text',fake)
    result=await pipeline.explain_term('API','baseline',FakeDB(),save=False)
    assert result['critic_score'] is None
    assert result['answer'].startswith('API')
    assert not result['sources']

@pytest.mark.asyncio
async def test_wrong_mode_rejected():
    from backend.core.exceptions import UnknownEvalModeError
    with pytest.raises(UnknownEvalModeError):
        await pipeline.explain_term('API','unknown',None,save=False)
