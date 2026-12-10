from backend.agents.base import Agent
from backend.agents.prompts import EDITOR_PROMPT
from backend.core.config import get_settings

class Editor(Agent):
    async def process(self, term: str, draft: str, context: str, issues: list[str]) -> str:
        if not issues: return draft
        prompt=EDITOR_PROMPT.format(term=term,draft=draft,context=context,issues='; '.join(issues))
        return (await self._call_llm(prompt, model=get_settings().EDITOR_MODEL)).strip()
