import uuid
from datetime import datetime, timezone

from dependency_injector.providers import Factory
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.notification_repository import NotificationRepository
from app.schema.notification import NotificationResponse
from app.schema.pagination import Page, PaginationInput
from app.util.entity_helper import ensure_exists
from app.util.pagination_util import paginate


class NotificationService:

    def __init__(self, notification_repository_factory: Factory[NotificationRepository]):
        self._notification_repository_factory = notification_repository_factory

    async def get_user_notifications_page(self, session: AsyncSession, user_id: uuid.UUID,
                                          pagination_input: PaginationInput) -> Page[NotificationResponse]:
        return await paginate(self._get_repository(session).get_all_by_user_id_ordered_by_created_at_desc(user_id),
                              session, NotificationResponse, pagination_input)

    async def get_by_id(self, session: AsyncSession, notification_id: uuid.UUID) -> NotificationResponse:
        notification = ensure_exists(await self._get_repository(session).get_by_id(notification_id))
        return NotificationResponse.model_validate(notification)

    async def delete_by_id(self, session: AsyncSession, notification_id: uuid.UUID) -> uuid.UUID:
        deleted_notification_id = ensure_exists(await self._get_repository(session).delete_by_id(notification_id))
        await session.commit()
        return deleted_notification_id

    async def read_all_by_user_id(self, session: AsyncSession, user_id: uuid.UUID) -> None:
        await self._get_repository(session).mark_all_as_read_by_user_id(user_id, datetime.now(timezone.utc))
        await session.commit()

    async def read(self, session: AsyncSession, notification_id: uuid.UUID) -> None:
        await self._get_repository(session).mark_as_read(notification_id, datetime.now(timezone.utc))
        await session.commit()

    async def get_unread_count(self, session: AsyncSession, user_id: uuid.UUID) -> int:
        return await self._get_repository(session).get_unread_count(user_id)

    def _get_repository(self, session: AsyncSession) -> NotificationRepository:
        return self._notification_repository_factory(session=session)
