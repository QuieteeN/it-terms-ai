"""Idempotently import locally curated IT terms JSON (not synthetic scores)."""
import asyncio
import json
from pathlib import Path
from sqlalchemy import select
from backend.db.models import Term
from backend.db.session import AsyncSessionLocal, init_db

DATA=Path(__file__).resolve().parents[1] / 'data' / 'import' / 'terms.json'

async def main():
    await init_db()
    entries=json.loads(DATA.read_text(encoding='utf-8'))
    async with AsyncSessionLocal() as db:
        for item in entries:
            existing=await db.scalar(select(Term).where(Term.slug==item['slug']))
            if existing is None:
                db.add(Term(**item))
        await db.commit()
    print(f'Imported/verified {len(entries)} knowledge-base entries')

if __name__=='__main__': asyncio.run(main())
