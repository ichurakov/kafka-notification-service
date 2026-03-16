import logging

from app.model.domain import Notification
from app.service.provider.notification_provider import NotificationProvider

logger = logging.getLogger(__name__)


class SmsNotificationProvider(NotificationProvider):

    async def send(self, notification: Notification) -> None:
        logger.info("Sending SMS notification: %s", notification.id)
