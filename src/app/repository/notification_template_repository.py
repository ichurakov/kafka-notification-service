from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.domain import NotificationTemplate
from app.model.enum import NotificationEventTypeEnum


class NotificationTemplateRepository:

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_event_type(self, event_type: NotificationEventTypeEnum):
        stmt = (
            select(NotificationTemplate)
            .where(NotificationTemplate.event_type == event_type)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
