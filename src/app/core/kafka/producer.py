import uuid
import json

from aiokafka import AIOKafkaProducer

from app.model.enum import NotificationProducerEventTypeEnum


class NotificationMessageProducer:

    def __init__(self, producer: AIOKafkaProducer, topic: str):
        self._producer = producer
        self._topic = topic
        self._dlq_topic = topic + "-dlq"

    async def notification_read(self, notification_id: uuid.UUID):
        await self._send_message(notification_id, NotificationProducerEventTypeEnum.READ)

    async def send_to_dlq(self, notification_id: uuid.UUID, error_message: str, retry_count: int):
        payload = json.dumps({
            "event_type": NotificationProducerEventTypeEnum.FAILED,
            "notification_id": str(notification_id),
            "retry_count": retry_count,
            "error": error_message,
        }).encode()
        await self._producer.send_and_wait(self._dlq_topic, payload)

    async def _send_message(self, notification_id: uuid.UUID, event_type: str):
        await self._producer.send_and_wait(self._topic, self._create_payload(notification_id, event_type))

    def _create_payload(self, notification_id: uuid.UUID, event_type: str):
        return json.dumps({
            "event_type": event_type,
            "notification_id": str(notification_id)
        }).encode()
