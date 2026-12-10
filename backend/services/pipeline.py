"""Single entrypoint for baseline, RAG, and multi-agent answer generation."""
import json
import time
from sqlalchemy.ext.asyncio import AsyncSession
from backend.agents.prompts import GENERATOR_PROMPT
from backend.agents.supervisor import Supervisor
from backend.agents.validator import Validator
from backend.core.config import get_settings
from backend.core.constants import CRITIC_PASS_THRESHOLD
from backend.db.models import Generation
from backend.hitl.active_learning import ActiveLearningManager
from backend.retrieval.hybrid_retriever import hybrid_search,format_context
from backend.services.llm_service import generate_text
from backend.data.cache import cache_key,cache_get,cache_set

async def explain_term(term: str, mode: str, db: AsyncSession, *, question: str | None = None, save: bool = True) -> dict:
    if mode not in {'baseline','rag','full'}:
        from backend.core.exceptions import UnknownEvalModeError
        raise UnknownEvalModeError('Unknown explanation mode')
    started=time.perf_counter()
    settings=get_settings()
    sources=await hybrid_search(db,term if not question else f'{term} {question}') if mode!='baseline' else []
    context=format_context(sources) if sources else 'Контекст из проверенной базы знаний не предоставлен.'
    prompt=GENERATOR_PROMPT.format(term=term,context=context)
    if question: prompt+='\nУточняющий вопрос пользователя: '+question+'\n'
    key=cache_key(term+str(question),mode,settings.LLM_MODEL,context)
    if mode=='baseline' and settings.CACHE_ENABLED and not save:
        cached=await cache_get(db,key)
        if cached is not None: return {**cached,'cache_hit':True,'latency_s':round(time.perf_counter()-started,3)}
    draft=await generate_text(prompt)
    validation=await Validator().process(term,draft)
    final=draft
    score=None
    critic_failed=False
    reasoning=[{'stage':'generation','mode':mode,'source_count':len(sources)}]
    if mode=='full':
        result=await Supervisor().process(term,draft,context)
        final=result.final
        score=result.critic_score
        validation_passed=result.validation_passed
        critic_failed=result.critic_failed
        reasoning.extend(result.reasoning_log)
    else:
        validation_passed=validation.passed
        reasoning.append({'stage':'validator','issues':validation.issues})
    # No numeric score is invented when Critic fails.
    response={
        'term':term,'mode':mode,'answer':final,'draft':draft,
        'critic_score':score,'critic_failed':critic_failed,'validation_passed':validation_passed,
        'sources':[{'name':s['name'],'slug':s['slug'],'source_url':s.get('source_url',''),'retriever':s.get('retriever','bm25')} for s in sources],
        'reasoning_log':reasoning,'latency_s':round(time.perf_counter()-started,3),
        'review_id':None,'generation_id':None,'cache_hit':False,
    }
    if save:
        row=Generation(term=term,mode=mode,draft=draft,final=final,critic_score=score,validation_passed=validation_passed,reasoning_log=json.dumps(reasoning,ensure_ascii=False))
        db.add(row)
        await db.flush()
        response['generation_id']=row.id
        if mode=='full' and settings.ACTIVE_LEARNING_ENABLED and (critic_failed or score is None or score < CRITIC_PASS_THRESHOLD or not validation_passed):
            review=await ActiveLearningManager.add_uncertain_example(db,row)
            response['review_id']=review.id
        await db.commit()
    elif mode=='baseline' and settings.CACHE_ENABLED:
        await cache_set(db,key,response)
    return response
