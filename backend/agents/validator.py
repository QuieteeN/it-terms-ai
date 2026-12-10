"""Deterministic, rule-based validation (no LLM calls)."""
import re
from dataclasses import dataclass
from backend.agents.base import BaseAgent

@dataclass
class ValidationResult:
    passed: bool
    issues: list[str]

class Validator(BaseAgent):
    async def process(self, term: str, text: str) -> ValidationResult:
        problems=[]
        text=text.strip()
        if len(text) < 70: problems.append('Ответ слишком короткий для полноценного объяснения')
        if len(text) > 3500: problems.append('Ответ слишком длинный')
        if not re.search(r'[А-Яа-яЁё]', text): problems.append('Нет русского объяснения')
        if 'пример:' not in text.lower(): problems.append('Нет отдельного практического примера')
        if re.search(r'\b(?:TODO|FIXME|TBD)\b|\{\{.*?\}\}',text,re.I): problems.append('Не заполнен шаблон')
        if re.search(r'[\u4e00-\u9fff]',text): problems.append('Присутствует китайская письменность')
        if not term.strip(): problems.append('Не задан термин')
        return ValidationResult(not problems, problems)
