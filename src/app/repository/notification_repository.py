import uuid
from datetime import datetime

from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.domain import Notification
from app.model.enum import NotificationStatusEnum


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

    async def mark_all_as_read_by_user_id(self, user_id: uuid.UUID, read_at: datetime) -> None:
        stmt = (
            update(Notification)
            .where(Notification.recipient_id == user_id)
            .values(read_at=read_at, status=NotificationStatusEnum.DELIVERED)
        )
        await self._session.execute(stmt)

    async def mark_as_read(self, notification_id: uuid.UUID, read_at: datetime) -> None:
        stmt = (
            update(Notification)
            .where(Notification.id == notification_id)
            .values(read_at=read_at, status=NotificationStatusEnum.DELIVERED)
        )
        await self._session.execute(stmt)

    async def mark_as_sending(self, notification_id: uuid.UUID) -> None:
        stmt = (
            update(Notification)
            .where(Notification.id == notification_id)
            .values(status=NotificationStatusEnum.SENDING)
        )
        await self._session.execute(stmt)

    async def mark_as_sent(self, notification_id: uuid.UUID, sent_at: datetime) -> None:
        stmt = (
            update(Notification)
            .where(Notification.id == notification_id)
            .values(
                status=NotificationStatusEnum.SENT,
                sent_at=sent_at,
                last_error=None,
            )
        )
        await self._session.execute(stmt)

    async def register_retry(
        self,
        notification_id: uuid.UUID,
        retry_count: int,
        last_error: str,
    ) -> None:
        stmt = (
            update(Notification)
            .where(Notification.id == notification_id)
            .values(
                status=NotificationStatusEnum.PENDING,
                retry_count=retry_count,
                last_error=last_error,
            )
        )
        await self._session.execute(stmt)

    async def mark_as_failed(
        self,
        notification_id: uuid.UUID,
        retry_count: int,
        last_error: str,
    ) -> None:
        stmt = (
            update(Notification)
            .where(Notification.id == notification_id)
            .values(
                status=NotificationStatusEnum.FAILED,
                retry_count=retry_count,
                last_error=last_error,
            )
        )
        await self._session.execute(stmt)

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        stmt = (
            select(func.count()).select_from(Notification)
            .where(
                Notification.recipient_id == user_id,
                Notification.read_at.is_(None)
            )
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def create_or_update(self, notification: Notification) -> Notification:
        self._session.add(notification)
        await self._session.flush()
        return notification