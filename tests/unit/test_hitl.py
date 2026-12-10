import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from backend.db.models import Base,Generation,Review,Term,User
from backend.hitl.active_learning import ActiveLearningManager
from sqlalchemy import select

@pytest.mark.asyncio
async def test_confirm_persists_term_and_status_atomically():
    engine=create_async_engine('sqlite+aiosqlite://',poolclass=StaticPool)
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)
    Session=async_sessionmaker(engine,expire_on_commit=False)
    async with Session() as db:
        db.add(User(email='test@example.com',password_hash='none',role='editor'))
        db.add(Generation(term='Docker',mode='full',draft='draft',final='draft',validation_passed=False))
        await db.commit()
        gen=(await db.scalars(select(Generation))).first()
        user=(await db.scalars(select(User))).first()
        item=await ActiveLearningManager.add_uncertain_example(db,gen)
        await db.commit()
        result=await ActiveLearningManager.confirm(db,item.id,'Docker использует контейнеры для запуска процессов. Пример: docker run nginx.',user.id)
        assert result['status']=='confirmed'
        assert (await db.scalar(select(Term).where(Term.slug=='docker'))).name=='Docker'
        assert (await db.get(Review,item.id)).status=='confirmed'
    await engine.dispose()
