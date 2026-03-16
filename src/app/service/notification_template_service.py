from dependency_injector.providers import Factory
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.enum import NotificationEventTypeEnum
from app.repository.notification_template_repository import NotificationTemplateRepository
from app.schema.notification_template import NotificationTemplate


class NotificationTemplateService:

    def __init__(self, notification_template_repository_factory: Factory[NotificationTemplateRepository]):
        self._notification_template_repository_factory = notification_template_repository_factory

    async def get_template_by_event_type(self, session: AsyncSession,
                                         event_type: NotificationEventTypeEnum) -> NotificationTemplate | None:
        repository = self._notification_template_repository_factory(session=session)
        template = await repository.get_by_event_type(event_type)
        if template is None:
            return None
        return NotificationTemplate.model_validate(template)
