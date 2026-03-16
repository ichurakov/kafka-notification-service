import uuid
import json

from aiokafka import AIOKafkaProducer

from app.model.enum import NotificationProducerEventTypeEnum


class NotificationMessageProducer:

    def __init__(self, producer: AIOKafkaProducer, topic: str):
        self._producer = producer
        self._topic = topic

    async def notification_read(self, notification_id: uuid.UUID):
        await self._send_message(notification_id, NotificationProducerEventTypeEnum.READ)

    async def _send_message(self, notification_id: uuid.UUID, event_type: str):
        await self._producer.send_and_wait(self._topic, self._create_payload(notification_id, event_type))

    def _create_payload(self, notification_id: uuid.UUID, event_type: str):
        return json.dumps({
            "event_type": event_type,
            "notification_id": str(notification_id)
        }).encode()
