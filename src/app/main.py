from fastapi import FastAPI

from app.core.container import Container
from app.router.index import index_router


def create_app() -> FastAPI:
    container = Container()
    container.wire(packages=["app.router"])
    fast_api_app = FastAPI()
    fast_api_app.container = container
    fast_api_app.include_router(index_router)
    return fast_api_app


app = create_app()
