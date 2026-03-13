import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.container import Container
from app.core.kafka.consumer import start_consumer_task, stop_consumer_task
from app.exception.error import NotFoundError
from app.exception.handler import not_found_exception_handler
from app.router.index import index_router
from app.router.notification.notification import notification_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await app.container.init_resources()
    consumer_task: asyncio.Task | None = None
    try:
        consumer_task = await start_consumer_task(app.container)
        yield
    finally:
        await stop_consumer_task(consumer_task)
        await app.container.shutdown_resources()


def register_exception_handlers(app: FastAPI):
    app.add_exception_handler(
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
