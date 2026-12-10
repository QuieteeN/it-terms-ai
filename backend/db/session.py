"""One async SQLAlchemy engine and reusable session factory."""
from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from backend.core.config import get_settings

settings = get_settings()
url = settings.ASYNC_DATABASE_URL
engine_kwargs = {'echo': False, 'pool_pre_ping': True}
if url.startswith('postgresql+'):
    engine_kwargs.update(pool_size=3, max_overflow=2, pool_timeout=20)
async_engine = create_async_engine(url, **engine_kwargs)
AsyncSessionLocal = async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False, autoflush=False)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

get_db = get_async_session

async def init_db() -> None:
    from backend.db.models import Base  # ensure models are registered
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
