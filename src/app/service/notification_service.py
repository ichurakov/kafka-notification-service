import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.notification_repository import NotificationRepository
from dependency_injector.providers import Factory, Provider

from app.schema.notification import NotificationResponse
from app.schema.pagination import Page, PaginationInput
from app.util.entity_helper import ensure_exists
from app.util.pagination_util import paginate


class NotificationService:

    def __init__(self, notification_repository_factory: Factory[NotificationRepository]):
        self._notification_repository_factory = notification_repository_factory

    async def get_user_notifications_page(self, session: AsyncSession, user_id: uuid.UUID, pagination_input: PaginationInput)-> Page[NotificationResponse]:
        repo = self._notification_repository_factory(session=session)
        return await paginate(repo.get_all_by_user_id_ordered_by_created_at_desc(user_id), session, NotificationResponse, pagination_input)

    async def get_by_id(self, session: AsyncSession, notification_id: uuid.UUID)-> NotificationResponse:
        repo = self._notification_repository_factory(session=session)
        notification = ensure_exists(await repo.get_by_id(notification_id))
        return NotificationResponse.model_validate(notification)

    async def delete_by_id(self, session: AsyncSession, notification_id: uuid.UUID)-> uuid.UUID:
        repo = self._notification_repository_factory(session=session)
        deleted_notification_id = ensure_exists(await repo.delete_by_id(notification_id))
        await session.commit()
        return deleted_notification_id
