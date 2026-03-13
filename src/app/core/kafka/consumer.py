import asyncio
import logging
from contextlib import suppress

from aiokafka import AIOKafkaConsumer
from aiokafka.structs import ConsumerRecord

from app.exception.error import InvalidMessageError
from app.service.message.notification_message_handler import NotificationMessageHandler

logger = logging.getLogger(__name__)


class NotificationConsumerRunner:

    def __init__(
            self,
            consumer: AIOKafkaConsumer,
            message_handler: NotificationMessageHandler,
    ) -> None:
        self._consumer = consumer
        self._message_handler = message_handler
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        if self._task is not None:
            return

        self._task = asyncio.create_task(self._consume_loop())
        logger.info("Notification consumer runner started")

    async def stop(self) -> None:
        if self._task is None:
            return

        self._task.cancel()
        with suppress(asyncio.CancelledError):
            await self._task

        self._task = None
        logger.info("Notification consumer runner stopped")

    async def _consume_loop(self) -> None:
        logger.info("Kafka consume loop started")
        try:
            async for msg in self._consumer:
                await self._handle_message(msg)
        except asyncio.CancelledError:
            logger.info("Kafka consume loop cancelled")
            raise
        except Exception:
            logger.exception("Consumer error")
            raise
        finally:
            logger.info("Kafka consume loop stopped")

    async def _handle_message(self, message: ConsumerRecord) -> None:
        logger.info(
            "Received Kafka message: topic=%s partition=%s offset=%s value=%r",
            message.topic,
            message.partition,
            message.offset,
            message.value,
        )

        try:
            await self._message_handler.handle(message)
        except InvalidMessageError:
            logger.warning(
                "Skipping invalid Kafka message: topic=%s partition=%s offset=%s value=%r",
                message.topic,
                message.partition,
                message.offset,
                message.value,
            )
            await self._consumer.commit()
            return

        await self._consumer.commit()

        logger.info(
            "Kafka message committed: topic=%s partition=%s offset=%s",
            message.topic,
            message.partition,
            message.offset,
        )