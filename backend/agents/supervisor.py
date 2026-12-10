"""Orchestrates agents with adaptive retries, improvement checks and rollback."""
from dataclasses import dataclass, field
from backend.agents.validator import Validator
from backend.agents.critic import Critic, Critique
from backend.agents.editor import Editor
from backend.core.constants import CRITIC_PASS_THRESHOLD, ADAPTIVE_BUDGET_LOW, ADAPTIVE_BUDGET_MID

@dataclass
class SupervisedAnswer:
    draft: str
    final: str
    critic_score: float | None
    validation_passed: bool
    critic_failed: bool
    reasoning_log: list[dict] = field(default_factory=list)

class Supervisor:
    def __init__(self, validator=None, critic=None, editor=None):
        self.validator=validator or Validator()
        self.critic=critic or Critic()
        self.editor=editor or Editor()

    @staticmethod
    def adaptive_budget(score: float | None, issues: list[str], validated: bool) -> int:
        if score is None or score < ADAPTIVE_BUDGET_LOW: return 3
        if score < ADAPTIVE_BUDGET_MID: return 2
        return 1 if issues or not validated else 0

    async def process(self, term: str, draft: str, context: str) -> SupervisedAnswer:
        log: list[dict]=[]
        validation=await self.validator.process(term,draft)
        critique=await self.critic.process(term,draft,context)
        log.append({'stage':'initial','validation_issues':validation.issues,'score':critique.overall_score,'critic_failed':critique.failed})
        current=draft
        if critique.failed:
            return SupervisedAnswer(draft,current,None,validation.passed,True,log)
        budget=self.adaptive_budget(critique.overall_score, validation.issues+critique.issues, validation.passed)
        for iteration in range(budget):
            issues=validation.issues+critique.issues
            if not issues and critique.overall_score is not None and critique.overall_score >= CRITIC_PASS_THRESHOLD: break
            if not issues and critique.overall_score is not None and critique.overall_score < CRITIC_PASS_THRESHOLD:
                issues=['Низкая оценка: сделай определение точнее и проверь практический пример']
            try:
                candidate=await self.editor.process(term,current,context,issues)
                if not candidate or candidate == current:
                    log.append({'stage':'edit','iteration':iteration+1,'accepted':False,'reason':'no change'})
                    break
                candidate_validation=await self.validator.process(term,candidate)
                candidate_critique=await self.critic.process(term,candidate,context)
            except Exception as exc:
                log.append({'stage':'editor_error','iteration':iteration+1,'error_type':type(exc).__name__})
                break
            improved=(not candidate_critique.failed and candidate_critique.overall_score is not None
                      and critique.overall_score is not None
                      and (candidate_critique.overall_score > critique.overall_score or
                           (candidate_critique.overall_score == critique.overall_score and len(candidate_critique.issues+candidate_validation.issues) < len(critique.issues+validation.issues)))
                      and (not validation.passed or candidate_validation.passed))
            log.append({'stage':'edit','iteration':iteration+1,'new_score':candidate_critique.overall_score,'accepted':improved,'issues':candidate_validation.issues+candidate_critique.issues})
            if not improved: break  # rollback to previous text and score
            current,validation,critique=candidate,candidate_validation,candidate_critique
        return SupervisedAnswer(draft,current,critique.overall_score,validation.passed,critique.failed,log)
