import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.domain import UserNotificationPreference
from app.model.enum import NotificationEventTypeEnum


class UserNotificationPreferenceRepository:

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_enabled_by_user_id_event_type(self, user_id: uuid.UUID, event_type: NotificationEventTypeEnum):
        stmt = (
            select(UserNotificationPreference)
            .where(
                UserNotificationPreference.user_id == user_id,
                UserNotificationPreference.event_type == event_type,
                UserNotificationPreference.is_enabled == True
            )
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
