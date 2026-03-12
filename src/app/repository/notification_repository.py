import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.domain import Notification


class NotificationRepository:

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_page_by_user_id(self, user_id: uuid.UUID):
        statement = (
            select(Notification)
            .where(Notification.recipient_id == user_id)
            .order_by(Notification.created_at.desc())
            # .limit(limit)
            # .offset(offset)
        )
        result = await self._session.execute(statement)
        return result.scalars().all()
