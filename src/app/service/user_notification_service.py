import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.notification_repository import NotificationRepository
from dependency_injector.providers import Factory, Provider


class UserNotificationService:

    def __init__(self, notification_repository_factory: Factory[NotificationRepository]):
        self._notification_repository_factory = notification_repository_factory

    async def get_user_notifications(self, session: AsyncSession, user_id: uuid.UUID):
        repo = self._notification_repository_factory(session=session)
        return await repo.get_page_by_user_id(user_id)
