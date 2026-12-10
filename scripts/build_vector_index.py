"""Manual vector indexing; can consume RAM: stop Ollama on 8 GB before running."""
import asyncio
from backend.db.session import AsyncSessionLocal
from backend.retrieval.hybrid_retriever import fetch_terms
from backend.retrieval.vector_index import VectorIndex

async def main():
    async with AsyncSessionLocal() as db:
        entries=await fetch_terms(db)
    if not entries: raise SystemExit('Knowledge base empty: run python -m scripts.seed_db')
    idx=VectorIndex()
    for i in range(0,len(entries),16):
        print('Upserted:',idx.upsert(entries[i:i+16]), 'of',len(entries))
if __name__=='__main__': asyncio.run(main())
