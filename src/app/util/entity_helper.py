from typing import TypeVar

from app.exception.error import NotFoundError

T = TypeVar("T")


def ensure_exists(entity: T, message="Entity not found") -> T:
    if entity is None:
        raise NotFoundError(message)
    return entity
