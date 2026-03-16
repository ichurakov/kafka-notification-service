import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.model.enum import NotificationEventTypeEnum


class NotificationMessage(BaseModel):
    event_type: NotificationEventTypeEnum
    recipient_id: uuid.UUID
    timestamp: datetime
    data: dict[str, Any] = Field(default_factory=dict)
