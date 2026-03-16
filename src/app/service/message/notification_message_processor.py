import logging

from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from app.model.domain import Notification
from app.schema.message.notification_message import NotificationMessage, NotificationEventTypeEnum
from app.service.notification_service import NotificationService
from app.service.notification_template_service import NotificationTemplateService
from app.service.recipient_resolver import RecipientResolver

logger = logging.getLogger(__name__)


class NotificationMessageProcessor:

    def __init__(
            self,
            recipient_resolver: RecipientResolver,
            notification_service: NotificationService,
            notification_template_service: NotificationTemplateService,
            session_factory: async_sessionmaker[AsyncSession],
    ):
        self._recipient_resolver = recipient_resolver
        self._notification_service = notification_service
        self._notification_template_service = notification_template_service
        self._session_factory = session_factory

    async def process(self, message: NotificationMessage):
        async with self._session_factory() as session:
            try:
                notification = await self._create_notification(session, message)
                await session.commit()
                logger.info("Notification created successfully: %s", notification)
            except Exception:
                await session.rollback()
                raise

        # todo send notification

        match message.event_type:
            case NotificationEventTypeEnum.STUDENT_ENROLLED:
                logger.info("Student enrolled")
            case _:
                logger.warning("Unknown event type = %s", message.event_type)

    async def _create_notification(self, session: AsyncSession, message: NotificationMessage) -> Notification:
        recipient = await self._recipient_resolver.resolve(session, message.recipient_id, message.event_type)
        template = await self._notification_template_service.get_template_by_event_type(session, message.event_type)
        return await self._notification_service.create(session, recipient, template, message)
