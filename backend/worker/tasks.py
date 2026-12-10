"""Background reindexing is opt-in, to protect low-memory laptops."""
import asyncio
import logging
import os
from backend.worker.celery_app import celery_app

logger=logging.getLogger(__name__)

async def _load_entries(slug: str | None = None) -> list[dict]:
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from sqlalchemy.pool import NullPool
    from backend.core.config import get_settings
    from backend.db.models import Term
    # Fresh engine/loop per Celery invocation, avoiding cross-event-loop pooling.
    engine=create_async_engine(get_settings().ASYNC_DATABASE_URL,poolclass=NullPool)
    try:
        Session=async_sessionmaker(engine,expire_on_commit=False)
        async with Session() as db:
            query=select(Term) if slug is None else select(Term).where(Term.slug==slug)
            rows=(await db.scalars(query)).all()
            return [{'slug':r.slug,'name':r.name,'definition':r.definition,'example':r.example,'source_url':r.source_url} for r in rows]
    finally:
        await engine.dispose()

@celery_app.task(name='it_terms_ai.reindex_term',bind=True,max_retries=2)
def reindex_term(self,slug: str):
    from backend.retrieval.vector_index import VectorIndex
    entries=asyncio.run(_load_entries(slug))
    if not entries: return {'updated':0,'slug':slug}
    return {'updated':VectorIndex().upsert(entries),'slug':slug}

@celery_app.task(name='it_terms_ai.rebuild_all',bind=True,max_retries=1)
def rebuild_all(self):
    from backend.retrieval.vector_index import VectorIndex
    entries=asyncio.run(_load_entries())
    index=VectorIndex()
    total=0
    for i in range(0,len(entries),16): total+=index.upsert(entries[i:i+16])
    return {'updated':total}

def enqueue_reindex(slug: str) -> bool:
    if os.getenv('ENABLE_WORKER','false').lower()!='true':
        return False
    try:
        reindex_term.apply_async(args=[slug],retry=False)
        return True
    except Exception as exc:
        logger.warning('Reindex broker unavailable: %s',type(exc).__name__)
        return False
