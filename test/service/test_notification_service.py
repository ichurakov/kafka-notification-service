import uuid
from datetime import datetime, timezone

import pytest

from app.exception.error import NotFoundError
from app.model.domain import Notification, NotificationTemplate as NotificationTemplateModel
from app.model.enum import (
    ChannelEnum,
    NotificationEventTypeEnum,
    NotificationStatusEnum,
    PriorityEnum,
)
from app.schema.message.notification_message import NotificationMessage
from app.schema.recipient import Recipient, RecipientPersonalData
from app.schema.user_notification_preference import UserNotificationPreference


@pytest.mark.asyncio
class TestNotificationService:

    async def test_get_by_id_returns_notification(self, container, session):
        service = container.notification_service()
        notification = await self._create_notification_entity(session)

        result = await service.get_by_id(session, notification.id)

        assert result.id == notification.id
        assert result.recipient_id == notification.recipient_id
        assert result.channel == notification.channel
        assert result.status == notification.status
        assert result.body == notification.body

    async def test_delete_by_id_deletes_notification(self, container, session):
        service = container.notification_service()
        notification = await self._create_notification_entity(session)

        deleted_id = await service.delete_by_id(session, notification.id)

        assert deleted_id == notification.id

        with pytest.raises(NotFoundError):
            await service.get_by_id(session, notification.id)

    async def test_get_unread_count_returns_count(self, container, session):
        service = container.notification_service()
        user_id = uuid.uuid4()

        await self._create_notification_entity(session, recipient_id=user_id, read_at=None)
        await self._create_notification_entity(session, recipient_id=user_id, read_at=None)
        await self._create_notification_entity(session, recipient_id=user_id, read_at=datetime.now(timezone.utc))

        result = await service.get_unread_count(session, user_id)

        assert result == 2

    async def test_read_all_by_user_id_marks_notifications_as_read(self, container, session):
        service = container.notification_service()
        user_id = uuid.uuid4()

        await self._create_notification_entity(session, recipient_id=user_id, read_at=None)
        await self._create_notification_entity(session, recipient_id=user_id, read_at=None)

        await service.read_all_by_user_id(session, user_id)

        unread_count = await service.get_unread_count(session, user_id)
        assert unread_count == 0

    async def test_mark_as_sending_updates_status(self, container, session):
        service = container.notification_service()
        notification = await self._create_notification_entity(
            session,
            status=NotificationStatusEnum.PENDING,
        )

        await service.mark_as_sending(session, notification.id)
        await session.refresh(notification)

        assert notification.status == NotificationStatusEnum.SENDING

    async def test_mark_as_sent_updates_status_and_sent_at(self, container, session):
        service = container.notification_service()
        notification = await self._create_notification_entity(
            session,
            status=NotificationStatusEnum.SENDING,
            sent_at=None,
        )

        await service.mark_as_sent(session, notification.id)
        await session.refresh(notification)

        assert notification.status == NotificationStatusEnum.SENT
        assert notification.sent_at is not None
        assert notification.last_error is None

    async def test_register_retry_updates_retry_count_and_error(self, container, session):
        service = container.notification_service()
        notification = await self._create_notification_entity(session)

        await service.register_retry(session, notification.id, 2, "temporary failure")
        await session.refresh(notification)

        assert notification.status == NotificationStatusEnum.PENDING
        assert notification.retry_count == 2
        assert notification.last_error == "temporary failure"

    async def test_mark_as_failed_updates_status_retry_count_and_error(self, container, session):
        service = container.notification_service()
        notification = await self._create_notification_entity(session)

        await service.mark_as_failed(session, notification.id, 4, "fatal failure")
        await session.refresh(notification)

        assert notification.status == NotificationStatusEnum.FAILED
        assert notification.retry_count == 4
        assert notification.last_error == "fatal failure"

    async def test_read_marks_notification_as_read_and_calls_producer(
            self,
            container,
            session,
            notification_message_producer_mock,
    ):
        service = container.notification_service()
        notification = await self._create_notification_entity(session, read_at=None)

        await service.read(session, notification.id)
        await session.refresh(notification)

        assert notification.status == NotificationStatusEnum.DELIVERED
        assert notification.read_at is not None
        notification_message_producer_mock.notification_read.assert_awaited_once_with(notification.id)

    async def test_create_creates_notification_using_recipient_preference(
            self,
            container,
            session,
    ):
        service = container.notification_service()
        template = await self._create_template_entity(session)

        recipient = Recipient(
            id=uuid.uuid4(),
            personal_data=RecipientPersonalData(
                name="Ivan",
                surname="Ivanov",
                address="ivan@example.com",
            ),
            notification_preference=UserNotificationPreference(
                event_type=NotificationEventTypeEnum.STUDENT_ENROLLED,
                channel=ChannelEnum.EMAIL,
                organization_id=uuid.uuid4(),
            ),
        )

        message = NotificationMessage(
            event_type=NotificationEventTypeEnum.STUDENT_ENROLLED,
            recipient_id=recipient.id,
            timestamp=datetime.now(timezone.utc),
            data={"key": "value"},
        )

        created = await service.create(session, recipient, template, message)
        await session.commit()
        await session.refresh(created)

        assert created.id is not None
        assert created.template_id == template.id
        assert created.recipient_id == recipient.id
        assert created.channel == ChannelEnum.EMAIL
        assert created.status == NotificationStatusEnum.PENDING
        assert created.priority == template.priority
        assert created.recipient_address == "ivan@example.com"
        assert created.extra_metadata == {"key": "value"}
        assert created.organization_id == recipient.notification_preference.organization_id
        assert created.subject is not None
        assert created.body is not None

    async def _create_template_entity(self, session):
        template = NotificationTemplateModel(
            id=uuid.uuid4(),
            code=f"template-{uuid.uuid4()}",
            name="Test template",
            description="Template for tests",
            event_type=NotificationEventTypeEnum.STUDENT_ENROLLED,
            channel=ChannelEnum.EMAIL,
            subject_template="Hello",
            body_template="Body",
            variables={"name": "string"},
            is_active=True,
            priority=PriorityEnum.NORMAL,
            extra_metadata={"source": "test"},
            created_by=uuid.uuid4(),
            organization_id=uuid.uuid4(),
        )
        session.add(template)
        await session.commit()
        return template

    async def _create_notification_entity(
            self,
            session,
            recipient_id=None,
            status=NotificationStatusEnum.PENDING,
            read_at=None,
            sent_at=None,
    ):
        template = await self._create_template_entity(session)

        notification = Notification(
            id=uuid.uuid4(),
            template_id=template.id,
            recipient_id=recipient_id or uuid.uuid4(),
            channel=ChannelEnum.EMAIL,
            status=status,
            priority=PriorityEnum.NORMAL,
            subject="Test subject",
            body="Test body",
            recipient_address="test@example.com",
            source_event_id=None,
            source_event_type="notification-message",
            retry_count=0,
            max_retries=3,
            last_error=None,
            sent_at=sent_at,
            delivered_at=None,
            read_at=read_at,
            expires_at=datetime.now(timezone.utc),
            extra_metadata={"source": "test"},
            created_at=datetime.now(timezone.utc),
            organization_id=uuid.uuid4(),
        )

        session.add(notification)
        await session.commit()
        return notification
