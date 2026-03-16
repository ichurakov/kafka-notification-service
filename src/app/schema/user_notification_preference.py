import uuid

from pydantic import BaseModel, ConfigDict

from app.model.enum import NotificationEventTypeEnum, ChannelEnum


class UserNotificationPreference(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event_type: NotificationEventTypeEnum
    channel: ChannelEnum
    organization_id: uuid.UUID
