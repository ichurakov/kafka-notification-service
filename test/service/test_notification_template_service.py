import uuid

import pytest

from app.model.domain import NotificationTemplate as NotificationTemplateModel
from app.model.enum import ChannelEnum, NotificationEventTypeEnum, PriorityEnum


@pytest.mark.asyncio
class TestNotificationTemplateService:

    async def test_get_template_by_event_type_returns_template(self, container, session):
        service = container.notification_template_service()

        template_id = uuid.uuid4()
        created_by = uuid.uuid4()
        organization_id = uuid.uuid4()

        template = NotificationTemplateModel(
            id=template_id,
            code="student-enrolled-email",
            name="Student enrolled email template",
            description="Template for student enrolled event",
            event_type=NotificationEventTypeEnum.STUDENT_ENROLLED,
            channel=ChannelEnum.EMAIL,
            subject_template="Welcome, {{ student_name }}",
            body_template="Hello, {{ student_name }}!",
            variables={"student_name": "string"},
            is_active=True,
            priority=PriorityEnum.NORMAL,
            extra_metadata={"source": "test"},
            created_by=created_by,
            organization_id=organization_id,
        )

        session.add(template)
        await session.commit()

        result = await service.get_template_by_event_type(
            session=session,
            event_type=NotificationEventTypeEnum.STUDENT_ENROLLED,
        )

        assert result is not None
        assert result.id == template_id
        assert result.code == "student-enrolled-email"
        assert result.name == "Student enrolled email template"
        assert result.description == "Template for student enrolled event"
        assert result.event_type == NotificationEventTypeEnum.STUDENT_ENROLLED
        assert result.channel == ChannelEnum.EMAIL
        assert result.subject_template == "Welcome, {{ student_name }}"
        assert result.body_template == "Hello, {{ student_name }}!"
        assert result.variables == {"student_name": "string"}
        assert result.is_active is True
        assert result.priority == PriorityEnum.NORMAL
        assert result.extra_metadata == {"source": "test"}
        assert result.created_by == created_by
        assert result.organization_id == organization_id

    @pytest.mark.asyncio
    async def test_get_template_by_event_type_returns_none_when_not_found(self, container, session):
        service = container.notification_template_service()

        result = await service.get_template_by_event_type(
            session=session,
            event_type=NotificationEventTypeEnum.CONTRACT_CREATED,
        )

        assert result is None
