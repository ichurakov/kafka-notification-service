from aiokafka import AIOKafkaProducer

async def send_message(producer: AIOKafkaProducer, topic: str, value: str):
    await producer.send_and_wait(topic, value.encode("utf-8"))
