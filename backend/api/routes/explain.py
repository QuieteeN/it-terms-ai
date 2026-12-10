from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.models import ExplainRequest, BatchRequest
from backend.db.session import get_db
from backend.services.pipeline import explain_term

router=APIRouter(prefix='/explain',tags=['explain'])

@router.post('')
async def explain(request: ExplainRequest, db: AsyncSession = Depends(get_db)):
    return await explain_term(request.term,request.mode,db,question=request.question)

@router.post('/batch')
async def batch(request: BatchRequest, db: AsyncSession = Depends(get_db)):
    results=[]
    for term in request.terms:
        results.append(await explain_term(term,request.mode,db))
    return {'results':results}
