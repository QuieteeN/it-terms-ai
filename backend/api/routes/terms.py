"""Public knowledge lookup and editor-only updates."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from backend.db.models import Term, User
from backend.db.session import get_db
from backend.api.deps import require_editor
from backend.core.models import NewTerm

router=APIRouter(prefix='/terms',tags=['knowledge-base'])

def serialize(t: Term) -> dict:
    return {'id':t.id,'slug':t.slug,'name':t.name,'definition':t.definition,'example':t.example,'tags':t.tags,'source_url':t.source_url}

@router.get('')
async def list_terms(q: str = '', limit: int = 50, db: AsyncSession = Depends(get_db)):
    limit=max(1,min(limit,200))
    stmt=select(Term).order_by(Term.name).limit(limit)
    if q: stmt=select(Term).where(Term.name.ilike(f'%{q[:70]}%')).order_by(Term.name).limit(limit)
    rows=(await db.scalars(stmt)).all()
    return {'items':[serialize(r) for r in rows]}

@router.get('/{slug}')
async def get_term(slug: str, db: AsyncSession = Depends(get_db)):
    obj=await db.scalar(select(Term).where(Term.slug==slug))
    if obj is None: raise HTTPException(status_code=404,detail='Term not found')
    return serialize(obj)

@router.post('',status_code=201)
async def create_term(data: NewTerm, db: AsyncSession = Depends(get_db), user: User = Depends(require_editor)):
    obj=Term(**data.model_dump())
    db.add(obj)
    try: await db.commit()
    except IntegrityError:
        await db.rollback(); raise HTTPException(status_code=409,detail='Duplicate term') from None
    await db.refresh(obj)
    return serialize(obj)

@router.put('/{slug}')
async def update_term(slug: str, data: NewTerm, db: AsyncSession = Depends(get_db), user: User = Depends(require_editor)):
    obj=await db.scalar(select(Term).where(Term.slug==slug))
    if obj is None: raise HTTPException(status_code=404,detail='Term not found')
    for key,value in data.model_dump().items(): setattr(obj,key,value)
    try: await db.commit()
    except IntegrityError:
        await db.rollback(); raise HTTPException(status_code=409,detail='Duplicate term') from None
    await db.refresh(obj)
    return serialize(obj)
