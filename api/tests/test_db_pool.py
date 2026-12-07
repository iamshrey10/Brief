import pytest
from sqlalchemy import text

from app.config import settings
from app.db import POOL_RECYCLE_SECONDS, build_engine


def test_the_engine_tests_a_connection_before_using_it_and_recycles_old_ones():
    engine = build_engine(settings.database_url)

    assert engine.pool._pre_ping is True
    assert engine.pool._recycle == POOL_RECYCLE_SECONDS


@pytest.mark.asyncio
async def test_a_connection_the_database_dropped_is_replaced_instead_of_failing():
    # The database sleeping drops every pooled connection. Killing the backend from outside does the same thing.
    engine = build_engine(settings.database_url)
    try:
        async with engine.connect() as connection:
            backend = (await connection.execute(text("SELECT pg_backend_pid()"))).scalar_one()

        killer_engine = build_engine(settings.database_url)
        try:
            async with killer_engine.connect() as killer:
                await killer.execute(text("SELECT pg_terminate_backend(:pid)"), {"pid": backend})
        finally:
            await killer_engine.dispose()

        async with engine.connect() as connection:
            assert (await connection.execute(text("SELECT 1"))).scalar_one() == 1
    finally:
        await engine.dispose()
