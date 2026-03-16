import logging

from app.model.domain import Notification
from app.service.provider.notification_provider import NotificationProvider

logger = logging.getLogger(__name__)


class InAppNotificationProvider(NotificationProvider):

    async def send(self, notification: Notification) -> None:
        logger.info("Sending IN_APP notification: %s", notification.id)
