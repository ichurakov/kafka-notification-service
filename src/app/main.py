from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.container import Container
from app.router.index import index_router
from app.router.notification.notification import notification_router


@asynccontextmanager
async def lifespan(fast_api_app: FastAPI):
    await fast_api_app.container.init_resources()
    yield
    await fast_api_app.container.shutdown_resources()


def create_app() -> FastAPI:
    container = Container()
    container.wire(packages=["app.router"])
    fast_api_app = FastAPI(lifespan=lifespan)
    fast_api_app.container = container
    fast_api_app.include_router(index_router)
    fast_api_app.include_router(notification_router, prefix="/api/v1")
    return fast_api_app


app = create_app()
