import uuid
from datetime import datetime, timezone, timedelta

from dependency_injector.providers import Factory
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.kafka.producer import NotificationMessageProducer
from app.model.domain import Notification
from app.model.enum import ChannelEnum, NotificationStatusEnum
from app.repository.notification_repository import NotificationRepository
from app.schema.message.notification_message import NotificationMessage
from app.schema.notification import NotificationResponse
from app.schema.notification_template import NotificationTemplate
from app.schema.pagination import Page, PaginationInput
from app.schema.recipient import Recipient
from app.util.entity_helper import ensure_exists
from app.util.notification_data_generator import NotificationDataGenerator
from app.util.pagination_util import paginate


class NotificationService:

    def __init__(self, notification_repository_factory: Factory[NotificationRepository],
                 notification_message_producer: NotificationMessageProducer):
        self._notification_repository_factory = notification_repository_factory
        self._notification_message_producer = notification_message_producer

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
        await self._notification_message_producer.notification_read(notification_id)

    async def get_unread_count(self, session: AsyncSession, user_id: uuid.UUID) -> int:
        return await self._get_repository(session).get_unread_count(user_id)

    async def create(self, session: AsyncSession, recipient: Recipient, template: NotificationTemplate,
                     message: NotificationMessage) -> Notification:
        channel = ChannelEnum.EMAIL if recipient.notification_preference is None else recipient.notification_preference.channel
        subject = NotificationDataGenerator.generate_subject() if channel == ChannelEnum.EMAIL else None
        now = datetime.now(timezone.utc)

        entity = Notification(
            template_id=template.id,
            recipient_id=recipient.id,
            status=NotificationStatusEnum.PENDING,
            priority=template.priority,
            channel=channel,
            subject=subject,
            body=NotificationDataGenerator.generate_body(recipient.personal_data, channel),
            recipient_address=recipient.personal_data.address,
            source_event_id=None,
            source_event_type="notification-message",
            expires_at=now + timedelta(days=7),
            extra_metadata=message.data,
            organization_id=uuid.uuid4() if recipient.notification_preference is None else recipient.notification_preference.organization_id,
            created_at=now,
        )
        return await self._get_repository(session).create_or_update(entity)

    async def mark_as_sending(self, session: AsyncSession, notification_id: uuid.UUID) -> None:
        await self._get_repository(session).mark_as_sending(notification_id)
        await session.commit()

    async def mark_as_sent(self, session: AsyncSession, notification_id: uuid.UUID) -> None:
        await self._get_repository(session).mark_as_sent(notification_id, datetime.now(timezone.utc))
        await session.commit()

    async def register_retry(
            self,
            session: AsyncSession,
            notification_id: uuid.UUID,
            retry_count: int,
            last_error: str,
    ) -> None:
        await self._get_repository(session).register_retry(notification_id, retry_count, last_error)
        await session.commit()

    async def mark_as_failed(
            self,
            session: AsyncSession,
            notification_id: uuid.UUID,
            retry_count: int,
            last_error: str,
    ) -> None:
        await self._get_repository(session).mark_as_failed(notification_id, retry_count, last_error)
        await session.commit()

    async def send_to_dlq(self, notification_id: uuid.UUID, error_message: str, retry_count: int) -> None:
        await self._notification_message_producer.send_to_dlq(notification_id, error_message, retry_count)

    def _get_repository(self, session: AsyncSession) -> NotificationRepository:
        return self._notification_repository_factory(session=session)
