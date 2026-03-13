import json
import logging

from aiokafka.structs import ConsumerRecord

from app.exception.error import InvalidMessageError
from app.schema.message.notification_message import NotificationMessage
from app.service.message.notification_message_processor import NotificationMessageProcessor

logger = logging.getLogger(__name__)

class NotificationMessageHandler:


    def __init__(self, notification_message_processor: NotificationMessageProcessor):
        self._notification_message_processor = notification_message_processor


    async def handle(self, message: ConsumerRecord) -> None:
        try:
            payload_raw = message.value.decode("utf-8")
            payload = json.loads(payload_raw)
            parsed_message = NotificationMessage.model_validate(payload)
        except UnicodeDecodeError as e:
            raise InvalidMessageError("Kafka message is not valid UTF-8") from e
        except json.JSONDecodeError as e:
            raise InvalidMessageError("Kafka message is not valid JSON") from e

        logger.info(
            "Handling Kafka message: topic=%s partition=%s offset=%s payload=%s",
            message.topic,
            message.partition,
            message.offset,
            payload,
        )

        await self._notification_message_processor.process(parsed_message)