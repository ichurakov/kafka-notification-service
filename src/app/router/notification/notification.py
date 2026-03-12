import uuid

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.container import Container
from app.core.dependency import get_session
from app.schema.notification import NotificationResponse
from app.schema.pagination import Page, PaginationDependency
from app.service.notification_service import NotificationService

notification_router = APIRouter(prefix="/notifications")


@notification_router.get("/", response_model=Page[NotificationResponse])
@inject
async def page_by_user_id(
        user_id: uuid.UUID,
        pagination_input: PaginationDependency,
        user_notification_service: NotificationService = Depends(Provide[Container.notification_service]),
        session: AsyncSession = Depends(get_session)
) -> Page[NotificationResponse]:
    return await user_notification_service.get_user_notifications_page(session, user_id, pagination_input)


@notification_router.get("/unread-count", response_model=int)
@inject
async def unread_count(
        user_id: uuid.UUID = Query(...),
        user_notification_service: NotificationService = Depends(Provide[Container.notification_service]),
        session: AsyncSession = Depends(get_session)
) -> int:
    return await user_notification_service.get_unread_count(session, user_id)


@notification_router.get("/{notification_id}", response_model=NotificationResponse)
@inject
async def get_by_id(
        notification_id: uuid.UUID,
        user_notification_service: NotificationService = Depends(Provide[Container.notification_service]),
        session: AsyncSession = Depends(get_session)
) -> NotificationResponse:
    return await user_notification_service.get_by_id(session, notification_id)


@notification_router.delete("/{notification_id}", response_model=uuid.UUID)
@inject
async def delete_by_id(
        notification_id: uuid.UUID,
        user_notification_service: NotificationService = Depends(Provide[Container.notification_service]),
        session: AsyncSession = Depends(get_session)
) -> uuid.UUID:
    return await user_notification_service.delete_by_id(session, notification_id)


@notification_router.post("/read-all", response_model=None)
@inject
async def read_all(
        user_id: uuid.UUID,
        user_notification_service: NotificationService = Depends(Provide[Container.notification_service]),
        session: AsyncSession = Depends(get_session)
) -> None:
    await user_notification_service.read_all_by_user_id(session, user_id)


@notification_router.patch("/{notification_id}/read", response_model=None)
@inject
async def read(
        notification_id: uuid.UUID,
        user_notification_service: NotificationService = Depends(Provide[Container.notification_service]),
        session: AsyncSession = Depends(get_session)
) -> None:
    await user_notification_service.read(session, notification_id)
