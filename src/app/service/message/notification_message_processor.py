import asyncio
import logging

from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from app.model.domain import Notification
from app.schema.message.notification_message import NotificationMessage
from app.service.notification_service import NotificationService
from app.service.notification_template_service import NotificationTemplateService
from app.service.provider.notification_provider_factory import NotificationProviderFactory
from app.service.recipient_resolver import RecipientResolver

logger = logging.getLogger(__name__)


class NotificationMessageProcessor:

    _RETRY_DELAYS_SECONDS = (1, 5, 30, 300)

    def __init__(
            self,
            recipient_resolver: RecipientResolver,
            notification_service: NotificationService,
            notification_template_service: NotificationTemplateService,
            notification_provider_factory: NotificationProviderFactory,
            session_factory: async_sessionmaker[AsyncSession],
    ):
        self._recipient_resolver = recipient_resolver
        self._notification_service = notification_service
        self._notification_template_service = notification_template_service
        self._session_factory = session_factory
        self._notification_provider_factory = notification_provider_factory

    async def process(self, message: NotificationMessage):
        async with self._session_factory() as session:
            try:
                notification = await self._create_notification(session, message)
                await session.commit()
                logger.info("Notification created successfully: %s", notification)
            except Exception:
                await session.rollback()
                raise

        await self._send_with_retry(notification)

    async def _send_with_retry(self, notification: Notification) -> None:
        provider = self._notification_provider_factory.get_provider(notification.channel)
        max_attempts = len(self._RETRY_DELAYS_SECONDS)

        for attempt in range(max_attempts + 1):
            try:
                async with self._session_factory() as session:
                    await self._notification_service.mark_as_sending(session, notification.id)

                await provider.send(notification)

                async with self._session_factory() as session:
                    await self._notification_service.mark_as_sent(session, notification.id)
                logger.info("Notification sent successfully: %s", notification.id)
                return

            except Exception as exc:
                retry_count = attempt + 1
                error_message = str(exc)

                logger.exception(
                    "Notification sending failed: id=%s attempt=%s/%s",
                    notification.id,
                    retry_count,
                    max_attempts + 1,
                )

                if attempt >= max_attempts:
                    async with self._session_factory() as session:
                        await self._notification_service.mark_as_failed(
                            session,
                            notification.id,
                            retry_count,
                            error_message,
                        )

                    await self._notification_service.send_to_dlq(
                        notification.id,
                        error_message,
                        retry_count,
                    )
                    return

                async with self._session_factory() as session:
                    await self._notification_service.register_retry(
                        session,
                        notification.id,
                        retry_count,
                        error_message,
                    )

                await asyncio.sleep(self._RETRY_DELAYS_SECONDS[attempt])

    async def _create_notification(self, session: AsyncSession, message: NotificationMessage) -> Notification:
        recipient = await self._recipient_resolver.resolve(session, message.recipient_id, message.event_type)
        template = await self._notification_template_service.get_template_by_event_type(session, message.event_type)
        return await self._notification_service.create(session, recipient, template, message)
