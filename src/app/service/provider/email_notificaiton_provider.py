import logging

from app.model.domain import Notification
from app.service.provider.notification_provider import NotificationProvider

logger = logging.getLogger(__name__)


class EmailNotificationProvider(NotificationProvider):

    async def send(self, notification: Notification) -> None:
        logger.info("Sending EMAIL notification: %s", notification.id)
