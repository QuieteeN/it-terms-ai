"""LLM-as-a-Judge. Unavailable model -> failed=True, not invented score."""
import json
import logging
from dataclasses import dataclass
from backend.agents.base import Agent
from backend.agents.prompts import CRITIC_PROMPT
from backend.core.config import get_settings

@dataclass
class Critique:
    overall_score: float | None
    issues: list[str]
    failed: bool = False

def parse_first_json(text: str) -> dict:
    decoder=json.JSONDecoder()
    for i,ch in enumerate(text):
        if ch=='{':
            try:
                data,_=decoder.raw_decode(text[i:])
                if isinstance(data,dict): return data
            except json.JSONDecodeError:
                continue
    raise ValueError('No JSON object in Critic response')

logger = logging.getLogger(__name__)

class Critic(Agent):
    async def process(self, term: str, draft: str, context: str) -> Critique:
        prompt=CRITIC_PROMPT.format(term=term,draft=draft,context=context)
        try:
            result=await self._call_llm(prompt, model=get_settings().CRITIC_MODEL)
            parsed=parse_first_json(result)
            value=parsed.get('overall_score')
            if isinstance(value,bool): raise ValueError('Boolean score')
            score=float(value)
            if not 0 <= score <= 10: raise ValueError('Score out of range')
            issues=parsed.get('issues',[])
            if not isinstance(issues,list): raise ValueError('Issues must be list')
            return Critique(score, [str(item)[:300] for item in issues[:12]], False)
        except Exception as exc:
            logger.exception(
                "Critic failed for term %r: %s",
                term,
                type(exc).__name__,
            )
            return Critique(
                None,
                ['Не удалось достоверно получить оценку Critic'],
                True,
            )
