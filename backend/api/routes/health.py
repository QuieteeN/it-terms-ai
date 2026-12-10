from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from backend.db.session import AsyncSessionLocal

router = APIRouter(tags=['health'])

@router.get('/health')
async def health():
    try:
        async with AsyncSessionLocal() as db:
            await db.execute(text('SELECT 1'))
        return {'status': 'ok', 'database': 'healthy'}
    except Exception:
        return JSONResponse(status_code=503, content={'status':'degraded', 'database':'unavailable'})
