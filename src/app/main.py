from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.container import Container
from app.core.kafka.consumer import NotificationConsumerRunner
from app.exception.error import NotFoundError
from app.exception.handler import not_found_exception_handler
from app.router.index import index_router
from app.router.notification.notification import notification_router


@asynccontextmanager
async def lifespan(fast_api_app: FastAPI):
    await fast_api_app.container.init_resources()
    consumer_runner: NotificationConsumerRunner | None = None
    try:
        consumer_runner = await fast_api_app.container.notification_consumer_runner()
        await consumer_runner.start()
        yield
    finally:
        if consumer_runner is not None:
            await consumer_runner.stop()
        await fast_api_app.container.shutdown_resources()


def register_exception_handlers(fast_api_app: FastAPI):
    fast_api_app.add_exception_handler(
        NotFoundError,
        not_found_exception_handler
    )


def create_app() -> FastAPI:
    container = Container()
    container.wire(packages=["app.router"])
    fast_api_app = FastAPI(lifespan=lifespan)
    register_exception_handlers(fast_api_app)
    fast_api_app.container = container
    fast_api_app.include_router(index_router)
    fast_api_app.include_router(notification_router, prefix="/api/v1")
    return fast_api_app


app = create_app()
