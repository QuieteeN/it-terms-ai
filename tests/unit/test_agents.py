import pytest
from unittest.mock import AsyncMock
from backend.agents.validator import Validator
from backend.agents.critic import Critic, Critique, parse_first_json
from backend.agents.supervisor import Supervisor

@pytest.mark.asyncio
async def test_validator_flags_missing_example():
    v=await Validator().process('API','API — программный интерфейс приложения, который позволяет программам обмениваться запросами и результатами обработки.')
    assert not v.passed
    assert any('пример' in i.lower() for i in v.issues)

def test_json_extraction():
    assert parse_first_json('text {"overall_score": 8, "issues": []} suffix')['overall_score']==8

@pytest.mark.asyncio
async def test_critic_failure_not_faked():
    c=Critic()
    c._call_llm=AsyncMock(side_effect=RuntimeError('down'))
    value=await c.process('API','draft','context')
    assert value.overall_score is None and value.failed

def test_budget():
    assert Supervisor.adaptive_budget(None,[],True)==3
    assert Supervisor.adaptive_budget(3,[],True)==3
    assert Supervisor.adaptive_budget(5,[],True)==2
    assert Supervisor.adaptive_budget(8,['wrong'],True)==1
    assert Supervisor.adaptive_budget(8,[],True)==0

@pytest.mark.asyncio
async def test_supervisor_preserves_on_critic_failure():
    supervisor=Supervisor()
    supervisor.critic.process=AsyncMock(return_value=Critique(None,['LLM down'],True))
    result=await supervisor.process('Docker','draft','context')
    assert result.final=='draft' and result.critic_failed
