import uuid

from dependency_injector.providers import Factory
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.enum import NotificationEventTypeEnum
from app.repository.user_notification_preference_repository import UserNotificationPreferenceRepository
from app.schema.user_notification_preference import UserNotificationPreference


class UserNotificationPreferenceService:

    def __init__(self, user_notification_preference_repository_factory: Factory[UserNotificationPreferenceRepository]):
        self._user_notification_preference_repository_factory = user_notification_preference_repository_factory

    async def get_preference(self, session: AsyncSession, user_id: uuid.UUID, event_type: NotificationEventTypeEnum) -> UserNotificationPreference | None:
        repository = self._user_notification_preference_repository_factory(session=session)
        preference = await repository.get_enabled_by_user_id_event_type(user_id, event_type)
        if preference is None:
            return None
        return UserNotificationPreference.model_validate(preference)