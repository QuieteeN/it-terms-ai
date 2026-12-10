"""Component health; optional services are reported even in low-memory mode."""
import asyncio
import httpx
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from backend.db.session import AsyncSessionLocal
from backend.core.config import get_settings

router=APIRouter(tags=['health'])

async def check_db():
    try:
        async with AsyncSessionLocal() as db:
            await db.execute(text('SELECT 1'))
        return True
    except Exception:
        return False

async def check_http(url: str) -> bool:
    try:
        async with httpx.AsyncClient(timeout=2) as client:
            return (await client.get(url)).status_code==200
    except Exception:
        return False

async def check_redis() -> bool:
    try:
        from redis.asyncio import Redis
        client=Redis.from_url(get_settings().REDIS_URL,socket_connect_timeout=2,socket_timeout=2)
        try: return bool(await client.ping())
        finally: await client.aclose()
    except Exception:
        return False

@router.get('/health')
async def health():
    s=get_settings()
    db,ollama,qdrant,redis=await asyncio.gather(check_db(),check_http(f'http://{s.OLLAMA_HOST}:{s.OLLAMA_PORT}/api/tags'),check_http(s.qdrant_url+'/collections'),check_redis())
    services={'database':{'healthy':db},'ollama':{'healthy':ollama},'qdrant':{'healthy':qdrant},'redis':{'healthy':redis}}
    healthy=db and (not s.HEALTH_REQUIRE_ALL or (ollama and qdrant and redis))
    data={'status':'ok' if healthy else 'degraded','services':services,'strict_mode':s.HEALTH_REQUIRE_ALL}
    return JSONResponse(status_code=200 if healthy else 503,content=data)
