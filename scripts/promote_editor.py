"""Explicit local administrative action; no public endpoint to self-promote."""
import asyncio
import sys
from sqlalchemy import select
from backend.db.session import AsyncSessionLocal
from backend.db.models import User

async def main(email: str):
    async with AsyncSessionLocal() as session:
        user = await session.scalar(select(User).where(User.email == email.lower()))
        if not user:
            raise SystemExit('User not found; register first')
        user.role = 'editor'
        await session.commit()
    print('Editor role enabled for', email)

if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit('Usage: python -m scripts.promote_editor user@example.com')
    asyncio.run(main(sys.argv[1]))
