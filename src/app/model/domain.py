import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Boolean,
    Enum,
    Integer,
    DateTime,
    ForeignKey,
    func, UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.model.base import Base
from app.model.enum import ChannelEnum, PriorityEnum, NotificationStatusEnum, DigestTypeEnum, DigestChannelEnum, \
    NotificationEventTypeEnum


class NotificationTemplate(Base):
    __tablename__ = "notification_template"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    code: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    event_type: Mapped[NotificationEventTypeEnum] = mapped_column(
        String(100),
        nullable=False,
    )

    channel: Mapped[ChannelEnum] = mapped_column(
        Enum(ChannelEnum, name="notification_channel_enum"),
        nullable=False,
    )

    subject_template: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    body_template: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    variables: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    priority: Mapped[PriorityEnum] = mapped_column(
        Enum(PriorityEnum, name="notification_priority_enum"),
        nullable=False,
        default=PriorityEnum.NORMAL,
    )

    extra_metadata: Mapped[dict | None] = mapped_column(
        "metadata",
        JSONB,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    notifications = relationship(
        "Notification",
        back_populates="template"
    )

    def __repr__(self) -> str:
        return (
            f"<NotificationTemplate "
            f"id={self.id} "
            f"code='{self.code}' "
            f"event_type={self.event_type} "
            f"channel={self.channel} "
            f"priority={self.priority} "
            f"is_active={self.is_active} "
            f"organization_id={self.organization_id}>"
        )


class Notification(Base):
    __tablename__ = "notification"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    template_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("notification_template.id"),
        nullable=False
    )

    recipient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False
    )

    channel: Mapped[ChannelEnum] = mapped_column(
        Enum(ChannelEnum, name="notification_channel_enum"),
        nullable=False
    )

    status: Mapped[NotificationStatusEnum] = mapped_column(
        Enum(NotificationStatusEnum, name="notification_status_enum"),
        nullable=False,
        default=NotificationStatusEnum.PENDING
    )

    priority: Mapped[PriorityEnum] = mapped_column(
        Enum(PriorityEnum, name="notification_priority_enum"),
        nullable=False,
        default=PriorityEnum.NORMAL
    )

    subject: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    body: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    recipient_address: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    source_event_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True
    )

    source_event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    retry_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    max_retries: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=3
    )

    last_error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    delivered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    read_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    extra_metadata: Mapped[dict | None] = mapped_column(
        "metadata",
        MutableDict.as_mutable(JSONB),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    template = relationship(
        "NotificationTemplate",
        back_populates="notifications"
    )

    def __repr__(self) -> str:
        return (
            f"<Notification("
            f"id={self.id}, "
            f"recipient_id={self.recipient_id}, "
            f"channel={self.channel}, "
            f"status={self.status}, "
            f"priority={self.priority}, "
            f"recipient_address={self.recipient_address}, "
            f"retry_count={self.retry_count}/{self.max_retries}, "
            f"created_at={self.created_at}"
            f")>"
        )


class UserNotificationPreference(Base):
    __tablename__ = "user_notification_preference"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "event_type",
            "channel",
            "organization_id",
            name="uq_user_notification_pref"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False
    )

    event_type: Mapped[NotificationEventTypeEnum] = mapped_column(
        String(100),
        nullable=False
    )

    channel: Mapped[ChannelEnum] = mapped_column(
        Enum(ChannelEnum, name="notification_channel_enum"),
        nullable=False
    )

    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<UserNotificationPreference("
            f"user_id={self.user_id}, "
            f"event_type={self.event_type}, "
            f"channel={self.channel}, "
            f"is_enabled={self.is_enabled}, "
            f"organization_id={self.organization_id}"
            f")>"
        )


class NotificationDigestConfig(Base):
    __tablename__ = "notification_digest_config"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True
    )

    role: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    digest_type: Mapped[DigestTypeEnum] = mapped_column(
        Enum(DigestTypeEnum, name="digest_type_enum"),
        nullable=False
    )

    schedule_cron: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    channel: Mapped[DigestChannelEnum] = mapped_column(
        Enum(DigestChannelEnum, name="digest_channel_enum"),
        nullable=False,
        default=DigestChannelEnum.EMAIL
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<NotificationDigestConfig "
            f"id={self.id} "
            f"user_id={self.user_id} "
            f"role={self.role} "
            f"digest_type={self.digest_type} "
            f"channel={self.channel} "
            f"cron='{self.schedule_cron}' "
            f"is_active={self.is_active} "
            f"organization_id={self.organization_id}>"
        )
