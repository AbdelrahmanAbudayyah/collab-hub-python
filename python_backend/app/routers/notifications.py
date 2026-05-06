from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.notification import NotificationResponse
from app.services import notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=ApiResponse[list[NotificationResponse]])
async def get_notifications(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await notification_service.get_notifications(session, current_user.id))


@router.get("/unread-count", response_model=ApiResponse[dict])
async def unread_count(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    count = await notification_service.get_unread_count(session, current_user.id)
    return ApiResponse.ok({"count": count})


@router.put("/{notification_id}/read", response_model=ApiResponse)
async def mark_one_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    await notification_service.mark_one_read(session, notification_id, current_user.id)
    return ApiResponse.ok(None)


@router.put("/read-all", response_model=ApiResponse)
async def mark_all_read(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    await notification_service.mark_all_read(session, current_user.id)
    return ApiResponse.ok(None)