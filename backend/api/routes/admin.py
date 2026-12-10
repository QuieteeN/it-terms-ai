"""Editor-only CSV ingestion with input-size limit and duplicate handling."""
import csv
import io
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.api.deps import require_editor
from backend.db.models import Term, User
from backend.db.session import get_db

router=APIRouter(prefix='/admin',tags=['admin'])

@router.post('/import/terms')
async def import_csv(file: UploadFile = File(...), user: User = Depends(require_editor), db: AsyncSession = Depends(get_db)):
    raw=await file.read(2_000_001)
    if len(raw)>2_000_000: raise HTTPException(status_code=413,detail='CSV too large')
    try:
        text=raw.decode('utf-8-sig')
        rows=list(csv.DictReader(io.StringIO(text)))
    except (UnicodeDecodeError,csv.Error):
        raise HTTPException(status_code=400,detail='Invalid UTF-8 CSV') from None
    if len(rows)>2000: raise HTTPException(status_code=413,detail='Too many rows')
    required={'slug','name','definition'}
    if not rows or not required.issubset(rows[0]): raise HTTPException(status_code=400,detail='CSV requires slug,name,definition')
    count=0
    for row in rows:
        slug=(row.get('slug') or '').strip()
        if not slug or not (row.get('definition') or '').strip(): continue
        if await db.scalar(select(Term.id).where(Term.slug==slug)): continue
        db.add(Term(slug=slug,name=row['name'][:180],definition=row['definition'],example=row.get('example') or '',tags=row.get('tags') or '',source_url=row.get('source_url') or ''))
        count+=1
    await db.commit()
    return {'inserted':count}
