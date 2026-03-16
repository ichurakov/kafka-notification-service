import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.model.enum import NotificationEventTypeEnum
from app.schema.recipient import Recipient, RecipientPersonalData
from app.service.user_notification_preference_service import UserNotificationPreferenceService


class RecipientResolver:

    def __init__(self, user_notification_preference_service: UserNotificationPreferenceService):
        self._user_notification_preference_service = user_notification_preference_service

    async def resolve(self, session: AsyncSession, recipient_id: uuid.UUID,
                      event_type: NotificationEventTypeEnum) -> Recipient:
        preference = await self._user_notification_preference_service.get_preference(session, recipient_id, event_type)
        personal_data = await self._resolve_presonal_data(recipient_id)
        return Recipient(id=recipient_id, notification_preference=preference, personal_data=personal_data)

    async def _resolve_presonal_data(self, recipient_id: uuid.UUID) -> RecipientPersonalData:
        import random
        import string

        names = ["Ivan", "Dmitry", "Alexey", "Sergey", "Andrey", "Mikhail", "Vladimir", "Nikolai"]
        surnames = ["Ivanov", "Petrov", "Sidorov", "Smirnov", "Kuznetsov", "Popov", "Volkov", "Sokolov"]

        name = random.choice(names)
        surname = random.choice(surnames)

        if random.choice([True, False]):
            phone_number = "+7" + "".join(random.choices(string.digits, k=10))
            address = phone_number
        else:
            email_name = name.lower() + "." + surname.lower()
            domains = ["mail.ru", "yandex.ru", "gmail.com", "example.ru"]
            email = email_name + "@" + random.choice(domains)
            address = email

        return RecipientPersonalData(name=name, surname=surname, address=address)
