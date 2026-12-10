import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from backend.db.models import Base, Term, User, Generation, Review, GenerationCache

@pytest.mark.asyncio
async def test_all_five_tables_created():
    engine = create_async_engine('sqlite+aiosqlite://', poolclass=StaticPool, connect_args={'check_same_thread':False})
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        names = await conn.run_sync(lambda c: set(__import__('sqlalchemy').inspect(c).get_table_names()))
    assert names == {'users','terms','generations','reviews','generation_cache'}
    await engine.dispose()

@pytest.mark.asyncio
async def test_term_roundtrip():
    engine = create_async_engine('sqlite+aiosqlite://', poolclass=StaticPool, connect_args={'check_same_thread':False})
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)
    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with Session() as db:
        db.add(Term(slug='docker',name='Docker',definition='Контейнеры', example='docker run'))
        await db.commit()
        assert (await db.scalar(select(Term).where(Term.slug == 'docker'))).name == 'Docker'
    await engine.dispose()
