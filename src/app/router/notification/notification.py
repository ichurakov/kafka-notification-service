import uuid

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.container import Container
from app.core.dependency import get_session
from app.schema.notification import NotificationResponse
from app.schema.pagination import Page, PaginationDependency
from app.service.user_notification_service import UserNotificationService

notification_router = APIRouter(prefix="/notifications")


@notification_router.get("/", response_model=Page[NotificationResponse])
@inject
async def page_by_user_id(
        user_id: uuid.UUID,
        pagination_input: PaginationDependency,
        user_notification_service: UserNotificationService = Depends(Provide[Container.user_notification_service]),
        session: AsyncSession = Depends(get_session)
) -> Page[NotificationResponse]:
    return await user_notification_service.get_user_notifications_page(session, user_id, pagination_input)
