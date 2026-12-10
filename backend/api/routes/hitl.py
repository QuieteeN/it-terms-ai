from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from backend.api.deps import require_editor
from backend.db.models import User
from backend.db.session import get_db
from backend.hitl.active_learning import ActiveLearningManager

router=APIRouter(prefix='/hitl',tags=['human-review'])

class CorrectionRequest(BaseModel):
    corrected_text: str = Field(min_length=20,max_length=6000)

@router.get('/pending')
async def list_pending(db: AsyncSession=Depends(get_db), editor: User=Depends(require_editor)):
    return {'items':await ActiveLearningManager.get_pending(db)}

@router.get('/stats')
async def stats(db: AsyncSession=Depends(get_db), editor: User=Depends(require_editor)):
    return await ActiveLearningManager.stats(db)

@router.post('/{review_id}/confirm')
async def confirm(review_id: int, data: CorrectionRequest, db: AsyncSession=Depends(get_db), editor: User=Depends(require_editor)):
    result=await ActiveLearningManager.confirm(db,review_id,data.corrected_text,editor.id)
    # Publishing a background reindex is optional; DB correction stays committed if broker is down.
    from backend.worker.tasks import enqueue_reindex
    result['reindex_queued']=enqueue_reindex(result['term_slug'])
    return result

@router.post('/{review_id}/reject')
async def reject(review_id: int, db: AsyncSession=Depends(get_db), editor: User=Depends(require_editor)):
    return await ActiveLearningManager.reject(db,review_id,editor.id)
