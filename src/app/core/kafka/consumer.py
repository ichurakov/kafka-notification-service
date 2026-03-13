import asyncio
import logging
from contextlib import suppress

from aiokafka import AIOKafkaConsumer

from app.core.container import Container

logger = logging.getLogger(__name__)


async def consume_loop(consumer: AIOKafkaConsumer):
    logger.info("Kafka consume loop started")
    try:
        async for msg in consumer:
            logger.info(
                "Received Kafka message: topic=%s partition=%s offset=%s value=%r",
                msg.topic,
                msg.partition,
                msg.offset,
                msg.value,
            )
    except asyncio.CancelledError:
        logger.info("Kafka consume loop cancelled")
        raise
    except Exception:
        logger.exception("Consumer error")
        raise
    finally:
        logger.info("Kafka consume loop stopped")


async def start_consumer_task(container: Container) -> asyncio.Task:
    consumer = await container.kafka_consumer()
    return asyncio.create_task(consume_loop(consumer))


async def stop_consumer_task(consumer_task: asyncio.Task | None) -> None:
    if consumer_task is None:
        return

    consumer_task.cancel()
    with suppress(asyncio.CancelledError):
        await consumer_task
