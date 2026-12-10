from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.config import get_settings
from backend.db.session import get_db
from backend.retrieval.hybrid_retriever import hybrid_search

router=APIRouter(prefix='/debug',tags=['rag-debug'])

@router.get('/retrieval')
async def retrieval(q: str=Query(min_length=2,max_length=300), db: AsyncSession=Depends(get_db)):
    hits=await hybrid_search(db,q)
    return {'mode':'hybrid (BM25 + vectors)' if get_settings().RAG_USE_VECTORS else 'BM25/lexical only','hits':[{'slug':h['slug'],'name':h['name'],'definition':h['definition'],'score':h.get('score'), 'rrf_score':h.get('rrf_score'),'retriever':h.get('retriever')} for h in hits]}
