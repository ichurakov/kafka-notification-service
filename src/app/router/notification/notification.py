import uuid
from typing import Any

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.container import Container
from app.core.dependency import get_session
from app.schema.notification import NotificationResponse
from app.service.user_notification_service import UserNotificationService

notification_router = APIRouter(prefix="/notifications")


@notification_router.get("/", response_model=list[NotificationResponse])
@inject
async def page_by_user_id(
        user_id: uuid.UUID,
        user_notification_service: UserNotificationService = Depends(Provide[Container.user_notification_service]),
        session: AsyncSession = Depends(get_session)
) -> dict[str, Any]:
    return await user_notification_service.get_user_notifications(session, user_id)
