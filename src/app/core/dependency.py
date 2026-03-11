from dependency_injector.wiring import inject, Provide
from fastapi import Depends
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.core.container import Container


@inject
async def get_session(
        session_factory: async_sessionmaker = Depends(Provide[Container.db_session_factory]),
):
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
