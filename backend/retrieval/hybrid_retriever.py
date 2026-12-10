"""Combine lexical and semantic result lists by reciprocal rank fusion."""
import asyncio
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.db.models import Term
from backend.core.config import get_settings
from backend.retrieval.bm25_index import BM25Index

logger=logging.getLogger(__name__)

def reciprocal_rank_fusion(result_lists: list[list[dict]], k: int = 60, limit: int = 5) -> list[dict]:
    merged={}
    for results in result_lists:
        for rank, hit in enumerate(results):
            slug=hit.get('slug') or hit.get('name')
            if not slug: continue
            if slug not in merged:
                merged[slug]={**hit, 'rrf_score':0.0}
            merged[slug]['rrf_score']+=1.0/(k+rank+1)
    return sorted(merged.values(),key=lambda x:x['rrf_score'],reverse=True)[:limit]

async def fetch_terms(db: AsyncSession) -> list[dict]:
    result=await db.scalars(select(Term).order_by(Term.name).limit(5000))
    return [{'slug':row.slug,'name':row.name,'definition':row.definition,'example':row.example,'source_url':row.source_url} for row in result]

async def hybrid_search(db: AsyncSession, query: str, limit: int | None = None) -> list[dict]:
    s=get_settings()
    limit=limit or s.RAG_TOP_K
    lexical=BM25Index(await fetch_terms(db)).search(query,limit=limit)
    if not s.RAG_USE_VECTORS:
        return lexical
    try:
        from backend.retrieval.vector_index import VectorIndex
        semantic=await asyncio.to_thread(lambda: VectorIndex().search(query,limit))
        return reciprocal_rank_fusion([lexical,semantic],limit=limit)
    except Exception as exc:
        logger.warning('Vector search unavailable (%s); using lexical retrieval',type(exc).__name__)
        return lexical

def format_context(hits: list[dict]) -> str:
    if not hits: return 'Подтверждённых материалов не найдено.'
    return '\n'.join(f'[{i}] {h["name"]}: {h["definition"]} {h.get("example", "")} Источник: {h.get("source_url") or "учебная база (черновик)"}' for i,h in enumerate(hits,1))
