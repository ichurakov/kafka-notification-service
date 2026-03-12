import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.domain import Notification


class NotificationRepository:

    def __init__(self, session: AsyncSession):
        self._session = session

    def get_all_by_user_id_ordered_by_created_at_desc(self, user_id: uuid.UUID):
        return (
            select(Notification)
            .where(Notification.recipient_id == user_id)
            .order_by(Notification.created_at.desc())
        )

    async def get_by_id(self, notification_id: uuid.UUID) -> Notification | None:
        return await self._session.get(Notification, notification_id)

    async def delete_by_id(self, notification_id: uuid.UUID) -> uuid.UUID | None:
        notification = await self.get_by_id(notification_id)
        if notification is None:
            return None

        await self._session.delete(notification)
        return notification_id
