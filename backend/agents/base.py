from abc import ABC, abstractmethod
from backend.core.exceptions import EngineUnavailableError

class BaseAgent(ABC):
    @abstractmethod
    async def process(self, *args, **kwargs):
        raise NotImplementedError

class Agent(BaseAgent):
    async def _call_llm(self, prompt: str, *, model: str | None = None) -> str:
        # Step 8 wires this to a real local model; never fabricate a reply.
        raise EngineUnavailableError('LLM client has not been initialized')
