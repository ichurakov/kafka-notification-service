from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.model.enum import NotificationStatusEnum, ChannelEnum, PriorityEnum


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    template_id: UUID
    recipient_id: UUID
    channel: ChannelEnum
    status: NotificationStatusEnum
    priority: PriorityEnum
    subject: str | None
    body: str
    recipient_address: str
    source_event_id: UUID | None
    source_event_type: str
    retry_count: int
    max_retries: int
    last_error: str | None
    sent_at: datetime | None
    delivered_at: datetime | None
    read_at: datetime | None
    expires_at: datetime | None
    extra_metadata: dict | None
    created_at: datetime
    organization_id: UUID