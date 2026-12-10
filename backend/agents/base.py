from abc import ABC, abstractmethod

class BaseAgent(ABC):
    @abstractmethod
    async def process(self, *args, **kwargs):
        raise NotImplementedError

class Agent(BaseAgent):
    async def _call_llm(self, prompt: str, *, model: str | None = None) -> str:
        from backend.services.llm_service import generate_text
        return await generate_text(prompt, model=model)
