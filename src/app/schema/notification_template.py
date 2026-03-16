from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.model.enum import ChannelEnum, PriorityEnum, NotificationEventTypeEnum


class NotificationTemplate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    code: str
    name: str
    description: str | None
    event_type: NotificationEventTypeEnum
    channel: ChannelEnum
    subject_template: str | None
    body_template: str
    variables: dict
    is_active: bool
    priority: PriorityEnum
    extra_metadata: dict | None
    created_at: datetime
    updated_at: datetime
    created_by: UUID
    organization_id: UUID
