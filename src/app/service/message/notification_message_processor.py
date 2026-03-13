import logging

from app.schema.message.notification_message import NotificationMessage, NotificationEventTypeEnum

logger = logging.getLogger(__name__)


class NotificationMessageProcessor:

    async def process(self, message: NotificationMessage):
        match message.event_type:
            case NotificationEventTypeEnum.STUDENT_ENROLLED:
                logger.info("Student enrolled")
            case _:
                logger.warning("Unknown event type = %s", message.event_type)
