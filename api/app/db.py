from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings

# The database sleeps after a few idle minutes and drops its connections. Testing a pooled connection before
# each use replaces a dropped one, so the first request after a quiet spell does not fail with a 500. Recycling
# after four minutes keeps the pool from holding a connection long enough for the database to have dropped it.
POOL_RECYCLE_SECONDS = 240


def build_engine(url: str):
    return create_async_engine(url, echo=False, pool_pre_ping=True, pool_recycle=POOL_RECYCLE_SECONDS)


engine = build_engine(settings.database_url)
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session
