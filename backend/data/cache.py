import hashlib
import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from backend.db.models import GenerationCache

def cache_key(term: str, mode: str, model: str, context: str) -> str:
    return hashlib.sha256(json.dumps([term,mode,model,context],ensure_ascii=False).encode()).hexdigest()

async def cache_get(db: AsyncSession, key: str, ttl_seconds: int = 900) -> dict | None:
    row=await db.get(GenerationCache,key)
    if row is None: return None
    created=row.created_at.replace(tzinfo=timezone.utc) if row.created_at.tzinfo is None else row.created_at
    if datetime.now(timezone.utc)-created>timedelta(seconds=ttl_seconds): return None
    return json.loads(row.payload)

async def cache_set(db: AsyncSession, key: str, payload: dict) -> None:
    row=await db.get(GenerationCache,key)
    if row is None:
        row=GenerationCache(key=key,payload=json.dumps(payload,ensure_ascii=False))
        db.add(row)
    else:
        row.payload=json.dumps(payload,ensure_ascii=False)
        row.created_at=datetime.now(timezone.utc)
    await db.commit()
