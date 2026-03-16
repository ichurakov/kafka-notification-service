import uuid

from pydantic import BaseModel

from app.schema.user_notification_preference import UserNotificationPreference


class RecipientPersonalData(BaseModel):
    name: str
    surname: str
    address: str


class Recipient(BaseModel):
    id: uuid.UUID
    personal_data: RecipientPersonalData | None
    notification_preference: UserNotificationPreference | None
